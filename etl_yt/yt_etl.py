"""Comentarios de primer nivel de un video de YouTube (YouTube Data API v3) a un CSV.

Uso:
    export YOUTUBE_API_KEY=tu_clave   (en PowerShell: $env:YOUTUBE_API_KEY = "tu_clave")
    python yt_etl.py ID_DEL_VIDEO     (o definir la variable VIDEO_ID)

La salida va a data/comentarios_<ID_DEL_VIDEO>.csv (data/ está ignorada por git).
"""
import os
import sys
from pathlib import Path

import pandas as pd
from googleapiclient.discovery import build

CARPETA_DATOS = Path(__file__).resolve().parent / "data"


def leer_variable(nombre, descripcion):
    valor = os.environ.get(nombre)
    if not valor:
        sys.exit(f"Falta la variable de entorno {nombre} ({descripcion}).")
    return valor


def get_video_comments(api_key, video_id):
    """Devuelve autores y textos de los comentarios de primer nivel (sin respuestas)."""
    youtube = build("youtube", "v3", developerKey=api_key)

    users = []
    comments = []
    next_page_token = None

    while True:
        comments_response = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            textFormat="plainText",
            maxResults=100,
            pageToken=next_page_token,
        ).execute()

        for item in comments_response["items"]:
            snippet = item["snippet"]["topLevelComment"]["snippet"]
            users.append(snippet["authorDisplayName"])
            comments.append(snippet["textDisplay"])

        next_page_token = comments_response.get("nextPageToken")
        if not next_page_token:
            break

    return users, comments


def ejecutar(video_id=None):
    api_key = leer_variable("YOUTUBE_API_KEY", "clave de la YouTube Data API v3")
    if video_id is None:
        video_id = leer_variable("VIDEO_ID", "ID del video, o pasarlo como argumento")
    users, comments = get_video_comments(api_key, video_id)
    df = pd.DataFrame({"Usuario": users, "Comentario": comments})
    CARPETA_DATOS.mkdir(exist_ok=True)
    salida = CARPETA_DATOS / f"comentarios_{video_id}.csv"
    df.to_csv(salida, index=False)
    return salida, len(df)


if __name__ == "__main__":
    salida, filas = ejecutar(sys.argv[1] if len(sys.argv) > 1 else None)
    print(f"{filas} comentarios en {salida.name}")
