# KNAQ mock data (for testing without the live API)

The KNAQ ingestion notebooks pull from the external `api.knaq.io` API (requires an API
key in secret scope `kv-edp-<env>`) and land NDJSON into the UC volume
`raw_knaq.raw_api_volume`. When you don't have API access, use this mock instead to
exercise the DLT pipeline end-to-end.

The mock reproduces the exact envelope the notebooks write:
`{fetched_at, batch_id, api_url, page_number, next_cursor, status, payload}` where
`payload` is the API response (`{"equipment":[...]}` or `{"usage":[...]}`).

## Steps (verified on dev 2026-07-23)

```bash
# 1. Pre-create the raw schema + landing volume (pipeline creates the rest on run)
#    CREATE SCHEMA IF NOT EXISTS <catalog>.raw_knaq;
#    CREATE VOLUME IF NOT EXISTS <catalog>.raw_knaq.raw_api_volume;

# 2. Generate the NDJSON locally
python3 generate_mock_ndjson.py            # writes to /tmp/knaq_mock/files/...

# 3. Upload to the volume via the Files API (handles spaces + creates parent dirs).
#    Land under the same subdir/department= layout the notebooks use:
#      knaq_equipment/department=<dept>/batch.ndjson
#      knaq_equipment_usage/department=<dept>/batch.ndjson
#    (databricks fs cp struggles with Volumes paths containing spaces; use
#     PUT /api/2.0/fs/files/<url-encoded-path>?overwrite=true)

# 4. Run the pipeline
databricks bundle run knaq_pipeline -t dev --profile <profile>
```

Expected result: raw (2 equipment files) -> standardized (5 equipment, 3 usage_daily)
-> curated (5 equipment, 3 usage_monthly), plus curated_knaq.dim_date.
