"""Example DAG generated from a pipeline specification."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator

import sys

sys.path.insert(0, "/opt/airflow/src")

from data_fabric_patterns.generators.ddl import DDLGenerator
from data_fabric_patterns.ingestion.spec import build_airflow_dag_id, load_pipeline_spec

SPEC_PATH = Path("/opt/airflow/examples/insurance-finance/pipeline.yaml")
SPEC = load_pipeline_spec(SPEC_PATH)
DAG_ID = build_airflow_dag_id(SPEC)


def render_ddl() -> None:
    ddl = DDLGenerator().render_create_table(SPEC)
    print(ddl)


with DAG(
    dag_id=DAG_ID,
    description=SPEC.description,
    schedule=SPEC.schedule,
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=SPEC.tags + ["data-fabric-patterns"],
) as dag:
    start = EmptyOperator(task_id="start")
    generate_ddl = PythonOperator(task_id="generate_ddl", python_callable=render_ddl)
    complete = EmptyOperator(task_id="complete")

    start >> generate_ddl >> complete
