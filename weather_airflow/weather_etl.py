"""Pronóstico del clima de Buenos Aires (OpenWeatherMap) acumulado en un CSV.

Uso:
    export OPENWEATHER_API_KEY=tu_clave   (en PowerShell: $env:OPENWEATHER_API_KEY = "tu_clave")
    python weather_etl.py
"""
import os
import sys
from pathlib import Path

import pandas as pd
import requests

API_URL = "https://api.openweathermap.org/data/2.5/forecast"
CIUDAD = "Buenos Aires, AR"
ARCHIVO_CSV = Path(__file__).resolve().parent / "temperatura_Buenos_Aires.csv"


def leer_clave():
    clave = os.environ.get("OPENWEATHER_API_KEY")
    if not clave:
        sys.exit("Falta la variable de entorno OPENWEATHER_API_KEY con la clave de OpenWeatherMap.")
    return clave


def obtener_pronostico(api_key, ciudad=CIUDAD):
    """Pide el pronóstico vigente (5 días, cada 3 horas) y devuelve la respuesta JSON."""
    respuesta = requests.get(
        API_URL,
        params={"q": ciudad, "appid": api_key, "units": "metric"},
        timeout=30,
    )
    respuesta.raise_for_status()
    return respuesta.json()


def pronostico_a_tabla(data):
    """Convierte la respuesta de la API en una tabla con fecha y temperatura."""
    return pd.DataFrame({
        "Fecha": [registro["dt_txt"] for registro in data["list"]],
        "Temperatura (Celsius)": [registro["main"]["temp"] for registro in data["list"]],
    })


def acumular_en_csv(df_nuevo, archivo=ARCHIVO_CSV):
    """Agrega la descarga nueva al CSV: sin duplicar fecha y hora (gana la última) y ordenado."""
    archivo = Path(archivo)
    if archivo.exists():
        df_anterior = pd.read_csv(archivo)
        df = pd.concat([df_anterior, df_nuevo], ignore_index=True)
    else:
        df = df_nuevo
    df = (
        df.drop_duplicates(subset="Fecha", keep="last")
        .sort_values("Fecha")
        .reset_index(drop=True)
    )
    df.to_csv(archivo, index=False)
    return df


def ejecutar(archivo=ARCHIVO_CSV):
    clave = leer_clave()
    datos = obtener_pronostico(clave)
    return acumular_en_csv(pronostico_a_tabla(datos), archivo)


if __name__ == "__main__":
    tabla = ejecutar()
    print(f"{len(tabla)} filas en {ARCHIVO_CSV.name}")
