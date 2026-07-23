import dlt
from pyspark.sql.functions import current_timestamp, col, size, from_utc_timestamp
from pyspark.sql.types import StructType, StructField, StringType, LongType, ArrayType
from databricks.sdk.runtime import spark

UC_CATALOG = spark.conf.get("uc_catalog", "dev_catalog")
UC_SCHEMA = spark.conf.get("uc_schema", "raw_knaq")
UC_VOLUME = spark.conf.get("uc_volume", "raw_api_volume")
SUBDIR = spark.conf.get("subdir_knaq_equipment", "knaq_equipment")

SOURCE_PATH = f"/Volumes/{UC_CATALOG}/{UC_SCHEMA}/{UC_VOLUME}/{SUBDIR}"
PACIFIC_TZ = "America/Los_Angeles"

equipment_item_schema = StructType(
    [
        StructField("asset_id", StringType(), True),
        StructField("building", StringType(), True),
        StructField("department", StringType(), True),
        StructField("equipment_name", StringType(), True),
        StructField("equipment_type", StringType(), True),
        StructField("id", StringType(), True),
    ]
)

source_schema = StructType(
    [
        StructField("api_url", StringType(), True),
        StructField("batch_id", StringType(), True),
        StructField("fetched_at", StringType(), True),
        StructField("next_cursor", StringType(), True),
        StructField("page_number", LongType(), True),
        StructField("payload", StructType([StructField("equipment", ArrayType(equipment_item_schema), True)]), True),
        StructField("status", LongType(), True),
    ]
)


@dlt.table(
    name="raw_knaq.knaq_equipment_raw",
    comment="Raw KNAQ equipment API landed as NDJSON from raw_api_volume.",
    table_properties={
        "quality": "raw",
    },
)
@dlt.expect_or_fail(
    "equipment_endpoint_returned_records",
    "equipment_count > 0"
)
def knaq_equipment_raw():
    return (
        spark.read.schema(source_schema)
        .json(SOURCE_PATH)
        .withColumn("ingested_at", from_utc_timestamp(current_timestamp(), PACIFIC_TZ))
        .withColumn("ingest_file_path", col("_metadata.file_path"))
        .withColumn("equipment_count", size(col("payload.equipment")))
    )
