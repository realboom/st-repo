import dlt
from pyspark.sql.functions import col, explode
from pyspark.sql.types import StructType, StructField, StringType, ArrayType

RAW_TABLE = "raw_knaq.knaq_equipment_raw"

equipment_schema = StructType(
    [
        StructField("id", StringType(), True),
        StructField("building", StringType(), True),
        StructField("equipment_name", StringType(), True),
        StructField("equipment_type", StringType(), True),
        StructField("asset_id", StringType(), True),
        StructField("department", StringType(), True),
    ]
)

payload_schema = StructType(
    [
        StructField("equipment", ArrayType(equipment_schema), True),
    ]
)


@dlt.table(
    name="standardized_knaq.knaq_equipment",
    comment="Standardized KNAQ equipment, one row per equipment record.",
    table_properties={"quality": "standardized"},
)
def knaq_equipment_standardized():
    raw = dlt.read(RAW_TABLE)

    # parsed = raw.withColumn(
    #     "parsed_payload",
    #     from_json(col("payload"), payload_schema)
    # )

    exploded = raw.withColumn("equipment", explode(col("payload.equipment")))

    return exploded.select(
        col("batch_id"),
        col("fetched_at"),
        col("ingested_at"),
        col("ingest_file_path"),
        col("equipment.id").alias("equipment_id"),
        col("equipment.building").alias("building"),
        col("equipment.equipment_name").alias("equipment_name"),
        col("equipment.asset_id").alias("asset_id"),
        col("equipment.equipment_type").alias("equipment_type"),
        col("equipment.department").alias("department"),
    )
