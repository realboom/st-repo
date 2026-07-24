-- Baseline table definition (idempotent — safe to run on every deploy).
-- Placeholders {catalog}/{schema_raw} are substituted by the runner notebook.
-- Schema CHANGES do NOT go here; add a versioned migration under ../../migrations/.
-- columnMapping is enabled so future rename/drop-column migrations are possible.
CREATE TABLE IF NOT EXISTS {catalog}.{schema_raw}.fare_transactions (
  txn_id      STRING  NOT NULL COMMENT 'Fare transaction id',
  station_id  STRING           COMMENT 'Origin station',
  amount      DECIMAL(10,2)    COMMENT 'Fare amount',
  event_ts    TIMESTAMP        COMMENT 'Transaction timestamp'
)
USING DELTA
CLUSTER BY (event_ts)
TBLPROPERTIES (
  'delta.columnMapping.mode' = 'name',
  'delta.enableDeletionVectors' = 'true'
);
