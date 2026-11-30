"""DAG diario: descarga los comentarios de primer nivel del video indicado en VIDEO_ID.

Copiar dag.py y yt_etl.py a la carpeta dags/ de Airflow y definir YOUTUBE_API_KEY y
VIDEO_ID en el entorno de los workers.
"""
from datetime import datetime, timedelta

from airflow import DAG

try:  # Airflow 3
    from airflow.providers.standard.operators.python import PythonOperator
except ImportError:  # Airflow 2
    from airflow.operators.python import PythonOperator

from yt_etl import ejecutar

default_args = {
    "owner": "didacus7771",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="youtube_comments_daily",
    default_args=default_args,
    description="Comentarios de primer nivel de un video de YouTube a un CSV",
    start_date=datetime(2024, 1, 1),
    schedule=timedelta(days=1),
    catchup=False,
) as dag:
    PythonOperator(
        task_id="descargar_comentarios",
        python_callable=ejecutar,
    )
