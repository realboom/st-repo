-- Migration V003 — enrich dim_station with several attributes.
-- Demonstrates MULTIPLE statements in ONE migration file: the runner strips
-- comments then splits on ';', so you do NOT need one file per command.
-- All statements in this file are applied together and recorded once (as V003).
-- Additive, nullable columns — safe for downstream consumers.
ALTER TABLE {catalog}.{schema_standardized}.dim_station ADD COLUMN zone_id STRING COMMENT 'Fare zone the station belongs to';
ALTER TABLE {catalog}.{schema_standardized}.dim_station ADD COLUMN latitude DOUBLE COMMENT 'Station latitude';
ALTER TABLE {catalog}.{schema_standardized}.dim_station ADD COLUMN longitude DOUBLE COMMENT 'Station longitude';
ALTER TABLE {catalog}.{schema_standardized}.dim_station ADD COLUMN opened_date DATE COMMENT 'Date the station opened';
ALTER TABLE {catalog}.{schema_standardized}.dim_station SET TBLPROPERTIES ('quality' = 'silver');
