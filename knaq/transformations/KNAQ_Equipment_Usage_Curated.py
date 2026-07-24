import dlt
from pyspark.sql.functions import col, to_date, date_trunc, last_day, count as f_count, sum as f_sum
from pyspark.sql.types import DoubleType, IntegerType, DateType

DAILY_TABLE = "standardized_knaq.knaq_equipment_usage_daily"


@dlt.table(name="curated_knaq.knaq_equipment_usage_monthly", comment="", table_properties={"quality": "curated"})
def knaq_equipment_usage_monthly():
    daily = dlt.read_stream(DAILY_TABLE)

    df = (
        daily.withColumn("start_dt", to_date(col("start_date")))
        .withColumn("month_start", date_trunc("month", col("start_dt")).cast("date"))
        .withColumn("month_end", last_day(col("month_start")))
    )

    g = df.groupBy("device_id", "building", "equipment_name", "equipment_type", "department", "month_start", "month_end").agg(
        f_count("*").alias("record_count"),
        f_sum("sum_trips").alias("sum_trips"),
        f_sum("sum_motor_starts").alias("sum_motor_starts"),
        f_sum("sum_runtime").alias("sum_runtime"),
        f_sum("sum_door_cycles").alias("sum_door_cycles"),
    )

    return g.select(
        col("device_id"),
        col("building"),
        col("equipment_name"),
        col("equipment_type"),
        col("department"),
        col("month_start").cast(DateType()).alias("start_date"),
        col("month_end").cast(DateType()).alias("end_date"),
        col("record_count").cast(IntegerType()).alias("record_count"),
        col("sum_trips").cast(DoubleType()).alias("sum_trips"),
        (col("sum_trips").cast(DoubleType()) / col("record_count").cast(DoubleType())).alias("avg_trips"),
        col("sum_motor_starts").cast(DoubleType()).alias("sum_motor_starts"),
        (col("sum_motor_starts").cast(DoubleType()) / col("record_count").cast(DoubleType())).alias("avg_motor_starts"),
        col("sum_runtime").cast(DoubleType()).alias("sum_runtime"),
        (col("sum_runtime").cast(DoubleType()) / col("record_count").cast(DoubleType())).alias("avg_runtime"),
        col("sum_door_cycles").cast(DoubleType()).alias("sum_door_cycles"),
        (col("sum_door_cycles").cast(DoubleType()) / col("record_count").cast(DoubleType())).alias("avg_door_cycles"),
        (col("sum_runtime").cast(DoubleType()) / (col("record_count").cast(DoubleType()) * 24.0)).alias("utilization"),
    )
