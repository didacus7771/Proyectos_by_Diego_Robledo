"""DAG diario: descarga el pronóstico de Buenos Aires y lo acumula en el CSV.

Copiar weather_dag.py y weather_etl.py a la carpeta dags/ de Airflow y definir
OPENWEATHER_API_KEY en el entorno de los workers.
"""
from datetime import datetime, timedelta

from airflow import DAG

try:  # Airflow 3
    from airflow.providers.standard.operators.python import PythonOperator
except ImportError:  # Airflow 2
    from airflow.operators.python import PythonOperator

from weather_etl import ejecutar

default_args = {
    "owner": "didacus7771",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="weather_buenos_aires_daily",
    default_args=default_args,
    description="Pronóstico de Buenos Aires (OpenWeatherMap) acumulado en un CSV",
    start_date=datetime(2024, 2, 27),
    schedule=timedelta(days=1),
    catchup=False,
) as dag:
    PythonOperator(
        task_id="descargar_y_acumular",
        python_callable=ejecutar,
    )
