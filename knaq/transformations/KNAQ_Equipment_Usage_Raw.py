import dlt
from pyspark.sql.functions import current_timestamp, col, from_utc_timestamp
from databricks.sdk.runtime import spark

UC_CATALOG = spark.conf.get("uc_catalog", "dev_catalog")
UC_SCHEMA = spark.conf.get("uc_schema", "raw_knaq")
UC_VOLUME = spark.conf.get("uc_volume", "raw_api_volume")
SUBDIR = spark.conf.get("subdir_knaq_equipment_usage", "knaq_equipment_usage")

SOURCE_PATH = f"/Volumes/{UC_CATALOG}/{UC_SCHEMA}/{UC_VOLUME}/{SUBDIR}"
PACIFIC_TZ = "America/Los_Angeles"

@dlt.table(
    name="raw_knaq.knaq_equipment_usage_raw",
    comment="Raw KNAQ equipment usage API snapshots landed as NDJSON from raw_api_volume.",
    table_properties={
        "quality": "raw",
    },
)
def knaq_equipment_usage_raw():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.inferColumnTypes", "true")
        .option("cloudFiles.includeExistingFiles", "true")
        .option("cloudFiles.schemaEvolutionMode", "addNewColumns")
        .load(SOURCE_PATH)
        .withColumn("ingested_at", from_utc_timestamp(current_timestamp(), PACIFIC_TZ))
        .withColumn("ingest_file_path", col("_metadata.file_path"))
    )
