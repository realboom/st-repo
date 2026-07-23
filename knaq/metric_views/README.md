# KNAQ metric views (Appendix K proof-of-concept)

Demonstrates the Unity Catalog metric-view → Power BI delivery patterns from Appendix K
of the EDP Standards Review Tracker. Built + validated on the FEVM dev workspace 2026-07-23.

## Files

- `mv_equipment_usage.sql` — a UC **metric view** (CREATE VIEW ... WITH METRICS LANGUAGE YAML)
  over `curated_knaq.knaq_equipment_usage_monthly`. Dimensions: Building, Equipment Type,
  Department, Usage Month. Measures: Total Trips, Avg Utilization, Total Motor Starts,
  Device Count. This is where metric logic lives (single source of truth in UC).
- `vw_equipment_usage_pbi.sql` — the **wrapper view** (Appendix K, Option B) that resolves
  MEASURE() so Power BI can import it like a plain table at a fixed grain.

## How to recreate (after a FEVM rebuild)

These are demo artifacts on a workspace that rebuilds ~every 2 weeks. To recreate:

1. Ensure KNAQ curated data exists (run the KNAQ pipeline — see ../mock_data/README.md
   to land mock data, then `databricks bundle run pipeline_dlt_knaq -t dev`).
2. Run `mv_equipment_usage.sql`, then `vw_equipment_usage_pbi.sql` (via SQL editor,
   `databricks sql`, or the statements API). Metric views require DBR 16.4+ (17.3+ recommended).

## Validated behavior (2026-07-23)

- MEASURE() aggregates correctly at query grain (Elevator = 2880 trips / 2 devices;
  Escalator = 1440 / 1).
- `SELECT * FROM vw_equipment_usage_pbi` returns pre-resolved measures by
  Equipment Type x Building — the shape a Power BI import consumes, no MEASURE() needed
  by the caller.

## Not yet validated (needs real env / external tools)

- Option A (Sync Semantics → PBI semantic model): needs the Sync Semantics app + a Fabric SP.
- Option C (live DirectQuery from Power BI): needs an actual Power BI connection.
- Publishing through Sound Transit's private/gateway networking.
