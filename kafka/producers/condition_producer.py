import os
import sys
import json
import logging
from datetime import datetime

import psycopg2
from kafka import KafkaProducer

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import get_connection
from config import KAFKA_CONFIG, TOPICS, PRODUCER_CONFIG


# -----------------------------
# Configuration
# -----------------------------

BATCH_SIZE = 5000

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CHECKPOINT_DIR = os.path.join(BASE_DIR, "checkpoints")
LOG_DIR = os.path.join(BASE_DIR, "logs")

CHECKPOINT_FILE = os.path.join(
    CHECKPOINT_DIR,
    "conditions_checkpoint.json"
)

LOG_FILE = os.path.join(
    LOG_DIR,
    "kafka_pipeline.log"
)

os.makedirs(CHECKPOINT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)


# -----------------------------
# Logging
# -----------------------------

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# -----------------------------
# JSON Serializer
# -----------------------------

def json_serializer(data):

    return json.dumps(
        data,
        default=str
    ).encode("utf-8")


# -----------------------------
# Kafka Producer
# -----------------------------

producer = KafkaProducer(

    bootstrap_servers=KAFKA_CONFIG["bootstrap_servers"],

    acks=PRODUCER_CONFIG["acks"],

    retries=PRODUCER_CONFIG["retries"],

    key_serializer=lambda key:
        key.encode("utf-8") if key else None,

    value_serializer=json_serializer
)


# -----------------------------
# Main
# -----------------------------

def main():

    connection = None
    cursor = None

    total_sent = 0

    try:

        logger.info("========================================")
        logger.info("CONDITION PRODUCER STARTED")
        logger.info("========================================")

        connection = get_connection()

        # Server-side cursor
        # This prevents 8.3M records from loading into RAM
        cursor = connection.cursor(
            name="conditions_stream_cursor"
        )

        cursor.itersize = BATCH_SIZE

        # IMPORTANT:
        # Read all historical conditions once
        cursor.execute("""
            SELECT
                start,
                stop,
                patient,
                encounter,
                system,
                code,
                description,
                created_at,
                updated_at
            FROM conditions
            ORDER BY updated_at
        """)

        logger.info(
            "Started reading conditions in batches of %s",
            BATCH_SIZE
        )

        batch_number = 0

        while True:

            rows = cursor.fetchmany(BATCH_SIZE)

            if not rows:
                break

            batch_number += 1

            logger.info(
                "Batch %s fetched: %s records",
                batch_number,
                len(rows)
            )

            futures = []

            for row in rows:

                record = {

                    "start": row[0],
                    "stop": row[1],
                    "patient": row[2],
                    "encounter": row[3],
                    "system": row[4],
                    "code": row[5],
                    "description": row[6],
                    "created_at": row[7],
                    "updated_at": row[8]
                }

                patient_id = str(row[2])

                future = producer.send(

                    TOPICS["conditions"],

                    key=patient_id,

                    value=record
                )

                futures.append(future)

            # Wait for complete batch
            for future in futures:

                future.get(timeout=30)

            producer.flush()

            total_sent += len(rows)

            logger.info(
                "Batch %s completed. Total records sent: %s",
                batch_number,
                total_sent
            )

            print(
                f"Batch {batch_number} completed | "
                f"Records sent: {total_sent}"
            )

        producer.flush()

        logger.info(
            "ALL CONDITIONS PROCESSED. Total records: %s",
            total_sent
        )

        print("\n========================================")
        print("CONDITION PRODUCER COMPLETED")
        print(f"Total records sent: {total_sent}")
        print("========================================")

        # Save checkpoint ONLY after complete historical load
        checkpoint = {
            "last_updated_at": datetime.now().isoformat(),
            "total_records_sent": total_sent,
            "status": "completed"
        }

        with open(
            CHECKPOINT_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                checkpoint,
                file,
                indent=4
            )

        logger.info(
            "Checkpoint saved: %s",
            checkpoint
        )

    except Exception as e:

        logger.exception(
            "Condition producer failed: %s",
            str(e)
        )

        print(
            f"\nERROR: {e}"
        )

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()

        producer.close()


if __name__ == "__main__":
    main()