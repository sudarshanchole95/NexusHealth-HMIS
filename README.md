# 🏥 NexusHealth-HMIS

**Nexus Healthcare** is an end-to-end healthcare data engineering and analytics pipeline designed to:

- **Extract** operational data from PostgreSQL
- **Stream** it through Apache Kafka
- **Process** it with PySpark and Parquet
- **Transform** it in Databricks using the **Medallion Architecture (Bronze, Silver, Gold)** with **SCD Type 2** history tracking
- **Serve** business-ready insights in **Tableau** (`Nexus Healthcare Insights`)

---

## 📑 Table of Contents

- [Problem Statement](#-problem-statement)
- [Architecture & Data Flow](#-architecture--data-flow)
- [Tech Stack](#-tech-stack)
- [Repository Structure](#-repository-structure)
- [Pipeline Breakdown](#-pipeline-breakdown)
- [Configuration & Getting Started](#-configuration--getting-started)
- [Author](#-author)

---

## 🎯 Problem Statement

| # | Challenge | Description |
| :-: | :--- | :--- |
| 1 | **Protecting Operational Workloads** | Raw healthcare data (patients, encounters, conditions, medications, allergies) lives in an operational PostgreSQL database. Running heavy analytical queries directly against it degrades application performance. |
| 2 | **Data Quality & Historical Tracking** | Raw operational records contain duplicates, nulls, inconsistent formatting, and changing patient attributes. Analytics requires clean, standardized datasets and historical tracking before reporting. |

**Solution:** This pipeline decouples analytics from the source system so hospital managers can track the following KPIs directly in Tableau:

- Total patients
- Active patients
- Top clinical conditions
- Encounter trends
- Patient distribution by state

---

## 🏗 Architecture & Data Flow

```mermaid
flowchart TD
    A["PostgreSQL (Amazon RDS) + Streamlit UI"] --> B["Python Kafka Producers<br/>(5 topics × 3 partitions)"]
    B --> C["Apache Kafka<br/>(patients, encounters, conditions, medications, allergies)"]
    C --> D["PySpark Batch Consumer"]
    D --> E["Parquet Files<br/>(Columnar Intermediate Storage)"]
    E --> F["Databricks Unity Catalog Volume"]
    F --> G

    subgraph DBX["Databricks Medallion Architecture"]
        direction TB
        G["Bronze Layer<br/>Raw ingestion, JSON parsing, audit metadata"]
        H["Silver Layer<br/>Cleaning, deduplication, standardization, type casting"]
        I["SCD Type 2<br/>Historical patient attribute tracking"]
        J["Gold Layer<br/>7 business-ready aggregated Delta tables"]
        G --> H --> I --> J
    end

    J --> K["Coalesced CSV Exports"]
    K --> L["Tableau<br/>Nexus Healthcare Insights Dashboard"]
```

---

## 🛠 Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Source & UI** | Amazon RDS PostgreSQL, Streamlit | Operational healthcare database and patient data-entry interface |
| **Ingestion & Messaging** | Python, Apache Kafka | Decoupled event publishing across 5 topics (`3` partitions each for parallel consumption) |
| **Stream-to-File Processing** | PySpark, Apache Parquet | Batch consumption from Kafka and efficient columnar storage |
| **Lakehouse Platform** | Databricks, Delta Lake, Unity Catalog | Medallion Architecture (Bronze → Silver → Gold) and SCD Type 2 history management |
| **BI & Visualization** | Tableau | Executive dashboarding (`Nexus Healthcare Insights`) |

---

## 📂 Repository Structure

```text
NexusHealth-HMIS/
├── Datainjetion/
│   └── check_rds.PY              # RDS PostgreSQL connectivity & table checks
├── Ui/
│   └── Person.py                 # Streamlit interface for inserting patient records
├── kafka/
│   ├── producers/
│   │   ├── patient_producer.py
│   │   ├── encounter_producer.py
│   │   ├── condition_producer.py
│   │   ├── medication_producer.py
│   │   └── allergy_producer.py
│   └── spark_consumer.py         # PySpark Kafka-to-Parquet batch consumer
├── Databricks/                   # Medallion Architecture notebooks/scripts
│   ├── pipeline_config.py        # Shared schemas & Unity Catalog widget config
│   ├── 01_bronze.py              # Raw Parquet + JSON parsing -> Bronze Delta
│   ├── 02_silver.py              # Cleaning, dedupe, quarantine, SCD2 -> Silver Delta
│   └── 03_gold_export.py         # 7 Gold analytics tables + Tableau CSV export
└── .gitignore                    # Excludes config*, credentials, and generated artifacts
```

---

## ⚙ Pipeline Breakdown

### 1. Source & Kafka Ingestion

| Component | Details |
| :--- | :--- |
| **Operational Database** | Healthcare entities are stored in Amazon RDS PostgreSQL, with a Streamlit app (`Ui/Person.py`) for inserting new patient-related records. |
| **Kafka Topics** | Five decoupled topics (`patients`, `encounters`, `conditions`, `medications`, and `allergies`), each configured with **3 partitions** to support parallel consumption. |
| **Producers** | Python producers read records from PostgreSQL and publish JSON payloads to Kafka. `patient_producer.py` tracks incremental updates via checkpoints; `medication_producer.py` streams batches of 5,000 rows. |

### 2. Kafka to Parquet (`kafka/spark_consumer.py`)

- Reads from `earliest` to `latest` offsets across all five Kafka topics in batch mode using PySpark.
- Casts Kafka binary `key` and `value` columns to strings while preserving `topic`, `partition`, `offset`, and `timestamp`.
- Writes columnar **Parquet** output per topic for upload into a Databricks Unity Catalog Volume.

### 3. Databricks Medallion Architecture

#### 🥉 Bronze Layer (`01_bronze.py`): *"What came in"*

- Reads Parquet files from the Databricks Volume with minimal transformation.
- Parses embedded JSON payloads using explicit schemas and adds audit columns (`_ingested_at`, `_source_file`).
- Persists Bronze Delta tables for replayability and debugging.

#### 🥈 Silver Layer (`02_silver.py`): *"Cleaned data"*

- Casts data types, standardizes strings/timestamps, handles nulls, and quarantines malformed UUIDs.
- Deduplicates records using deterministic keys and `ROW_NUMBER()` windows.
- Applies `MERGE` upserts and **SCD Type 2** tracking to preserve patient attribute history.

#### 🥇 Gold Layer (`03_gold_export.py`): *"What the business wants to see"*

Produces **7 aggregated Delta tables** for reporting:

| # | Gold Table / Metric Set |
| :-: | :--- |
| 1 | KPI Summary |
| 2 | Patient Status |
| 3 | Top 10 Conditions |
| 4 | Encounters Over Time |
| 5 | Patients by State |
| 6 | Encounter-class spend metrics |
| 7 | Length-of-stay / 30-day readmission metrics |

Each Gold table is exported as a coalesced CSV with headers to a target Volume path for Tableau.

---

## 🚀 Configuration & Getting Started

### Step 1: Clone the repository

```bash
git clone https://github.com/sudarshanchole95/NexusHealth-HMIS.git
cd NexusHealth-HMIS
```

### Step 2: Configure local Kafka & PostgreSQL credentials

Create your local `kafka/config.py` (ignored by Git) with your Kafka broker and topic settings:

```python
KAFKA_CONFIG = {"bootstrap_servers": "localhost:9092"}
TOPICS = {
    "patients": "patients",
    "encounters": "encounters",
    "conditions": "conditions",
    "medications": "medications",
    "allergies": "allergies",
}
PRODUCER_CONFIG = {"acks": "all", "retries": 3}
```

### Step 3: Run Kafka Producers & PySpark Consumer

```bash
python kafka/producers/patient_producer.py
python kafka/producers/medication_producer.py
# Run remaining entity producers as needed
python kafka/spark_consumer.py
```

### Step 4: Upload Parquet files & run the Databricks pipeline

1. Upload generated Parquet folders to your Unity Catalog Volume (e.g., `/Volumes/<catalog>/<schema>/<volume>/`).
2. Run the notebooks in Databricks, configured via widgets for catalog, schemas, and Volume paths:

   `01_bronze.py` → `02_silver.py` → `03_gold_export.py`

### Step 5: Refresh Tableau

Connect **Tableau** to the 7 exported CSVs from the Gold export Volume to load the **Nexus Healthcare Insights** dashboard.

---

## 👤 Author

**Sudarshan Dilip Chole**
GitHub: [@sudarshanchole95](https://github.com/sudarshanchole95)
