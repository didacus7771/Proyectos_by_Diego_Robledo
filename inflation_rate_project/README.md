# Global inflation ETL: Python, PostgreSQL, Airbyte and Snowflake

A practice pipeline built to see how **PostgreSQL, Docker, Airbyte and Snowflake** work together. A notebook cleans and reshapes a CSV with the annual inflation of 196 countries and splits it by continent. The resulting CSV files were then loaded by hand into PostgreSQL running in Docker and synced to Snowflake with Airbyte.

```mermaid
flowchart LR
    A[CSV<br/>196 countries x 47 columns] --> B[pandas notebook<br/>melt + continent column]
    B --> C[CSV by continent<br/>+ inflation_data.csv]
    C -. manual steps .-> D[PostgreSQL<br/>on Docker]
    D -. manual steps .-> E[Airbyte]
    E -. manual steps .-> F[Snowflake]
```

## Pipeline

### 1. Extract and explore (notebook)
- `inflation_etl.ipynb` loads `global_inflation_data.csv`: 196 rows and 47 columns (country, indicator and one column per year from 1980 to 2024).
- It checks types, shape and nulls per column.
- **Cleaning decision:** most nulls are before the year 2000. Some reflect history (for example Ukraine, which became an independent state after the dissolution of the Soviet Union) and others missing reports. They are not imputed.

### 2. Transform (notebook)
- `pd.melt()` turns the year columns from **2000 to 2022** into rows: `Country`, `Indicator`, `Year`, `Inflation`. (The notebook text says "until 2023", but `range(2000, 2023)` stops at 2022.)
- Countries are assigned to continents with hand-written lists and `isin()`, and a `Continent` column is added.
- Five CSV files (one per continent) are saved in `csv/` and combined into `csv/inflation_data.csv` (4,255 rows).

### 3. Load to PostgreSQL and sync to Snowflake (manual)
These steps were done by hand in 2024, not by code in this folder. [WALKTHROUGH.md](WALKTHROUGH.md) lists them:
- `postgres_docker.yml` starts PostgreSQL 16 in Docker and mounts `csv/` in the container.
- In `psql`, two databases are created (`INFLATION_GLOBAL` with one table, `INFLATION_CONTINENT` with one table per continent) and loaded with `\COPY`.
- Snowflake is prepared with the setup script that Airbyte provides; Airbyte runs locally with PostgreSQL as source and Snowflake as destination.

## Files

| File | Purpose |
|---|---|
| `inflation_etl.ipynb` | Extraction, exploration and transformation notebook |
| `global_inflation_data.csv` | Source data |
| `csv/` | Output tables by continent and the combined file (`schema.ini` describes their columns) |
| `postgres_docker.yml` | Docker Compose file for PostgreSQL |
| `.env.example` | Environment variable for the PostgreSQL password |
| `WALKTHROUGH.md` | Step-by-step notes of the manual PostgreSQL, Airbyte and Snowflake steps |
| `requirements.txt` | Python dependencies (pinned) |

## Data source

Kaggle, ["Global Inflation Dataset"](https://www.kaggle.com/datasets/sazidthe1/global-inflation-data) by Sazidul Islam (file `global_inflation_data.csv`). The original source of the figures is not stated here because it was not verified where the dataset's author took them from.

## How to run

Tested on Windows with Python 3.12 (2026-11-29), from this folder:

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt nbconvert ipykernel
jupyter nbconvert --to notebook --execute --inplace inflation_etl.ipynb
```

The run regenerates the six CSV files in `csv/` with the same content (only the line endings can change with the operating system). To open the notebook interactively, also install `notebook` (not tested).

Not tested in the 2026 review (Docker, Airbyte and Snowflake):

```bash
copy .env.example .env               # macOS/Linux: cp .env.example .env; then set your own password
docker compose -f postgres_docker.yml up -d
```

Then follow [WALKTHROUGH.md](WALKTHROUGH.md) for the database, Airbyte and Snowflake steps.

## Known limitations

- Continents come from hand-written country lists. 16 of the 196 countries do not match any list because their names differ (for example "Korea, Republic of" or "Slovak Republic") and are left out.
- Armenia, Azerbaijan, Cyprus, Georgia and Kazakhstan are in both the Asia and Europe lists, so they appear twice in `inflation_data.csv`.
- The CSV files keep the pandas index as an unnamed first column.
- Loading into PostgreSQL and syncing to Snowflake were manual and are not reproducible from code.

## Tools

Python, pandas, Docker, PostgreSQL, Airbyte, Snowflake.

## License

MIT, see [LICENSE](LICENSE).
