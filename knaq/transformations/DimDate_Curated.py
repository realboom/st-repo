import dlt
from databricks.sdk.runtime import spark
from pyspark.sql.functions import (
    col,
    date_format,
    dayofmonth,
    dayofweek,
    month,
    quarter,
    weekofyear,
    year,
)


@dlt.table(
    name="curated_knaq.dim_date",
    comment="A date dimension table with one row per day, covering a wide range of dates.",
    table_properties={
        "quality": "curated",
    },
)
def dim_date():

    start_date = "2000-01-01"
    end_date = "2035-12-31"

    df = spark.sql(f"""
        SELECT explode(sequence(
                  to_date('{start_date}'),
                  to_date('{end_date}'),
                  interval 1 day
        )) AS date
        """)

    return (
        df.withColumn("date_key", date_format("date", "yyyyMMdd").cast("int"))
        .withColumn("year", year("date"))
        .withColumn("month", month("date"))
        .withColumn("month_name", date_format("date", "MMMM"))
        .withColumn("quarter", quarter("date"))
        .withColumn("day_of_month", dayofmonth("date"))
        .withColumn("day_of_week", dayofweek("date"))
        .withColumn("day_name", date_format("date", "EEEE"))
        .withColumn("week_of_year", weekofyear("date"))
        .withColumn("is_weekend", col("day_of_week").isin([1, 7]))
    )
