# Databricks notebook source
# ---------------------------------------------------------------------------
# Schema migration runner for the EDP.
#
# Applies versioned, forward-only ALTER scripts from resources/workloads/migrations/
# EXACTLY ONCE per catalog, tracked in a ledger table (<catalog>.ops.ddl_migrations).
#
# WHY a runner (and not just ALTERs in the create step):
#   CREATE TABLE IF NOT EXISTS is idempotent; ALTER TABLE is NOT (there is no
#   ADD COLUMN IF NOT EXISTS in Databricks). Re-running an ALTER on every deploy
#   would fail. The ledger makes non-idempotent ALTERs safe to re-run: applied
#   versions are skipped.
#
# Ordering: files are applied in lexical filename order (V001, V002, ...).
# Rollback: none. Fix a bad migration with a NEW compensating migration (never edit
#           an already-applied file — that desyncs the ledger across environments).
# ---------------------------------------------------------------------------
import os, glob

# Absolute path to the deployed bundle root (${workspace.file_path}) — see the note
# in create_tables.py. Serverless-safe because it avoids relative-CWD guessing.
bundle_root = dbutils.widgets.get("bundle_root")

# Same placeholder set as create_tables.py so migrations can target any schema.
params = {
    "catalog":       dbutils.widgets.get("catalog"),
    "schema_raw":          dbutils.widgets.get("schema_raw"),
    "schema_standardized": dbutils.widgets.get("schema_standardized"),
    "schema_curated":      dbutils.widgets.get("schema_curated"),
}
catalog = params["catalog"]

# 1. Ledger table — records which migrations have run in THIS catalog.
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.ops")
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {catalog}.ops.ddl_migrations (
        version    STRING    COMMENT 'Migration version, e.g. V001',
        filename   STRING    COMMENT 'Source migration file',
        applied_at TIMESTAMP COMMENT 'When it was applied'
    ) USING DELTA
""")
applied = {r.version for r in
           spark.sql(f"SELECT version FROM {catalog}.ops.ddl_migrations").collect()}


def split_statements(sql_text):
    """Strip -- line comments FIRST, then split on ';' (a ';' inside a comment
    would otherwise split the comment and send its tail to spark.sql())."""
    no_comments = "\n".join(line.split("--", 1)[0] for line in sql_text.splitlines())
    return [s.strip() for s in no_comments.split(";") if s.strip()]


def version_of(path):
    """'V012__foo.sql' -> 12. Ordering is by this GLOBAL number, never by folder/path.
    Layer subfolders (1_raw/2_standardized/3_curated) are organizational only; version
    numbers MUST be globally unique across all folders (the ledger keys on version, so a
    duplicate V### in another folder would be silently skipped)."""
    return int(os.path.basename(path).split("__")[0].lstrip("Vv"))


mig_dir = f"{bundle_root}/resources/workloads/migrations"
# Recursive: descend into layer subfolders. Sort by version number, NOT by path, so a
# later version in an earlier-named folder still runs after an earlier version elsewhere.
files = sorted(glob.glob(os.path.join(mig_dir, "**", "V*.sql"), recursive=True), key=version_of)
if not files:
    raise FileNotFoundError(f"No migration files under {mig_dir} (bundle_root={bundle_root})")

# Guard: fail loudly on duplicate version numbers across folders (would corrupt ordering).
seen_versions = {}
for f in files:
    v = version_of(f)
    if v in seen_versions:
        raise ValueError(f"Duplicate migration version V{v:03d}: {seen_versions[v]} and {f}")
    seen_versions[v] = f
print(f"catalog={catalog} | migrations dir={mig_dir} | found {len(files)} file(s)")

# 2. Apply pending migrations in order, exactly once.
for path in files:
    version = os.path.basename(path).split("__")[0]  # "V001__add_zone.sql" -> "V001"
    if version in applied:
        print(f"– skip {version} (already applied)")
        continue

    raw = open(path).read().format(**params)  # {catalog}/{schema_*} substitution
    statements = split_statements(raw)
    for stmt in statements:
        spark.sql(stmt)

    esc = os.path.basename(path).replace("'", "''")
    spark.sql(f"""
        INSERT INTO {catalog}.ops.ddl_migrations
        VALUES ('{version}', '{esc}', current_timestamp())
    """)
    print(f"✓ applied {version} ({len(statements)} statement(s))")

print("Migration run complete.")
