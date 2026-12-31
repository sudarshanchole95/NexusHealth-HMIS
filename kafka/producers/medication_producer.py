import os
import sys
import json
import logging

from kafka import KafkaProducer


# ==========================================
# Project Path
# ==========================================

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)


# ==========================================
# Imports
# ==========================================

from database import get_connection
from config import KAFKA_CONFIG, TOPICS, PRODUCER_CONFIG


# ==========================================
# Configuration
# ==========================================

BATCH_SIZE = 5000

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

LOG_DIR = os.path.join(
    BASE_DIR,
    "logs"
)

os.makedirs(
    LOG_DIR,
    exist_ok=True
)

LOG_FILE = os.path.join(
    LOG_DIR,
    "kafka_pipeline.log"
)


# ==========================================
# Logging
# ==========================================

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# ==========================================
# JSON Serializer
# ==========================================

def json_serializer(data):

    return json.dumps(
        data,
        default=str
    ).encode("utf-8")


# ==========================================
# Kafka Producer
# ==========================================

producer = KafkaProducer(

    bootstrap_servers=
        KAFKA_CONFIG["bootstrap_servers"],

    acks=
        PRODUCER_CONFIG["acks"],

    retries=
        PRODUCER_CONFIG["retries"],

    key_serializer=lambda key:
        key.encode("utf-8")
        if key is not None
        else None,

    value_serializer=
        json_serializer
)


# ==========================================
# Main Function
# ==========================================

def main():

    connection = None
    cursor = None

    total_sent = 0
    batch_number = 0

    try:

        print("\n===================================")
        print("MEDICATION PRODUCER STARTED")
        print("===================================\n")

        logger.info(
            "==================================="
        )

        logger.info(
            "MEDICATION PRODUCER STARTED"
        )

        logger.info(
            "==================================="
        )


        # ==================================
        # Connect to PostgreSQL
        # ==================================

        connection = get_connection()

        print("Connected to PostgreSQL.")

        logger.info(
            "Connected to PostgreSQL"
        )


        # ==================================
        # Server-Side Cursor
        # ==================================

        cursor = connection.cursor(
            name="medications_stream_cursor"
        )

        cursor.itersize = BATCH_SIZE


        # ==================================
        # Exact Medication Columns
        # ==================================

        columns = [
            "start",
            "stop",
            "patient",
            "payer",
            "encounter",
            "code",
            "description",
            "base_cost",
            "payer_coverage",
            "dispenses",
            "totalcost",
            "reasoncode",
            "reasondescription",
            "created_at",
            "updated_at"
        ]


        # ==================================
        # Query
        # ==================================

        query = """
            SELECT
                start,
                stop,
                patient,
                payer,
                encounter,
                code,
                description,
                base_cost,
                payer_coverage,
                dispenses,
                totalcost,
                reasoncode,
                reasondescription,
                created_at,
                updated_at
            FROM medications
            ORDER BY updated_at
        """


        cursor.execute(query)

        print(
            "Started reading medications in "
            f"batches of {BATCH_SIZE}..."
        )

        logger.info(
            "Started reading medications in "
            "batches of %s",
            BATCH_SIZE
        )


        # ==================================
        # Batch Processing
        # ==================================

        while True:

            rows = cursor.fetchmany(
                BATCH_SIZE
            )

            if not rows:

                break


            batch_number += 1

            print(
                f"\nBatch {batch_number} fetched: "
                f"{len(rows)} records"
            )

            logger.info(
                "Batch %s fetched: %s records",
                batch_number,
                len(rows)
            )


            # ==================================
            # Send Current Batch to Kafka
            # ==================================

            futures = []


            for row in rows:

                record = dict(
                    zip(
                        columns,
                        row
                    )
                )


                # Patient ID as Kafka key

                patient_id = record[
                    "patient"
                ]


                future = producer.send(

                    TOPICS["medications"],

                    key=str(patient_id)
                    if patient_id is not None
                    else None,

                    value=record
                )


                futures.append(
                    future
                )


            # ==================================
            # Wait for Kafka Acknowledgement
            # ==================================

            for future in futures:

                future.get(
                    timeout=30
                )


            # ==================================
            # Flush Batch
            # ==================================

            producer.flush()


            total_sent += len(rows)


            print(
                f"Batch {batch_number} completed | "
                f"Total records sent: {total_sent}"
            )


            logger.info(
                "Batch %s completed | "
                "Total records sent: %s",
                batch_number,
                total_sent
            )


        # ==================================
        # Final Flush
        # ==================================

        producer.flush()


        # ==================================
        # Completed
        # ==================================

        print("\n===================================")
        print("MEDICATION PRODUCER COMPLETED")
        print(
            f"Total records sent: {total_sent}"
        )
        print("===================================\n")


        logger.info(
            "ALL MEDICATION RECORDS PROCESSED"
        )

        logger.info(
            "Total medication records sent: %s",
            total_sent
        )


    except Exception as e:

        logger.exception(
            "Medication producer failed: %s",
            str(e)
        )

        print(
            f"\nERROR: {e}"
        )


    finally:

        # ==================================
        # Close Cursor
        # ==================================

        if cursor:

            cursor.close()


        # ==================================
        # Close Database
        # ==================================

        if connection:

            connection.close()


        # ==================================
        # Close Kafka Producer
        # ==================================

        producer.close()


# ==========================================
# Program Entry Point
# ==========================================

if __name__ == "__main__":

    main()