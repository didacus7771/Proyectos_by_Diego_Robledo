# Diego Robledo · Data analysis portfolio

End-to-end data analysis projects built on public Argentine data: ingestion and cleaning, SQL modelling, analysis, a Power BI dashboard and a recommendation written in plain language. Each project starts from a business question and the decision it supports, and ends in a reproducible repository with its limits stated.

**Portfolio site:** [didacus7771.github.io](https://didacus7771.github.io), with the story of each project in English and Spanish.

*Versión en español más abajo.*

## Featured projects

| Project | Question | Result | Stack |
|---|---|---|---|
| [Volume or price? Natural resources in Argentina's economy, 2010-2025](argentina_resources_volume_price) | How did the share of livestock, hydrocarbons and metal mining in Argentina's value added change, and how much of that change was real output and how much was relative price? | The shares barely moved, but livestock and hydrocarbons gained from volume (+0.47 and +0.50 percentage points) and lost from price (−0.60 and −0.59). Metal mining was the reverse. | Python, PostgreSQL (Docker), Power BI, LMDI decomposition |
| [Forecasting monthly inflation in Argentina](argentina_inflation_forecast) | How far ahead and with what error can monthly CPI inflation be forecast better than a naive method, and in which regimes does the forecast fail? | Using only the history of the series, no model (ETS, ARIMA, gradient boosting) beat the naive forecast with an interval that supports it. The high-inflation regime accounts for about 60 % of the naive forecast's error. | Python, statsmodels, scikit-learn, MLflow, PostgreSQL (Docker), Power BI |

Both projects use data from INDEC, Argentina's national statistics institute. The first README is in Spanish with an English summary; the second is in English with a Spanish summary.

## How I work

- **Question first.** Each project defines the business question, the decision it supports and the metric before touching the data.
- **Definitions fixed in advance.** Periods, regimes and model configurations are set before looking at the results, so they cannot be tuned to fit a story.
- **Every number has a source.** Figures in the README and the dashboard are checked against the data files, and the pipeline reproduces the same files in a clean environment.
- **Limits stated.** Each README says what the analysis does not show. No causal claims without data that supports them.

## Earlier ETL projects (2024)

Practice pipelines focused on tooling (APIs, Airflow, Docker, Airbyte, Snowflake). They do not include a business question or a dashboard.

| Folder | What it does |
|---|---|
| [weather_airflow](weather_airflow) | Pulls the 5-day forecast for Buenos Aires from the OpenWeatherMap API once a day with Airflow and appends it to a CSV without duplicates. |
| [etl_yt](etl_yt) | Extracts the comments of a YouTube video with the YouTube Data API v3, with an Airflow DAG. |
| [inflation_rate_project](inflation_rate_project) | Cleans a global inflation CSV (196 countries) with pandas, loads it into PostgreSQL on Docker and syncs it to Snowflake with Airbyte. |
| [forest_area_etl](forest_area_etl) | The same pipeline applied to forest-area data by continent. |

## Contact

[LinkedIn](https://www.linkedin.com/in/diego-robledo-00829026b) · [Portfolio site](https://didacus7771.github.io) · Licenses: see each project folder.

---

## En español

**Sitio del portafolio:** [didacus7771.github.io](https://didacus7771.github.io), con el relato de cada proyecto en español e inglés.

Proyectos de análisis de datos de punta a punta con datos públicos de Argentina: ingesta y limpieza, modelo en SQL, análisis, tablero de Power BI y una recomendación en lenguaje simple. Cada proyecto parte de una pregunta de negocio y de la decisión que habilita, y termina en un repositorio reproducible con sus límites declarados.

**Proyectos principales**
- [¿Volumen o precio? El peso de los recursos naturales en la economía argentina, 2010-2025](argentina_resources_volume_price): el peso de ganadería, hidrocarburos y minería metalífera casi no cambió, pero ganadería e hidrocarburos ganaron por volumen (+0,47 y +0,50 puntos porcentuales) y perdieron por precio (−0,60 y −0,59). README en español.
- [Pronóstico de inflación mensual en Argentina](argentina_inflation_forecast): con solo la historia de la serie, ningún modelo le ganó al pronóstico ingenuo con un intervalo que lo respalde; el régimen de inflación alta concentra cerca del 60 % de su error. README en inglés con resumen en español.

**Proyectos anteriores (2024):** pipelines de práctica con APIs, Airflow, Docker, Airbyte y Snowflake, sin pregunta de negocio ni tablero.

Contacto: [LinkedIn](https://www.linkedin.com/in/diego-robledo-00829026b) · [Sitio del portafolio](https://didacus7771.github.io).
