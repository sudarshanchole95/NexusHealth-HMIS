from pyspark.sql.types import DoubleType, IntegerType, StringType, StructField, StructType

ENTITIES = [
    "patients",
    "encounters",
    "conditions",
    "medications",
    "allergies",
]

MEDICATION_JSON_SCHEMA = StructType([
    StructField("start", StringType(), True),
    StructField("stop", StringType(), True),
    StructField("patient", StringType(), True),
    StructField("payer", StringType(), True),
    StructField("encounter", StringType(), True),
    StructField("code", StringType(), True),
    StructField("description", StringType(), True),
    StructField("base_cost", StringType(), True),
    StructField("payer_coverage", StringType(), True),
    StructField("dispenses", StringType(), True),
    StructField("totalcost", StringType(), True),
    StructField("reasoncode", StringType(), True),
    StructField("reasondescription", StringType(), True),
    StructField("created_at", StringType(), True),
    StructField("updated_at", StringType(), True),
])

GENERIC_RECORD_JSON_SCHEMA = StructType([
    StructField("id", StringType(), True),
    StructField("patient", StringType(), True),
    StructField("encounter", StringType(), True),
    StructField("code", StringType(), True),
    StructField("description", StringType(), True),
    StructField("start", StringType(), True),
    StructField("stop", StringType(), True),
    StructField("state", StringType(), True),
    StructField("deathdate", StringType(), True),
    StructField("updated_at", StringType(), True),
])

def get_runtime_config(spark):
    """Resolve parameters from Databricks widgets with safe defaults."""
    defaults = {
        "catalog": "nexus_health",
        "bronze_schema": "bronze",
        "silver_schema": "silver",
        "gold_schema": "gold",
        "source_volume": "/Volumes/nexus_health/raw/parquet_batch",
        "export_volume": "/Volumes/nexus_health/exports/tableau_gold",
    }
    cfg = {}
    for k, v in defaults.items():
        try:
            dbutils.widgets.text(k, v)
            cfg[k] = dbutils.widgets.get(k).strip()
        except NameError:
            cfg[k] = spark.conf.get(f"spark.nexus.{k}", v).strip()
    return cfg