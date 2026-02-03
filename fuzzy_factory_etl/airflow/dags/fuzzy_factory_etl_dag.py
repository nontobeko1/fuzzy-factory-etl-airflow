from __future__ import annotations

from datetime import datetime
from airflow import DAG
from airflow.operators.bash import BashOperator

# This DAG runs the project ETL pipeline (clean -> warehouse -> marts) and then runs tests.
# The project is mounted into the Airflow container at /opt/airflow/project

PROJECT_DIR = "/opt/airflow/project"
VENV_PY = "/usr/local/bin/python"  # inside the Airflow image

with DAG(
    dag_id="fuzzy_factory_etl",
    description="Build DuckDB warehouse + marts for Maven Fuzzy Factory dataset",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["portfolio", "etl", "duckdb"],
) as dag:

    build_warehouse = BashOperator(
        task_id="run_pipeline",
        bash_command=f"cd {PROJECT_DIR} && {VENV_PY} run_pipeline.py",
    )

    run_tests = BashOperator(
    task_id="run_tests",
    bash_command="""
    cd /opt/airflow/project/fuzzy_factory_etl &&
    pytest -q
    """,
)


    build_warehouse >> run_tests
