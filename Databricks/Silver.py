import logging
from delta.tables import DeltaTable
from pyspark.sql import SparkSession, Window
from pyspark.sql.functions import (
    coalesce, col, current_timestamp, lower, regexp_replace,
    row_number, to_timestamp, trim, upper
)
from pipeline_config import get_runtime_config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("nexus.silver")

UUID_REGEX = r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"


def _dedupe(df, key_cols, order_cols):
    win = Window.partitionBy(*key_cols).orderBy(*[col(c).desc_nulls_last() for c in order_cols])
    return df.withColumn("_rn", row_number().over(win)).filter(col("_rn") == 1).drop("_rn")


def _upsert_delta(spark, df, target_table: str, merge_condition: str):
    if not spark.catalog.tableExists(target_table):
        df.write.format("delta").mode("overwrite").saveAsTable(target_table)
        return
    target = DeltaTable.forName(spark, target_table)
    (
        target.alias("t")
        .merge(df.alias("s"), merge_condition)
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )


def build_silver_patients(spark, cfg):
    src = spark.table(f"{cfg['catalog']}.{cfg['bronze_schema']}.bronze_patients")
    # Quarantine malformed patient IDs rather than silently corrupting downstream joins
    valid = src.filter(col("id").rlike(UUID_REGEX))
    quarantine = src.filter(~col("id").rlike(UUID_REGEX))
    if quarantine.limit(1).count() > 0:
        quarantine.write.format("delta").mode("append").saveAsTable(
            f"{cfg['catalog']}.{cfg['silver_schema']}.quarantine_patients"
        )

    cleaned = (
        valid.withColumn("patient_id", lower(trim(col("id"))))
        .withColumn("state_code", upper(trim(col("state"))))
        .withColumn("birth_ts", to_timestamp(col("birthdate")))
        .withColumn("death_ts", to_timestamp(col("deathdate")))
        .withColumn("updated_ts", coalesce(to_timestamp(col("updated_at")), col("_ingested_at")))
        .withColumn("is_deceased", col("death_ts").isNotNull())
        .withColumn("_silver_updated_at", current_timestamp())
    )
    deduped = _dedupe(cleaned, ["patient_id"], ["updated_ts", "_ingested_at"]).select(
        "patient_id", "state_code", "birth_ts", "death_ts", "is_deceased", "updated_ts", "_silver_updated_at"
    )
    target = f"{cfg['catalog']}.{cfg['silver_schema']}.silver_patients"
    _upsert_delta(spark, deduped, target, "t.patient_id = s.patient_id")
    assert spark.table(target).count() >= deduped.count()
    logger.info("Silver patients synced -> %s", target)


def build_silver_encounters(spark, cfg):
    src = spark.table(f"{cfg['catalog']}.{cfg['bronze_schema']}.bronze_encounters")
    cleaned = (
        src.filter(col("id").isNotNull() & col("patient").isNotNull())
        .withColumn("encounter_id", lower(trim(col("id"))))
        .withColumn("patient_id", lower(trim(col("patient"))))
        .withColumn("encounter_class", lower(trim(coalesce(col("encounterclass"), lit("unknown")))))
        .withColumn("start_ts", to_timestamp(col("start")))
        .withColumn("stop_ts", to_timestamp(col("stop")))
        .withColumn("updated_ts", coalesce(to_timestamp(col("updated_at")), col("_ingested_at")))
        .withColumn("_silver_updated_at", current_timestamp())
    )
    deduped = _dedupe(cleaned, ["encounter_id"], ["updated_ts", "_ingested_at"]).select(
        "encounter_id", "patient_id", "encounter_class", "start_ts", "stop_ts", "updated_ts", "_silver_updated_at"
    )
    target = f"{cfg['catalog']}.{cfg['silver_schema']}.silver_encounters"
    _upsert_delta(spark, deduped, target, "t.encounter_id = s.encounter_id")
    logger.info("Silver encounters synced -> %s", target)


