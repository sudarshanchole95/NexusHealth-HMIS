import os
import boto3
import pandas as pd
import psycopg2

from config import DB_CONFIG, AWS_CONFIG, S3_BUCKET, RAW_DATA_FOLDER


def get_connection():

    return psycopg2.connect(
        host=DB_CONFIG["host"],
        database=DB_CONFIG["database"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        port=DB_CONFIG["port"]
    )


def upload_to_s3(file_path, table_name):

    s3 = boto3.client(
        "s3",
        aws_access_key_id=AWS_CONFIG["access_key"],
        aws_secret_access_key=AWS_CONFIG["secret_key"],
        region_name=AWS_CONFIG["region"]
    )

    # Local file name
    file_name = os.path.basename(file_path)

    # Upload inside table folder
    s3_key = f"{table_name}/{file_name}"

    s3.upload_file(
        file_path,
        S3_BUCKET,
        s3_key
    )

    print(f"✅ {s3_key} uploaded successfully")


def process_table(table_name):

    print(f"\nProcessing : {table_name}")

    conn = get_connection()

    query = f'SELECT * FROM "{table_name}";'

    df = pd.read_sql(query, conn)

    conn.close()

    if df.empty:
        print("No Data Found")
        return

    os.makedirs(RAW_DATA_FOLDER, exist_ok=True)

    file_path = os.path.join(
        RAW_DATA_FOLDER,
        f"{table_name}.parquet"
    )

    df.to_parquet(file_path, index=False)

    print(f"✅ Parquet Created : {file_path}")

    upload_to_s3(file_path, table_name)


if __name__ == "__main__":

    tables = [
        "allergies",
        "careplans",
        "claims",
        "claims_transactions",
        "conditions",
        "devices",
        "encounters",
        "imaging_studies",
        "immunizations",
        "medications",
        "observations",
        "organizations",
        "patients",
        "payer_transitions",
        "payers",
        "procedures",
        "providers",
        "supplies"
    ]

    for table in tables:

        try:
            process_table(table)

        except Exception as e:
            print(f"❌ Error in {table} : {e}")

    print("\n🎉 All Tables Processed")