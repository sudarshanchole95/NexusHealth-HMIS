import os
import boto3

from config import AWS_CONFIG, S3_BUCKET


def upload_to_s3(file_path, table_name):

    s3 = boto3.client(
        "s3",
        aws_access_key_id=AWS_CONFIG["access_key"],
        aws_secret_access_key=AWS_CONFIG["secret_key"],
        region_name=AWS_CONFIG["region"]
    )

    # Local file name
    file_name = os.path.basename(file_path)

    # S3 path (folder/file)
    s3_key = f"{table_name}/{file_name}"

    # Upload file
    s3.upload_file(
        Filename=file_path,
        Bucket=S3_BUCKET,
        Key=s3_key
    )

    print(f"✅ {s3_key} Uploaded Successfully")