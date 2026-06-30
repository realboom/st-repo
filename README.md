# Sound Transit EDP — Databricks Asset Bundles

Infrastructure-as-code for the Sound Transit Enterprise Data Platform (EDP),
built with [Databricks Asset Bundles (DABs)](https://docs.databricks.com/dev-tools/bundles/index.html).

This project is deliberately split into **two bundles** so that shared Unity
Catalog infrastructure and runnable workloads can follow *different* dev/prod
promotion rules. That split is the whole point of the design — read on.

---

## Why two bundles? (the dev vs. prod story)

DABs has two [deployment modes](https://docs.databricks.com/dev-tools/bundles/deployment-modes.html):

| Mode | What it does |
|------|--------------|
| `mode: development` | Prefixes every resource with `[dev <your-username>]`, **pauses** schedules/triggers, and tags resources as dev. Lets many engineers deploy isolated copies into the same workspace without colliding. |
| `mode: production` | Deploys a single canonical copy with **no name prefix** and **active** schedules. Enforces guardrails (e.g. validates the run identity). |

The problem: these two modes are mutually exclusive per bundle, but our resources
want **opposite** behavior in dev:

- **Schemas / SQL warehouse** must have **stable names** even in dev. You do *not*
  want `[dev clint_whetten] st_edp_bronze` — downstream code and the workloads
  bundle reference `st_edp_bronze` by name. So these need `mode: production`
  **everywhere**.
- **Jobs / clusters** *should* be prefixed and paused in dev, so each engineer
  can iterate on `[dev clint_whetten] st-edp-workflow` without touching the real
  scheduled job. So these need `mode: development` in dev.

One bundle can't be both modes at once. So we split:

```
bundles/shared      -> mode: production for BOTH dev and prod   (stable infra)
bundles/workloads   -> mode: development (dev) / production (prod)
```

### How dev and prod stay separated

Separation is by **catalog**, driven by per-target variables (not by workspace —
the dev and prod workspaces happen to share one metastore):

| Target | Catalog | Schemas |
|--------|---------|---------|
| `dev`  | `sound_transit_dev`  | `st_edp_bronze`, `st_edp_silver`, `st_edp_gold` |
| `prod` | `sound_transit_prod` | `st_edp_bronze`, `st_edp_silver`, `st_edp_gold` |

Same schema names, different catalogs. The `dev` target writes to
`sound_transit_dev.*`; the `prod` target writes to `sound_transit_prod.*`.

---

## File / directory layout

```
dabs/
├── bundles/
│   ├── shared/
│   │   └── databricks.yml          # "sound-transit-shared" bundle: targets + vars,
│   │                               #   mode: production for dev AND prod
│   └── workloads/
│       └── databricks.yml          # "sound-transit-edp" bundle: targets + vars,
│                                   #   mode: development (dev) / production (prod)
├── resources/
│   ├── shared/
│   │   └── foundation.resources.yml   # UC schemas (bronze/silver/gold) + SQL warehouse
│   └── workloads/
│       ├── clusters.resources.yml     # st_interactive all-purpose cluster
│       └── st_edp.job.yml             # st_edp_workflow job (ingest -> transform)
├── src/
│   ├── ingest_opr.py               # Task 1 notebook — runs on the ephemeral job cluster
│   └── transform_opr.py            # Task 2 notebook — runs on the classic cluster
├── .gitignore
└── README.md
```

### What each file does

**`bundles/shared/databricks.yml`** — the shared-infrastructure bundle
(`sound-transit-shared`). Declares the `catalog` / `schema_bronze` / `schema_silver`
/ `schema_gold` variables, `include`s `resources/shared/*.yml`, and defines the
`dev` and `prod` targets — **both `mode: production`** so schema names are never
prefixed. Each target sets the catalog (`sound_transit_dev` vs `sound_transit_prod`).

**`resources/shared/foundation.resources.yml`** — the actual shared resources:
the three medallion `schemas` (names + catalog come from variables) and the
`st_sql_wh` SQL warehouse (`st-edp-xsmall`, serverless, PRO). No catalog is
created here — the catalog must already exist; this bundle only creates schemas
inside it.

**`bundles/workloads/databricks.yml`** — the workloads bundle (`sound-transit-edp`).
Declares `node_type` / `spark_version` plus the same catalog/schema variables,
`include`s `resources/workloads/*.yml`, and defines `dev` (`mode: development`)
and `prod` (`mode: production`) targets.

**`resources/workloads/clusters.resources.yml`** — the `st_interactive` classic
all-purpose cluster (autoscaling 1–4 workers, 30-min auto-terminate).

**`resources/workloads/st_edp.job.yml`** — the `st_edp_workflow` job. Passes
`catalog` / `schema_*` to the notebooks as job parameters, then runs two tasks:
1. `ingest_opr` — on an **ephemeral job cluster** (`st_job_cluster`)
2. `transform_opr` — on the **classic `st_interactive` cluster**, depends on `ingest_opr`

**`src/ingest_opr.py` / `src/transform_opr.py`** — the task notebooks. Currently
placeholder stubs; flesh out with widget reads (`dbutils.widgets.get("catalog")`,
`"schema_bronze"`, …) and your CREATE/MERGE logic to actually build tables.

---

## Prerequisites

- Databricks CLI (`databricks --version` ≥ 0.2xx) configured with profiles for the
  dev and prod workspaces (this project used profiles `sh-dev` / `sh-prod`).
- The target **catalogs must already exist** (`sound_transit_dev`,
  `sound_transit_prod`). This bundle creates schemas, not catalogs. On a metastore
  with Default Storage, create them via SQL or the UI, e.g.:
  ```sql
  CREATE CATALOG IF NOT EXISTS sound_transit_dev
    MANAGED LOCATION 'abfss://<container>@<account>.dfs.core.windows.net/sound_transit_dev';
  ```
- Update the workspace `host` values in both `bundles/*/databricks.yml` to your
  dev and prod workspace URLs.

---

## Deploy

**Order matters: deploy `shared` before `workloads`** — the workloads write into the
schemas the shared bundle creates.

```bash
# ---- DEV ----
cd bundles/shared    && databricks bundle deploy -t dev
cd ../workloads      && databricks bundle deploy -t dev
databricks bundle run -t dev st_edp_workflow      # smoke-test the job

# ---- PROD ----
cd ../shared    && databricks bundle deploy -t prod
cd ../workloads && databricks bundle deploy -t prod
```

Validate without deploying at any time:
```bash
databricks bundle validate -t dev
```

In **dev** the job deploys as `[dev <you>] st-edp-workflow` with schedules paused;
in **prod** it deploys as `st-edp-workflow` with schedules active.

---

## Variables reference

| Variable | Declared in | dev value | prod value |
|----------|-------------|-----------|------------|
| `catalog` | both bundles | `sound_transit_dev` | `sound_transit_prod` |
| `schema_bronze` | both bundles | `st_edp_bronze` | `st_edp_bronze` |
| `schema_silver` | both bundles | `st_edp_silver` | `st_edp_silver` |
| `schema_gold` | both bundles | `st_edp_gold` | `st_edp_gold` |
| `node_type` | workloads | `Standard_DS3_v2` | `Standard_DS3_v2` |
| `spark_version` | workloads | `15.4.x-scala2.12` | `15.4.x-scala2.12` |
| `dev_principal` | shared | `clint.whetten@databricks.com` | — |

Override any value per target in the `targets:` block, or on the CLI with
`--var "catalog=other_catalog"`.
