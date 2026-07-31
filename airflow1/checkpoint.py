import psycopg2
from datetime import datetime
from config import DB_CONFIG

CHECKPOINT_TABLE = "etl_checkpoint"

print(DB_CONFIG)
def get_connection():
    return psycopg2.connect(
        host=DB_CONFIG["host"],
        database=DB_CONFIG["database"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        port=DB_CONFIG["port"]
    )


def create_checkpoint_table():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS etl_checkpoint (
                table_name VARCHAR(100) PRIMARY KEY,
                last_checkpoint TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        connection.commit()

    finally:
        cursor.close()
        connection.close()


def get_checkpoint(table_name):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT last_checkpoint
            FROM etl_checkpoint
            WHERE table_name = %s;
        """, (table_name,))

        result = cursor.fetchone()

        if result is None or result[0] is None:
            return datetime.min

        return result[0]

    finally:
        cursor.close()
        connection.close()


def update_checkpoint(table_name, checkpoint_time):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO etl_checkpoint(table_name, last_checkpoint)
            VALUES(%s, %s)

            ON CONFLICT(table_name)

            DO UPDATE SET
                last_checkpoint = EXCLUDED.last_checkpoint,
                updated_at = CURRENT_TIMESTAMP;
        """, (table_name, checkpoint_time))

        connection.commit()

    finally:
        cursor.close()
        connection.close()