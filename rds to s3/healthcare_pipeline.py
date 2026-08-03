from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

from pipeline import run_pipeline


default_args = {
    "owner": "Sudarshan",
    "retries": 1,
    "retry_delay": timedelta(minutes=5)
}


dag = DAG(
    dag_id="healthcare_etl_pipeline",
    default_args=default_args,
    start_date=datetime(2026, 7, 31),
    schedule="*/30 * * * *",   # Every 30 Minutes
    catchup=False
)


patients_task = PythonOperator(
    task_id="patients_pipeline",
    python_callable=run_pipeline,
    op_args=["patients"],
    dag=dag
)