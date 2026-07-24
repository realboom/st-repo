# Databricks notebook source
# ---------------------------------------------------------------------------
# Baseline table creator for the EDP.
#
# Runs every CREATE TABLE IF NOT EXISTS file under resources/workloads/ddl/.
# Idempotent: safe to run on every deploy. Creates tables that don't exist yet
# (fresh dev catalog, brand-new environment); no-ops for tables already present.
#
# Schema CHANGES to existing tables are NOT handled here — see migrate_tables.py.
# ---------------------------------------------------------------------------
import os, glob

# Absolute path to the deployed bundle root, passed in as ${workspace.file_path}.
# Using an absolute anchor (instead of guessing relative paths from the notebook CWD)
# is what makes this work reliably on serverless compute, where the working directory
# and file-access rules differ from classic clusters.
bundle_root = dbutils.widgets.get("bundle_root")

# Schema placeholders available to every DDL file. Add here if you add schemas.
params = {
    "catalog":       dbutils.widgets.get("catalog"),
    "schema_raw":          dbutils.widgets.get("schema_raw"),
    "schema_standardized": dbutils.widgets.get("schema_standardized"),
    "schema_curated":      dbutils.widgets.get("schema_curated"),
}

def split_statements(sql_text):
    """Strip -- line comments FIRST, then split on ';'. Splitting on ';' before
    removing comments is unsafe: a ';' inside a comment (e.g. 'do X; then Y') would
    cut the comment in half and send the tail to spark.sql()."""
    no_comments = "\n".join(line.split("--", 1)[0] for line in sql_text.splitlines())
    return [s.strip() for s in no_comments.split(";") if s.strip()]


ddl_dir = f"{bundle_root}/resources/workloads/ddl"
files = sorted(glob.glob(os.path.join(ddl_dir, "**", "*.sql"), recursive=True))
if not files:
    raise FileNotFoundError(f"No DDL files under {ddl_dir} (bundle_root={bundle_root})")
print(f"catalog={params['catalog']} | ddl dir={ddl_dir} | found {len(files)} file(s)")

for path in files:
    raw = open(path).read().format(**params)
    statements = split_statements(raw)
    for stmt in statements:
        spark.sql(stmt)
    print(f"✓ {os.path.relpath(path, ddl_dir)} ({len(statements)} statement(s))")

print("Baseline table creation complete.")
