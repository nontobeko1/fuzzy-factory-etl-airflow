from __future__ import annotations
from pathlib import Path
import duckdb
from .logging_utils import get_logger

log = get_logger("load")

def load_parquets_to_duckdb(warehouse_path: Path, parquet_paths: dict[str, Path], overwrite: bool = True) -> None:
    warehouse_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(warehouse_path))
    con.execute("CREATE SCHEMA IF NOT EXISTS raw;")
    for table, p in parquet_paths.items():
        if table == "data_dictionary":
            continue
        if overwrite:
            con.execute(f"DROP TABLE IF EXISTS raw.{table};")
        log.info("Loading %s into raw.%s", p.name, table)
        con.execute(f"CREATE TABLE raw.{table} AS SELECT * FROM read_parquet('{p.as_posix()}');")
    con.close()

def run_sql_folder(warehouse_path: Path, folder: Path) -> None:
    con = duckdb.connect(str(warehouse_path))
    sql_files = sorted(folder.glob("*.sql"))
    for f in sql_files:
        log.info("Running SQL: %s", f.name)
        con.execute(f.read_text())
    con.close()
