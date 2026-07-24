-- Migration V002 — enforce non-negative fare amounts.
-- CHECK constraints are enforced on write; adding one validates existing rows first,
-- so this fails if the table already contains violating data (fix data, then re-run).
ALTER TABLE {catalog}.{schema_raw}.fare_transactions
  ADD CONSTRAINT amount_nonneg CHECK (amount >= 0);
