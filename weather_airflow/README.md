# Weather ETL: Buenos Aires forecast with Airflow

A small pipeline: it pulls the current weather forecast for Buenos Aires from the OpenWeatherMap API, turns it into a table of date and temperature, and appends it to a CSV that grows with every run. An Apache Airflow DAG runs it once a day.

```mermaid
flowchart LR
    A[OpenWeatherMap API<br/>5-day forecast, 3-hour steps] --> B[pandas<br/>date + temperature in C]
    B --> C[CSV<br/>appended, one row per date and hour]
    D[Airflow DAG<br/>daily, 1 retry] -.schedules.-> A
```

## What it does

1. **Extract:** `weather_etl.py` requests the current forecast for `Buenos Aires, AR` in metric units over HTTPS. The API key comes from the `OPENWEATHER_API_KEY` environment variable; if it is missing, the script stops with a clear message. HTTP errors raise an exception.
2. **Transform:** builds a table with two columns, `Fecha` (date and hour) and `Temperatura (Celsius)`. One response has 40 rows: 5 days in 3-hour steps.
3. **Load:** appends the new rows to `temperatura_Buenos_Aires.csv`. If a date and hour already exist, the latest download wins, so consecutive runs do not duplicate rows. The file is kept sorted by date.
4. **Orchestrate:** `weather_dag.py` imports the function from `weather_etl.py` and defines the DAG `weather_buenos_aires_daily` (daily schedule, one retry after 5 minutes, no catch-up).

## Files

| File | Purpose |
|---|---|
| `weather_etl.py` | API call, table, append to CSV |
| `weather_dag.py` | Airflow DAG that calls `weather_etl.ejecutar()` |
| `temperatura_Buenos_Aires.csv` | Sample output: one download from February 2024 (40 rows) |
| `requirements.txt` | Python dependencies (pinned) |
| `.env.example` | Name of the environment variable for the API key |

## Data source

[OpenWeatherMap](https://openweathermap.org/forecast5), 5 day / 3 hour forecast API (`/data/2.5/forecast`). It requires a free API key. The data belongs to OpenWeatherMap and is subject to its terms of use.

## How to run

Tested on Windows with Python 3.12 (2026-11-29):

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

- Without `OPENWEATHER_API_KEY`, `python weather_etl.py` stops with the message about the missing variable (tested).
- The append logic was tested with two simulated API responses that overlap in 38 of their 40 time steps: the CSV ends with 42 rows, without duplicates and with the values from the latest download (tested).
- With Airflow 3.4.0 installed in a separate environment, `weather_dag.py` imports and defines the DAG `weather_buenos_aires_daily` with one task (tested). Airflow warns that it does not officially support Windows; run it on Linux, macOS, WSL2 or Docker.

Not tested (they need a real API key or an Airflow deployment):

```bash
set OPENWEATHER_API_KEY=your_key      # PowerShell: $env:OPENWEATHER_API_KEY = "your_key"
python weather_etl.py
```

To schedule it, copy `weather_dag.py` and `weather_etl.py` to the Airflow `dags/` folder and set `OPENWEATHER_API_KEY` in the environment of the workers.

## Known limitations

- It stores forecasts, not observed temperatures. Each date and hour keeps only the latest forecast, so the history of how the forecast changed is lost.
- The CSV lives in the same folder as the script: on Airflow with several workers, each worker would write its own file. A database or object storage would be the next step (for example, uploading to S3; this project does not do that).
- Only the temperature is kept; humidity, wind and the rest of the response are discarded.
- The real API call and the DAG run inside Airflow were not executed in the 2026 review.

## Tools

Python, pandas, requests, Apache Airflow, OpenWeatherMap API.

## License

MIT, see [LICENSE](LICENSE).
