import dlt
from pyspark.sql.functions import col, trim

STANDARDIZED_TABLE = "standardized_knaq.knaq_equipment"


@dlt.table(
    name="curated_knaq.knaq_equipment",
    comment="Curated dimension table for KNAQ equipment, with one row per unique equipment.",
    table_properties={"quality": "curated"},
)
@dlt.expect_or_drop("valid_equipment_id", "equipment_id IS NOT NULL AND equipment_id <> ''")
def knaq_equipment_curated():
    df = dlt.read(STANDARDIZED_TABLE)

    curated = df.select(
        col("equipment_id"),
        trim(col("building")).alias("building"),
        trim(col("equipment_name")).alias("equipment_name"),
        trim(col("asset_id")).alias("asset_id"),
        trim(col("equipment_type")).alias("equipment_type"),
        trim(col("department")).alias("department"),
        col("batch_id"),
        col("fetched_at"),
        col("ingested_at"),
        col("ingest_file_path"),
    ).dropDuplicates(["equipment_id"])

    return curated
