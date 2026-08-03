import os
from datetime import datetime, timedelta
from uploader import upload_to_s3
import pandas as pd
import psycopg2

from config import DB_CONFIG, RAW_DATA_FOLDER
from checkpoint import (
    create_checkpoint_table,
    get_checkpoint,
    update_checkpoint
)


# -----------------------------
# Database Connection
# -----------------------------
def get_connection():

    return psycopg2.connect(
        host=DB_CONFIG["host"],
        database=DB_CONFIG["database"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        port=DB_CONFIG["port"]
    )


# -----------------------------
# Main Pipeline
# -----------------------------
def run_pipeline(table_name):

    create_checkpoint_table()

    connection = get_connection()

    cursor = connection.cursor()

    # Last Checkpoint
    checkpoint = get_checkpoint(table_name)

    # Count Incremental Records
    cursor.execute(f"""
        SELECT COUNT(*)
        FROM "{table_name}"
        WHERE updated_at > %s;
    """, (checkpoint,))

    record_count = cursor.fetchone()[0]

    # 2 Hour Buffer Logic
    time_difference = datetime.now() - checkpoint

    if record_count < 5000 and time_difference < timedelta(hours=2):

        print("Batch Not Ready")
        print(f"New Records : {record_count}")

        cursor.close()
        connection.close()

        return

    print(f"Processing {record_count} Records...")

    # Extract Data
    query = f"""
        SELECT *
        FROM "{table_name}"
        WHERE updated_at > %s
        ORDER BY updated_at;
    """

    df = pd.read_sql(query, connection, params=(checkpoint,))

    if df.empty:

        print("No New Data Found")

        cursor.close()
        connection.close()

        return

    # Save Parquet
    os.makedirs(RAW_DATA_FOLDER, exist_ok=True)

    file_name = f"{table_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.parquet"

    file_path = os.path.join(RAW_DATA_FOLDER, file_name)

    df.to_parquet(file_path, index=False)
    upload_to_s3(file_path, table_name)

    print(f"Parquet Saved : {file_path}")

    # Update Checkpoint
    latest_checkpoint = df["updated_at"].max()

    update_checkpoint(table_name, latest_checkpoint)

    print("Checkpoint Updated Successfully")

    cursor.close()
    connection.close()


# -----------------------------
# Run
# -----------------------------
if __name__ == "__main__":

    run_pipeline("patients")