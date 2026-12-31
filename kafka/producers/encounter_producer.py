import os
import sys
import json
import logging


# --------------------------------------------------
# Project Paths
# --------------------------------------------------

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
KAFKA_DIR = os.path.dirname(CURRENT_DIR)

sys.path.insert(0, KAFKA_DIR)


# --------------------------------------------------
# Imports
# --------------------------------------------------

from kafka import KafkaProducer

from database import get_connection
from config import KAFKA_CONFIG, TOPICS, PRODUCER_CONFIG


# --------------------------------------------------
# Directories
# --------------------------------------------------

LOG_DIR = os.path.join(
    KAFKA_DIR,
    "logs"
)

CHECKPOINT_DIR = os.path.join(
    KAFKA_DIR,
    "checkpoints"
)

os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(CHECKPOINT_DIR, exist_ok=True)


# --------------------------------------------------
# Logging
# --------------------------------------------------

LOG_FILE = os.path.join(
    LOG_DIR,
    "kafka_pipeline.log"
)

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Checkpoint
# --------------------------------------------------

CHECKPOINT_FILE = os.path.join(
    CHECKPOINT_DIR,
    "encounters_checkpoint.json"
)


def get_checkpoint():

    if not os.path.exists(CHECKPOINT_FILE):
        return None

    try:

        with open(CHECKPOINT_FILE, "r") as file:
            checkpoint = json.load(file)

        return checkpoint.get("last_updated_at")

    except Exception as e:

        logger.error(
            f"Failed to read encounters checkpoint: {e}"
        )

        return None


def save_checkpoint(last_updated_at):

    try:

        with open(CHECKPOINT_FILE, "w") as file:

            json.dump(
                {
                    "last_updated_at": last_updated_at
                },
                file,
                indent=4
            )

        logger.info(
            f"Encounters checkpoint saved: {last_updated_at}"
        )

    except Exception as e:

        logger.error(
            f"Failed to save encounters checkpoint: {e}"
        )


# --------------------------------------------------
# Kafka Producer
# --------------------------------------------------

def create_producer():

    producer = KafkaProducer(
        bootstrap_servers=KAFKA_CONFIG["bootstrap_servers"],
        acks=PRODUCER_CONFIG["acks"],
        retries=PRODUCER_CONFIG["retries"],
        key_serializer=lambda key: key.encode("utf-8"),
        value_serializer=lambda value: json.dumps(value).encode("utf-8")
    )

    logger.info(
        "Kafka producer connected successfully"
    )

    return producer


# --------------------------------------------------
# Encounter Producer
# --------------------------------------------------

def produce_encounters():

    producer = None
    connection = None
    cursor = None

    try:

        logger.info(
            "========================================"
        )

        logger.info(
            "Encounter producer started"
        )

        # --------------------------------------------------
        # Read checkpoint
        # --------------------------------------------------

        last_checkpoint = get_checkpoint()

        logger.info(
            f"Last encounters checkpoint: {last_checkpoint}"
        )

        # --------------------------------------------------
        # Connect to RDS
        # --------------------------------------------------

        connection = get_connection()
        cursor = connection.cursor()

        logger.info(
            "Connected to RDS successfully"
        )

        # --------------------------------------------------
        # Fetch encounters
        # --------------------------------------------------

        if last_checkpoint:

            query = """
                SELECT *
                FROM encounters
                WHERE updated_at > %s
                ORDER BY updated_at
            """

            cursor.execute(
                query,
                (last_checkpoint,)
            )

        else:

            query = """
                SELECT *
                FROM encounters
                ORDER BY updated_at
            """

            cursor.execute(query)

        rows = cursor.fetchall()

        columns = [
            description[0]
            for description in cursor.description
        ]

        logger.info(
            f"Records fetched from RDS: {len(rows)}"
        )

        # --------------------------------------------------
        # No new records
        # --------------------------------------------------

        if not rows:

            logger.info(
                "No new or updated encounter records found"
            )

            return

        # --------------------------------------------------
        # Create Kafka producer
        # --------------------------------------------------

        producer = create_producer()

        messages_sent = 0
        latest_updated_at = last_checkpoint

        # --------------------------------------------------
        # Send records
        # --------------------------------------------------

        for row in rows:

            encounter = dict(
                zip(columns, row)
            )

            encounter_id = encounter["id"]

            # Convert datetime values
            for key, value in encounter.items():

                if hasattr(value, "isoformat"):

                    encounter[key] = value.isoformat()

            latest_updated_at = encounter["updated_at"]

            # --------------------------------------------------
            # Send to Kafka
            # --------------------------------------------------

            future = producer.send(
                TOPICS["encounters"],
                key=str(encounter_id),
                value=encounter
            )

            # Wait for Kafka acknowledgement
            future.get(timeout=10)

            messages_sent += 1

        # --------------------------------------------------
        # Flush
        # --------------------------------------------------

        producer.flush()

        logger.info(
            f"Messages successfully sent to Kafka: {messages_sent}"
        )

        # --------------------------------------------------
        # Save checkpoint
        # --------------------------------------------------

        if messages_sent > 0:

            save_checkpoint(
                latest_updated_at
            )

        logger.info(
            "Encounter producer completed successfully"
        )

        logger.info(
            "========================================"
        )

    except Exception as e:

        logger.exception(
            f"Encounter producer failed: {e}"
        )

        raise

    finally:

        if producer:
            producer.close()

        if cursor:
            cursor.close()

        if connection:
            connection.close()

        logger.info(
            "Encounter producer resources closed"
        )


# --------------------------------------------------
# Main
# --------------------------------------------------

if __name__ == "__main__":

    produce_encounters()