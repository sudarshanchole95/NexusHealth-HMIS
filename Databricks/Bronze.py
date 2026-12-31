import logging
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, current_timestamp, from_json, input_file_name, lit
from pipeline_config import ENTITIES, GENERIC_RECORD_JSON_SCHEMA, MEDICATION_JSON_SCHEMA, get_runtime_config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("nexus.bronze")


def ingest_entity_to_bronze(spark, cfg, entity: str) -> int:
    src_path = f"{cfg['source_volume']}/{entity}"
    target_table = f"{cfg['catalog']}.{cfg['bronze_schema']}.bronze_{entity}"

    raw_df = (
        spark.read.parquet(src_path)
        .withColumn("_ingested_at", current_timestamp())
        .withColumn("_source_file", input_file_name())
        .withColumn("_entity", lit(entity))
    )

    # Parse embedded JSON string column if present (e.g., Kafka-to-Parquet `data` column)
    if "data" in raw_df.columns:
        json_schema = MEDICATION_JSON_SCHEMA if entity == "medications" else GENERIC_RECORD_JSON_SCHEMA
        parsed_df = raw_df.withColumn("parsed_data", from_json(col("data").cast("string"), json_schema))
        projected_df = parsed_df.select(
            *[c for c in raw_df.columns if c != "data"],
            col("data").cast("string").alias("_raw_json"),
            col("parsed_data.*"),
        )
    else:
        projected_df = raw_df

    input_count = projected_df.count()
    assert input_count > 0, f"Bronze source empty for {entity}: {src_path}"

    # Idempotent partition/batch replacement by source file set or full overwrite for batch drops
    (
        projected_df.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .saveAsTable(target_table)
    )

    written_count = spark.table(target_table).count()
    assert written_count == input_count, f"Row-count mismatch on {target_table}: {written_count} != {input_count}"
    logger.info("Bronze %s complete: %s rows -> %s", entity, written_count, target_table)
    return written_count


def main():
    spark = SparkSession.builder.appName("NexusBronzeIngestion").getOrCreate()
    cfg = get_runtime_config(spark)
    for entity in ENTITIES:
        ingest_entity_to_bronze(spark, cfg, entity)


if __name__ == "__main__":
    main()