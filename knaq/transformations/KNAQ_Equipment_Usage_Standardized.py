import dlt
from pyspark.sql.functions import col, explode, size
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType, ArrayType

RAW_TABLE = "raw_knaq.knaq_equipment_usage_raw"

equipment_usage_schema = StructType(
    [
        StructField("device_id", StringType()),
        StructField("building", StringType()),
        StructField("equipment_name", StringType()),
        StructField("equipment_type", StringType()),
        StructField("start_date", StringType()),
        StructField("end_date", StringType()),
        StructField("record_count", IntegerType()),
        StructField("sum_trips", IntegerType()),
        StructField("avg_trips", DoubleType()),
        StructField("sum_motor_starts", IntegerType()),
        StructField("avg_motor_starts", DoubleType()),
        StructField("sum_runtime", DoubleType()),
        StructField("avg_runtime", DoubleType()),
        StructField("sum_door_cycles", IntegerType()),
        StructField("avg_door_cycles", DoubleType()),
        StructField("utilization", DoubleType()),
    ]
)

payload_schema = StructType(
    [
        StructField("usage", ArrayType(equipment_usage_schema), True),
    ]
)


@dlt.table(
    name="standardized_knaq.knaq_equipment_usage_daily",
    comment="Standardized KNAQ equipment usage, one row per equipment usage record.",
    table_properties={"quality": "standardized"},
)
def knaq_equipment_usage_standardized_daily():
    raw = dlt.read_stream(RAW_TABLE)

    # parsed = raw.withColumn(
    #     "parsed_payload",
    #     from_json(col("payload"), payload_schema)
    # )

    exploded = raw.where(col("payload.usage").isNotNull() & (size(col("payload.usage")) > 0)).withColumn(
        "usage", explode(col("payload.usage"))
    )

    return exploded.select(
        col("batch_id"),
        col("fetched_at"),
        col("ingested_at"),
        col("ingest_file_path"),
        col("department"),
        col("usage.device_id").alias("device_id"),
        col("usage.building").alias("building"),
        col("usage.equipment_name").alias("equipment_name"),
        col("usage.equipment_type").alias("equipment_type"),
        col("usage.start_date").alias("start_date"),
        col("usage.end_date").alias("end_date"),
        col("usage.record_count").alias("record_count"),
        col("usage.sum_trips").alias("sum_trips"),
        col("usage.avg_trips").alias("avg_trips"),
        col("usage.sum_motor_starts").alias("sum_motor_starts"),
        col("usage.avg_motor_starts").alias("avg_motor_starts"),
        col("usage.sum_runtime").alias("sum_runtime"),
        col("usage.avg_runtime").alias("avg_runtime"),
        col("usage.sum_door_cycles").alias("sum_door_cycles"),
        col("usage.avg_door_cycles").alias("avg_door_cycles"),
        col("usage.utilization").alias("utilization"),
    )
