"""Run once on a new installation. Trigger again in Airflow to rebuild reports."""

from datetime import datetime, timedelta, timezone

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

with DAG(
    dag_id="air_quality",
    description="EEA and NASA POWER → HDFS → Spark SQL → B01 and PM2.5 reference",
    schedule="@once",
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    is_paused_upon_creation=False,
    default_args={"retries": 1, "retry_delay": timedelta(seconds=30)},
) as dag:
    ingest = BashOperator(
        task_id="ingest_raw", bash_command="python3 /app/scripts/ingest.py"
    )
    build = BashOperator(
        task_id="build_reports",
        bash_command="/opt/spark/bin/spark-submit --master 'local[2]' /app/scripts/batch.py",
    )
    verify = BashOperator(
        task_id="verify_reports", bash_command="python3 /app/scripts/check.py --publish"
    )

    ingest >> build >> verify
