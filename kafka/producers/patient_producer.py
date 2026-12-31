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
    "patients_checkpoint.json"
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
            f"Failed to read checkpoint: {e}"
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
            f"Checkpoint saved: {last_updated_at}"
        )

    except Exception as e:

        logger.error(
            f"Failed to save checkpoint: {e}"
        )


# --------------------------------------------------
# Kafka Producer
# --------------------------------------------------

def create_producer():

    try:

        producer = KafkaProducer(

            bootstrap_servers=
                KAFKA_CONFIG["bootstrap_servers"],

            acks=
                PRODUCER_CONFIG["acks"],

            retries=
                PRODUCER_CONFIG["retries"],

            key_serializer=
                lambda key: key.encode("utf-8"),

            value_serializer=
                lambda value:
                    json.dumps(value).encode("utf-8")
        )

        logger.info(
            "Kafka producer connected successfully"
        )

        return producer

    except Exception as e:

        logger.error(
            f"Failed to create Kafka producer: {e}"
        )

        raise


# --------------------------------------------------
# Patient Producer
# --------------------------------------------------

def produce_patients():

    producer = None
    connection = None
    cursor = None

    try:

        logger.info(
            "========================================"
        )

        logger.info(
            "Patient producer started"
        )

        # --------------------------------------------------
        # Read checkpoint
        # --------------------------------------------------

        last_checkpoint = get_checkpoint()

        logger.info(
            f"Last checkpoint: {last_checkpoint}"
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
        # Fetch patients
        # --------------------------------------------------

        if last_checkpoint:

            query = """
                SELECT *
                FROM patients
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
                FROM patients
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
        # If no new records
        # --------------------------------------------------

        if not rows:

            logger.info(
                "No new or updated patient records found"
            )

            return

        # --------------------------------------------------
        # Create Kafka producer
        # --------------------------------------------------

        producer = create_producer()

        messages_sent = 0
        latest_updated_at = last_checkpoint

        # --------------------------------------------------
        # Send records to Kafka
        # --------------------------------------------------

        for row in rows:

            patient = dict(
                zip(columns, row)
            )

            patient_id = patient["id"]

            updated_at = patient["updated_at"]

            # Convert datetime values to JSON-compatible strings

            for key, value in patient.items():

                if hasattr(value, "isoformat"):

                    patient[key] = value.isoformat()

            # Keep latest checkpoint value

            latest_updated_at = patient["updated_at"]

            # --------------------------------------------------
            # Send message
            # --------------------------------------------------

            future = producer.send(

                TOPICS["patients"],

                key=str(patient_id),

                value=patient
            )

            # Wait for Kafka acknowledgement

            future.get(timeout=10)

            messages_sent += 1

        # --------------------------------------------------
        # Flush remaining messages
        # --------------------------------------------------

        producer.flush()

        logger.info(
            f"Messages successfully sent to Kafka: {messages_sent}"
        )

        # --------------------------------------------------
        # Save checkpoint only after successful sending
        # --------------------------------------------------

        if messages_sent > 0:

            save_checkpoint(
                latest_updated_at
            )

        logger.info(
            "Patient producer completed successfully"
        )

        logger.info(
            "========================================"
        )

    except Exception as e:

        logger.exception(
            f"Patient producer failed: {e}"
        )

        raise

    finally:

        # --------------------------------------------------
        # Close Kafka producer
        # --------------------------------------------------

        if producer:

            producer.close()

        # --------------------------------------------------
        # Close database resources
        # --------------------------------------------------

        if cursor:

            cursor.close()

        if connection:

            connection.close()

        logger.info(
            "Resources closed"
        )


# --------------------------------------------------
# Main
# --------------------------------------------------

if __name__ == "__main__":

    produce_patients()