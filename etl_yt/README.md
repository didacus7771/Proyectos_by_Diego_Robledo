# YouTube comments ETL

Downloads the top-level comments of a YouTube video with the YouTube Data API v3, puts them in a table of author and comment, and saves it as a CSV. An Apache Airflow DAG can run it once a day.

```mermaid
flowchart LR
    A[YouTube Data API v3<br/>100 comment threads per page] --> B[pandas<br/>Usuario + Comentario]
    B --> C[CSV in data/]
    D[Airflow DAG<br/>daily, 1 retry] -.schedules.-> A
```

## What it does

1. **Extract:** `get_video_comments()` calls `commentThreads().list()` and follows `nextPageToken` until there are no more pages. It keeps the author and the text of each **top-level comment only**: replies to comments are not downloaded.
2. **Transform:** builds a table with the columns `Usuario` and `Comentario`.
3. **Load:** saves it to `data/comentarios_<VIDEO_ID>.csv`, without the index column. The `data/` folder is ignored by git, so downloaded comments (which include user names) are not published.
4. **Orchestrate:** `dag.py` imports the function from `yt_etl.py` and defines the DAG `youtube_comments_daily` (daily schedule, one retry after 5 minutes, no catch-up).

The API key comes from the `YOUTUBE_API_KEY` environment variable, and the video from `VIDEO_ID` or from the first command-line argument. If either is missing, the script stops with a clear message.

## Files

| File | Purpose |
|---|---|
| `yt_etl.py` | API client, pagination loop, table, CSV |
| `dag.py` | Airflow DAG that calls `yt_etl.ejecutar()` |
| `sample/comentarios_muestra.csv` | Sample of 200 comments, without user names |
| `requirements.txt` | Python dependencies (pinned) |
| `.env.example` | Names of the environment variables |

## Data source

[YouTube Data API v3](https://developers.google.com/youtube/v3/docs/commentThreads/list), `commentThreads.list`. It requires an API key from Google Cloud Console. The published sample has the first 200 comments of a 2024 download, with only the `Comentario` column: user names were removed. The comments belong to their authors and are subject to YouTube's terms of service.

## How to run

Tested on Windows with Python 3.12 (2026-11-29):

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

- Without `YOUTUBE_API_KEY`, or without a video ID, `python yt_etl.py` stops with the message about the missing variable (tested).
- With the API call replaced by a fake response, `ejecutar()` writes `data/comentarios_<VIDEO_ID>.csv` with the columns `Usuario` and `Comentario` and no index column (tested).
- With Airflow 3.4.0 installed in a separate environment, `dag.py` imports and defines the DAG `youtube_comments_daily` with one task (tested). Airflow warns that it does not officially support Windows; run it on Linux, macOS, WSL2 or Docker.

Not tested (they need a real API key or an Airflow deployment):

```bash
set YOUTUBE_API_KEY=your_key          # PowerShell: $env:YOUTUBE_API_KEY = "your_key"
python yt_etl.py VIDEO_ID
```

To schedule it, copy `dag.py` and `yt_etl.py` to the Airflow `dags/` folder and set `YOUTUBE_API_KEY` and `VIDEO_ID` in the environment of the workers.

## Known limitations

- Replies to comments are not downloaded, only top-level comments.
- Each run downloads every comment again and overwrites the file for that video; there is no incremental load.
- The text is requested as plain text (`textFormat=plainText`); emojis and line breaks are kept as they come.
- API quota: each page costs quota units, so videos with many comments can use up the daily quota.
- The real API call and the DAG run inside Airflow were not executed in the 2026 review.

## Tools

Python, pandas, google-api-python-client, Apache Airflow.

## License

MIT, see [LICENSE](LICENSE).
