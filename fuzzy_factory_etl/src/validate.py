from __future__ import annotations
from pathlib import Path
import duckdb
from .logging_utils import get_logger

log = get_logger("validate")

def assert_non_null_pk(con: duckdb.DuckDBPyConnection, table: str, pk: str) -> None:
    n = con.execute(f"SELECT COUNT(*) FROM {table} WHERE {pk} IS NULL;").fetchone()[0]
    if n != 0:
        raise AssertionError(f"{table}: {pk} has {n} NULLs")

def assert_unique_pk(con: duckdb.DuckDBPyConnection, table: str, pk: str) -> None:
    n = con.execute(f"""SELECT COUNT(*) FROM (
        SELECT {pk}, COUNT(*) c FROM {table} GROUP BY 1 HAVING COUNT(*)>1
    );""").fetchone()[0]
    if n != 0:
        raise AssertionError(f"{table}: {pk} has {n} duplicate keys")

def run_validations(warehouse_path: Path) -> None:
    con = duckdb.connect(str(warehouse_path))
    checks = [
        ("raw.website_sessions","website_session_id"),
        ("raw.website_pageviews","website_pageview_id"),
        ("raw.orders","order_id"),
        ("raw.order_items","order_item_id"),
        ("raw.order_item_refunds","order_item_refund_id"),
        ("raw.products","product_id"),
        ("mart.fact_orders","order_id"),
        ("mart.fact_sessions","website_session_id"),
    ]
    for t, pk in checks:
        log.info("Validating %s", t)
        assert_non_null_pk(con, t, pk)
        assert_unique_pk(con, t, pk)
    con.close()