def build_silver_conditions(spark, cfg):
    src = spark.table(f"{cfg['catalog']}.{cfg['bronze_schema']}.bronze_conditions")
    cleaned = (
        src.filter(col("patient").isNotNull() & col("code").isNotNull())
        .withColumn("patient_id", lower(trim(col("patient"))))
        .withColumn("encounter_id", lower(trim(col("encounter"))))
        .withColumn("condition_code", trim(col("code")))
        .withColumn("condition_desc", regexp_replace(trim(col("description")), r"\s+", " "))
        .withColumn("start_ts", to_timestamp(col("start")))
        .withColumn("stop_ts", to_timestamp(col("stop")))
        .withColumn("updated_ts", coalesce(to_timestamp(col("updated_at")), col("_ingested_at")))
        .withColumn("_silver_updated_at", current_timestamp())
    )
    deduped = _dedupe(cleaned, ["patient_id", "encounter_id", "condition_code", "start_ts"], ["updated_ts"]).select(
        "patient_id", "encounter_id", "condition_code", "condition_desc", "start_ts", "stop_ts", "updated_ts", "_silver_updated_at"
    )
    target = f"{cfg['catalog']}.{cfg['silver_schema']}.silver_conditions"
    _upsert_delta(spark, deduped, target, (
        "t.patient_id = s.patient_id AND t.encounter_id = s.encounter_id "
        "AND t.condition_code = s.condition_code AND t.start_ts = s.start_ts"
    ))
    logger.info("Silver conditions synced -> %s", target)


def build_silver_medications(spark, cfg):
    src = spark.table(f"{cfg['catalog']}.{cfg['bronze_schema']}.bronze_medications")
    cleaned = (
        src.filter(col("patient").isNotNull() & col("code").isNotNull())
        .withColumn("patient_id", lower(trim(col("patient"))))
        .withColumn("encounter_id", lower(trim(col("encounter"))))
        .withColumn("medication_code", trim(col("code")))
        .withColumn("medication_desc", trim(col("description")))
        .withColumn("base_cost_usd", coalesce(col("base_cost").cast("double"), lit(0.0)))
        .withColumn("payer_coverage_usd", coalesce(col("payer_coverage").cast("double"), lit(0.0)))
        .withColumn("dispenses_cnt", coalesce(col("dispenses").cast("int"), lit(0)))
        .withColumn("total_cost_usd", coalesce(col("totalcost").cast("double"), lit(0.0)))
        .withColumn("start_ts", to_timestamp(col("start")))
        .withColumn("stop_ts", to_timestamp(col("stop")))
        .withColumn("updated_ts", coalesce(to_timestamp(col("updated_at")), col("_ingested_at")))
        .withColumn("_silver_updated_at", current_timestamp())
    )
    deduped = _dedupe(cleaned, ["patient_id", "encounter_id", "medication_code", "start_ts"], ["updated_ts"]).select(
        "patient_id", "encounter_id", "medication_code", "medication_desc",
        "base_cost_usd", "payer_coverage_usd", "dispenses_cnt", "total_cost_usd",
        "start_ts", "stop_ts", "updated_ts", "_silver_updated_at"
    )
    target = f"{cfg['catalog']}.{cfg['silver_schema']}.silver_medications"
    _upsert_delta(spark, deduped, target, (
        "t.patient_id = s.patient_id AND t.encounter_id = s.encounter_id "
        "AND t.medication_code = s.medication_code AND t.start_ts = s.start_ts"
    ))
    logger.info("Silver medications synced -> %s", target)


def main():
    spark = SparkSession.builder.appName("NexusSilverConformance").getOrCreate()
    cfg = get_runtime_config(spark)
    build_silver_patients(spark, cfg)
    build_silver_encounters(spark, cfg)
    build_silver_conditions(spark, cfg)
    build_silver_medications(spark, cfg)


if __name__ == "__main__":
    main()