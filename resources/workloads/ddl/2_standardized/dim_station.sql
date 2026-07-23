-- Baseline table definition (idempotent) — a conformed dimension in silver.
-- Placeholders {catalog}/{schema_standardized} are substituted by the runner notebook.
CREATE TABLE IF NOT EXISTS {catalog}.{schema_standardized}.dim_station (
  station_id   STRING NOT NULL COMMENT 'Station natural key',
  station_name STRING          COMMENT 'Station display name',
  line         STRING          COMMENT 'Transit line',
  is_active    BOOLEAN         COMMENT 'Currently in service'
)
USING DELTA
TBLPROPERTIES (
  'delta.columnMapping.mode' = 'name'
);
