# Global forest area ETL: Python, PostgreSQL, Airbyte and Snowflake

The same practice pipeline as the inflation project, applied to forest-area data. A notebook explores a CSV with pandas, keeps the years from 2000 and splits it by continent. The resulting CSV files were then loaded by hand into PostgreSQL running in Docker and synced to Snowflake with Airbyte.

```mermaid
flowchart LR
    A[CSV<br/>7,846 rows x 4 columns] --> B[pandas notebook<br/>from 2000 + continent tables]
    B --> C[CSV by continent<br/>+ forest_area_world.csv]
    C -. manual steps .-> D[PostgreSQL<br/>on Docker]
    D -. manual steps .-> E[Airbyte]
    E -. manual steps .-> F[Snowflake]
```

## Pipeline

### 1. Extract and explore (notebook)
- `fore_etl.ipynb` loads `forest-area-km.csv`: 7,846 rows and 4 columns (`Entity`, `Code`, `Year`, `Forest area` in km², 1990 to 2020).
- It checks data types and nulls per column.
- **Cleaning decision:** the nulls are in `Code`, for continents and regions that have no country code. They are left untouched, because splitting by country drops those rows.

### 2. Transform (notebook)
- Keeps the records from 2000 onward (2000 to 2020).
- Assigns countries to continents with hand-written lists and `isin()`, and adds a `Continent` column.
- Saves one CSV per continent in `csv/` and combines them into `csv/forest_area_world.csv` (4,269 rows).

### 3. Load to PostgreSQL and sync to Snowflake (manual)
These steps were done by hand in 2024, not by code in this folder, following the same process as the inflation project ([WALKTHROUGH.md](../inflation_rate_project/WALKTHROUGH.md)). `postgres_docker.yml` starts PostgreSQL 16 in Docker and mounts this folder in the container.

## Files

| File | Purpose |
|---|---|
| `fore_etl.ipynb` | Exploration and transformation notebook |
| `forest-area-km.csv` | Source data |
| `csv/` | Output tables by continent, the combined file and `schema.ini` (column description) |
| `postgres_docker.yml` | Docker Compose file for PostgreSQL |
| `.env.example` | Environment variable for the PostgreSQL password |
| `requirements.txt` | Python dependencies (pinned) |

## Data source

Our World in Data, ["Forest area"](https://ourworldindata.org/grapher/forest-area-km), based on data from the FAO Global Forest Resources Assessment. The CSV has the columns `Entity`, `Code`, `Year` and `Forest area`.

## How to run

Tested on Windows with Python 3.12 (2026-11-29), from this folder:

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt nbconvert ipykernel
jupyter nbconvert --to notebook --execute --inplace fore_etl.ipynb
```

The run writes the six CSV files in `csv/` with the same rows and columns as the published ones. Up to 121 area values differ in the last decimal digit (relative difference below 3e-16): the source has values such as `4135149.9999999995`, and the files published in 2024 have them rounded (`4135150.0`). The published files were kept. To open the notebook interactively, also install `notebook` (not tested).

Not tested in the 2026 review (Docker, Airbyte and Snowflake):

```bash
copy .env.example .env               # macOS/Linux: cp .env.example .env; then set your own password
docker compose -f postgres_docker.yml up -d
```

## Known limitations

- Continents come from hand-written country lists. 25 countries and territories with a country code are left out because their names do not match the lists (for example Czechia, Cape Verde or the Central African Republic).
- Armenia, Azerbaijan, Cyprus, Georgia and Kazakhstan are in both the Asia and Europe lists, so they appear twice in `forest_area_world.csv`.
- The CSV files keep the pandas index as the first column. In the published `csv/forest_area_oc.csv` that column is named `Id` (edited by hand in 2024); the notebook writes it without a name.
- Loading into PostgreSQL and syncing to Snowflake were manual and are not reproducible from code.

## Tools

Python, pandas, Docker, PostgreSQL, Airbyte, Snowflake.

## License

MIT, see [LICENSE](LICENSE).
