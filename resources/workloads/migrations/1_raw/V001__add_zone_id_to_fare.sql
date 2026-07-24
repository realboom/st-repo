-- Migration V001 — add fare zone to fare_transactions.
-- Run-once, forward-only. Applied exactly once per catalog via the migration ledger.
-- Additive change (nullable column) — safe for downstream consumers.
ALTER TABLE {catalog}.{schema_raw}.fare_transactions
  ADD COLUMN zone_id STRING COMMENT 'Fare zone';
