# Custom Airflow image that includes project Python dependencies
FROM apache/airflow:2.9.3-python3.11

USER root

# Optional: useful CLI tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

USER airflow

# Install project requirements (duckdb/pandas/pyarrow/etc.)
COPY requirements-project.txt /requirements-project.txt
RUN pip install --no-cache-dir -r /requirements-project.txt
