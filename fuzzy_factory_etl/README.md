## Why this project?
This project was built to demonstrate production-style data engineering skills:
- reproducible ETL pipelines
- analytical data modeling (facts & dimensions)
- automated data quality testing
- orchestration with Apache Airflow and Docker

It mirrors how modern analytics pipelines are built in real-world teams.

# Fuzzy Factory ETL + Data Model (DuckDB)

This project cleans the Maven Fuzzy Factory CSV dataset, builds a reproducible ETL pipeline, loads the cleaned data into a local **DuckDB** warehouse, and creates a simple **star-schema** style analytics model (staging + marts).

## Architecture
Raw CSVs
→ Python ETL (Pandas)
→ Parquet (clean layer)
→ DuckDB warehouse
→ Staging + Mart schemas
→ Pytest data quality checks
→ Orchestrated with Airflow

## Dataset files (already included)
- `website_sessions.csv`
- `website_pageviews.csv`
- `orders.csv`
- `order_items.csv`
- `order_item_refunds.csv`
- `products.csv`
- `maven_fuzzy_factory_data_dictionary.csv`

## Skills demonstrated
- ETL pipeline design
- Data cleaning & normalization
- Star-schema analytics modeling
- DuckDB analytics warehouse
- Data quality testing with pytest
- Workflow orchestration with Apache Airflow
- Docker & Docker Compose

## Quickstart (Windows / macOS / Linux)
```bash
cd fuzzy_factory_etl
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python run_pipeline.py
```

After running, open DuckDB and query:
```sql
SELECT * FROM mart.fact_orders LIMIT 5;
SELECT * FROM mart.fact_sessions LIMIT 5;
```

## What the pipeline does
1. **Extract**: reads raw CSVs from `data/raw/`
2. **Transform**: type casting, null normalization, de-duplication, basic sanity checks
3. **Load**: writes cleaned Parquet to `data/clean/` and loads tables into DuckDB
4. **Model**: builds:
   - staging tables: `stg.*`
   - marts: `mart.fact_orders`, `mart.fact_order_items`, `mart.fact_refunds`, `mart.fact_pageviews`, `mart.fact_sessions`, `mart.dim_products`, `mart.dim_date`

## Folder structure
```
fuzzy_factory_etl/
  data/
    raw/
    clean/
  sql/
    staging/
    marts/
  src/
  tests/
  run_pipeline.py
  config.yaml
```

## Notes / assumptions
- Time columns are parsed as timestamps (UTC).
- Primary key duplicates (if any) are removed by keeping the earliest `created_at` row.
- Monetary fields are kept as `DOUBLE` (USD).
- This is a local analytics warehouse; swap DuckDB for Postgres easily by changing the loader.

## Run tests
```bash
pytest -q
```


## Run with Airflow (Docker)

This project includes an **Airflow** setup to orchestrate the pipeline.

### Prereqs
- Docker Desktop (Windows/macOS) or Docker Engine + Compose (Linux)

### Start Airflow
From the project root:

```bash
cd airflow
cp .env.example .env
docker compose up airflow-init
docker compose up --build
```

Open Airflow UI:
- http://localhost:8080
- Username: `admin`
- Password: `admin`

### Run the DAG
1. In Airflow UI, find **`fuzzy_factory_etl`**
2. Toggle it **ON**
3. Click **Trigger DAG**

The DAG runs:
- `run_pipeline.py` (builds `warehouse/warehouse.duckdb`)
- `pytest -q` (validates marts + grain)

### Notes
- The project folder is mounted into the container at `/opt/airflow/project`
- Logs are stored in `airflow/logs/`
