import logging
from pyspark.sql import SparkSession, Window
from pyspark.sql.functions import (
    avg, col, count, countDistinct, date_trunc, desc, expr, lag, round as spark_round, sum as spark_sum, when
)
from pipeline_config import get_runtime_config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("nexus.gold")


def _write_gold_and_csv(df, spark, cfg, table_name: str):
    fq_table = f"{cfg['catalog']}.{cfg['gold_schema']}.{table_name}"
    df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(fq_table)

    row_cnt = spark.table(fq_table).count()
    assert row_cnt >= 0
    logger.info("Gold %s written: %s rows", fq_table, row_cnt)

    # Coalesce to 1 part for clean Tableau CSV ingestion
    csv_dir = f"{cfg['export_volume']}/{table_name}"
    (
        spark.table(fq_table)
        .coalesce(1)
        .write.mode("overwrite")
        .option("header", "true")
        .csv(csv_dir)
    )
    logger.info("Exported CSV -> %s", csv_dir)


def main():
    spark = SparkSession.builder.appName("NexusGoldAnalyticsExport").getOrCreate()
    cfg = get_runtime_config(spark)
    s = f"{cfg['catalog']}.{cfg['silver_schema']}"

    patients = spark.table(f"{s}.silver_patients")
    encounters = spark.table(f"{s}.silver_encounters")
    conditions = spark.table(f"{s}.silver_conditions")
    medications = spark.table(f"{s}.silver_medications")

    # 1. KPI Summary
    gold_kpi_summary = spark.createDataFrame([(
        patients.select(countDistinct("patient_id")).first()[0],
        encounters.select(countDistinct("encounter_id")).first()[0],
        conditions.select(countDistinct("condition_code")).first()[0],
        spark_round(medications.agg(spark_sum("total_cost_usd")).first()[0] or 0.0, 2),
    )], ["total_patients", "total_encounters", "unique_conditions", "total_medication_cost_usd"])
    _write_gold_and_csv(gold_kpi_summary, spark, cfg, "gold_kpi_summary")

    # 2. Patient Status
    gold_patient_status = (
        patients.groupBy("is_deceased")
        .agg(countDistinct("patient_id").alias("patient_count"))
        .withColumn("patient_status", when(col("is_deceased"), "Deceased").otherwise("Active"))
        .select("patient_status", "patient_count")
    )
    _write_gold_and_csv(gold_patient_status, spark, cfg, "gold_patient_status")

    # 3. Top 10 Conditions
    gold_top_10_conditions = (
        conditions.groupBy("condition_code", "condition_desc")
        .agg(count("*").alias("occurrence_count"), countDistinct("patient_id").alias("affected_patients"))
        .orderBy(desc("occurrence_count"))
        .limit(10)
    )
    _write_gold_and_csv(gold_top_10_conditions, spark, cfg, "gold_top_10_conditions")

    # 4. Encounters Over Time
    gold_encounters_over_time = (
        encounters.withColumn("encounter_month", date_trunc("month", col("start_ts")).cast("date"))
        .filter(col("encounter_month").isNotNull())
        .groupBy("encounter_month", "encounter_class")
        .agg(countDistinct("encounter_id").alias("encounter_count"), countDistinct("patient_id").alias("unique_patients"))
        .orderBy("encounter_month", "encounter_class")
    )
    _write_gold_and_csv(gold_encounters_over_time, spark, cfg, "gold_encounters_over_time")

    # 5. Patients by State
    gold_patients_by_state = (
        patients.groupBy("state_code")
        .agg(countDistinct("patient_id").alias("patient_count"))
        .orderBy(desc("patient_count"))
    )
    _write_gold_and_csv(gold_patients_by_state, spark, cfg, "gold_patients_by_state")

    # 6. Encounter Class & Medication Spend Metrics (closest available join without providers table)
    gold_encounter_class_metrics = (
        encounters.join(medications, on=["patient_id", "encounter_id"], how="left")
        .groupBy("encounter_class")
        .agg(
            countDistinct("encounter_id").alias("encounter_count"),
            spark_round(spark_sum("total_cost_usd"), 2).alias("total_medication_cost_usd"),
            spark_round(avg("total_cost_usd"), 2).alias("avg_medication_cost_usd"),
        )
        .orderBy(desc("total_medication_cost_usd"))
    )
    _write_gold_and_csv(gold_encounter_class_metrics, spark, cfg, "gold_encounter_class_metrics")

    # 7. Length of Stay & 30-Day Readmission Proxy
    los_df = encounters.withColumn(
        "los_hours",
        when(col("stop_ts").isNotNull() & col("start_ts").isNotNull(),
             (col("stop_ts").cast("long") - col("start_ts").cast("long")) / 3600.0)
    )
    win = Window.partitionBy("patient_id").orderBy("start_ts")
    readmit_df = los_df.withColumn("prev_stop_ts", lag("stop_ts").over(win)).withColumn(
        "is_30d_readmission",
        when(
            (col("start_ts").cast("long") - col("prev_stop_ts").cast("long")) <= 30 * 86400,
            1,
        ).otherwise(0),
    )
    gold_readmission_and_los = (
        readmit_df.groupBy("encounter_class")
        .agg(
            spark_round(avg("los_hours"), 2).alias("avg_length_of_stay_hours"),
            spark_sum("is_30d_readmission").alias("readmissions_within_30d"),
            countDistinct("encounter_id").alias("total_encounters"),
        )
        .orderBy(desc("readmissions_within_30d"))
    )
    _write_gold_and_csv(gold_readmission_and_los, spark, cfg, "gold_readmission_and_los")


if __name__ == "__main__":
    main()