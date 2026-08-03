"""
Configuration settings for the EL Pipeline
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# =====================================================
# Load .env from Project Root
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH)


# =====================================================
# PostgreSQL Configuration
# =====================================================

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "port": int(os.getenv("DB_PORT", "5432")),
}


# =====================================================
# AWS Configuration
# =====================================================

AWS_CONFIG = {
    "access_key": os.getenv("AWS_ACCESS_KEY_ID"),
    "secret_key": os.getenv("AWS_SECRET_ACCESS_KEY"),
    "region": os.getenv("AWS_REGION"),
}

S3_BUCKET = os.getenv("S3_BUCKET_NAME")


# =====================================================
# Pipeline Configuration
# =====================================================

RAW_DATA_FOLDER = str(BASE_DIR / "Rawdata")

BATCH_SIZE = 5000

CHECKPOINT_TABLE = "etl_checkpoint"


# =====================================================
# Tables
# =====================================================

TABLES = [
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
    "supplies",
]


# =====================================================
# Test
# =====================================================

if __name__ == "__main__":

    print("========== DB CONFIG ==========")
    print(DB_CONFIG)

    print("\n========== AWS CONFIG ==========")
    print(AWS_CONFIG)

    print("\n========== S3 BUCKET ==========")
    print(S3_BUCKET)

    print("\n========== RAW DATA ==========")
    print(RAW_DATA_FOLDER)