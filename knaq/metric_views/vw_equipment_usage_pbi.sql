-- Power BI WRAPPER VIEW over the mv_equipment_usage metric view (Appendix K, Option B:
-- wrapper view + import mode). Resolves MEASURE() so Power BI (or any tool) can query it
-- like a plain table — the metric logic stays in UC, nothing is rebuilt in Power BI.
--
-- Created + validated on the FEVM dev workspace 2026-07-23.
-- Grain is FIXED by the GROUP BY (Equipment Type x Building) — this is the "locked grain"
-- trade-off in Appendix K.6 Option B. Add another wrapper view for a different grain.
--
-- Databricks auto-applies WITH SCHEMA COMPENSATION when created without an explicit
-- schema-binding mode; set the mode explicitly if a stricter BI contract is wanted.
CREATE OR REPLACE VIEW sound_transit_dev.curated_knaq.vw_equipment_usage_pbi AS
SELECT
  `Equipment Type`,
  `Building`,
  MEASURE(`Total Trips`)      AS total_trips,
  MEASURE(`Avg Utilization`)  AS avg_utilization,
  MEASURE(`Device Count`)     AS device_count
FROM sound_transit_dev.curated_knaq.mv_equipment_usage
GROUP BY `Equipment Type`, `Building`;
