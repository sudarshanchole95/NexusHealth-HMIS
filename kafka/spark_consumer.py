import os

from pyspark.sql import SparkSession
from pyspark.sql.functions import col


# ---------------------------------------------------------
# PATHS
# ---------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

OUTPUT_DIR = os.path.join(BASE_DIR, "parquet_batch")


# ---------------------------------------------------------
# KAFKA CONFIG
# ---------------------------------------------------------

KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"

TOPICS = [
    "patients",
    "encounters",
    "medications",
    "allergies",
    "conditions"
]


# ---------------------------------------------------------
# SPARK SESSION
# ---------------------------------------------------------

spark = (
    SparkSession.builder
    .appName("NexusHealthKafkaBatchConsumer")
    .master("local[2]")
    .config("spark.driver.memory", "4g")
    .config("spark.sql.shuffle.partitions", "6")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")


print("=" * 70)
print("NEXUS HEALTH - KAFKA TO PARQUET")
print("=" * 70)
print("Kafka       :", KAFKA_BOOTSTRAP_SERVERS)
print("Output      :", OUTPUT_DIR)
print("Topics      :", TOPICS)
print("=" * 70)


# ---------------------------------------------------------
# PROCESS EACH KAFKA TOPIC
# ---------------------------------------------------------

for topic in TOPICS:

    print()
    print("-" * 70)
    print(f"Reading Kafka topic: {topic}")
    print("-" * 70)

    try:

        # Read all existing Kafka data in batch mode
        kafka_df = (
            spark.read
            .format("kafka")
            .option(
                "kafka.bootstrap.servers",
                KAFKA_BOOTSTRAP_SERVERS
            )
            .option("subscribe", topic)
            .option("startingOffsets", "earliest")
            .option("endingOffsets", "latest")
            .option("failOnDataLoss", "false")
            .load()
        )

        # Convert Kafka binary columns to strings
        result_df = kafka_df.select(
            col("topic"),
            col("partition"),
            col("offset"),
            col("timestamp"),
            col("key").cast("string").alias("record_key"),
            col("value").cast("string").alias("data")
        )

        # Show count
        count = result_df.count()

        print(f"Records found: {count}")

        if count == 0:
            print(f"No data found for topic: {topic}")
            continue

        # Topic-specific output directory
        topic_output = os.path.join(
            OUTPUT_DIR,
            topic
        )

        # Write Parquet
        (
            result_df
            .write
            .mode("overwrite")
            .parquet(topic_output)
        )

        print(f"SUCCESS: {topic}")
        print(f"Parquet path: {topic_output}")

    except Exception as e:

        print(f"ERROR processing topic: {topic}")
        print(str(e))


# ---------------------------------------------------------
# FINISH
# ---------------------------------------------------------

print()
print("=" * 70)
print("ALL TOPICS PROCESSED")
print("=" * 70)

spark.stop()

print("Spark stopped successfully.")
print("Kafka -> Parquet pipeline completed.")