-- Curated serving VIEW. Unlike tables, a view needs NO migration files:
-- CREATE OR REPLACE VIEW is idempotent AND redefines in place, so to change the
-- view you just edit this file and redeploy — the create runner re-runs it every deploy.
-- (Caveat: CREATE OR REPLACE VIEW is DROP+CREATE, so it drops grants and the table_id;
--  for grant-sensitive views prefer ALTER VIEW. Fine here — no external grants yet.)
CREATE OR REPLACE VIEW {catalog}.{schema_curated}.vw_ridership_daily AS
SELECT
  vehicle_id,
  date_trunc('day', event_ts) AS ridership_date,
  count(*)          AS event_count,
  sum(boardings)    AS total_boardings,
  sum(alightings)   AS total_alightings
FROM {catalog}.{schema_raw}.apc_events
GROUP BY ALL;
