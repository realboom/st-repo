from pyspark.sql import SparkSession
from datetime import datetime
from databricks.sdk.runtime import spark, dbutils
import argparse


def update_knaq_ingestion_control(
    spark: SparkSession,
    catalog: str,
    schema: str,
    pipeline_name: str,
    success_date: str,
) -> None:
    spark.sql(f"""
            MERGE INTO {catalog}.{schema}.knaq_ingestion_control AS c
            USING (
                SELECT '{pipeline_name}'        AS pipeline_name
                    ,DATE('{success_date}')  AS last_success_date
                    ,current_timestamp()     AS last_run_ts
            ) AS s
            ON c.pipeline_name = s.pipeline_name
            WHEN MATCHED THEN 
                UPDATE SET
                c.last_success_date = s.last_success_date,
                c.last_run_ts       = s.last_run_ts
            WHEN NOT MATCHED THEN 
                INSERT (pipeline_name, last_success_date, last_run_ts)
                VALUES (s.pipeline_name, s.last_success_date, s.last_run_ts)
        """)


parser = argparse.ArgumentParser()
parser.add_argument("--end_date", help="End date in YYYY-MM-DD format")
parser.add_argument("--catalog", help="Catalog name")
parser.add_argument("--raw_schema", help="Raw schema name")
args = parser.parse_args()

try:
    upstream_end_date = dbutils.jobs.taskValues.get(taskKey="run_KNAQ_Equipment_Usage_API_Ingestion", key="end_date")
except Exception:
    upstream_end_date = None

arg_end_date = args.end_date

# Collect available dates
dates = []

if upstream_end_date:
    dates.append(datetime.strptime(upstream_end_date, "%Y-%m-%d"))

if arg_end_date:
    dates.append(datetime.strptime(arg_end_date, "%Y-%m-%d"))

if not dates:
    raise ValueError("No end_date available from taskValues or job arguments.")

new_success_date = max(dates).strftime("%Y-%m-%d")

PIPELINE_NAME = "KNAQ_Equipment_usage_Ingestion"

update_knaq_ingestion_control(
    spark=spark,
    catalog=args.catalog,
    schema=args.raw_schema,
    pipeline_name=PIPELINE_NAME,
    success_date=new_success_date,
)
