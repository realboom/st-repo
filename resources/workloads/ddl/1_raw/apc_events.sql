-- Baseline table definition (idempotent). APC = Automatic Passenger Counter.
-- Placeholders {catalog}/{schema_raw} are substituted by the runner notebook.
CREATE TABLE IF NOT EXISTS {catalog}.{schema_raw}.apc_events (
  event_id    STRING  NOT NULL COMMENT 'APC event id',
  vehicle_id  STRING           COMMENT 'Vehicle',
  boardings   INT              COMMENT 'Boardings counted',
  alightings  INT              COMMENT 'Alightings counted',
  event_ts    TIMESTAMP        COMMENT 'Event timestamp'
)
USING DELTA
CLUSTER BY (event_ts)
TBLPROPERTIES (
  'delta.columnMapping.mode' = 'name',
  'delta.enableDeletionVectors' = 'true'
);
