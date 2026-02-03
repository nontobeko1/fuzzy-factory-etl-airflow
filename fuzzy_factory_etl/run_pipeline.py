from __future__ import annotations
from pathlib import Path
from src.config import load_config
from src.transform import clean_all
from src.load_duckdb import load_parquets_to_duckdb, run_sql_folder
from src.validate import run_validations
from src.logging_utils import get_logger

log = get_logger("run")

def main() -> None:
    cfg = load_config(Path(__file__).parent / 'config.yaml')
    root = Path(__file__).parent
    raw_dir = root / cfg.paths.raw_dir
    clean_dir = root / cfg.paths.clean_dir
    warehouse_path = root / cfg.paths.warehouse_path

    log.info("Cleaning raw files -> Parquet")
    parquet_paths = clean_all(raw_dir=raw_dir, clean_dir=clean_dir, compression=cfg.load.parquet_compression)

    log.info("Loading Parquet -> DuckDB (%s)", warehouse_path.as_posix())
    load_parquets_to_duckdb(warehouse_path=warehouse_path, parquet_paths=parquet_paths, overwrite=cfg.load.overwrite)

    log.info("Building staging + marts")
    run_sql_folder(warehouse_path, root/"sql"/"staging")
    run_sql_folder(warehouse_path, root/"sql"/"marts")

    log.info("Running validations")
    run_validations(warehouse_path)

    log.info("Done ✅ Warehouse at %s", warehouse_path.as_posix())

if __name__ == "__main__":
    main()
