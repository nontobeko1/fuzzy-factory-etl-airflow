from pathlib import Path
import duckdb
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
WAREHOUSE = ROOT / "warehouse" / "warehouse.duckdb"

def _ensure_built():
    if not WAREHOUSE.exists():
        # build warehouse for local testing
        subprocess.check_call([sys.executable, str(ROOT/"run_pipeline.py")])

def test_warehouse_builds_and_has_marts():
    _ensure_built()
    con = duckdb.connect(str(WAREHOUSE))
    schemas = [r[0] for r in con.execute("SHOW SCHEMAS;").fetchall()]
    assert "mart" in schemas
    tables = [r[0] for r in con.execute("SHOW TABLES IN mart;").fetchall()]
    expected = {"fact_orders","fact_sessions","fact_pageviews","fact_order_items","fact_refunds","dim_products","dim_date"}
    assert expected.issubset(set(tables))
    con.close()

def test_fact_orders_grain_is_unique():
    _ensure_built()
    con = duckdb.connect(str(WAREHOUSE))
    dup = con.execute("""
        SELECT COUNT(*) FROM (
            SELECT order_id, COUNT(*) c
            FROM mart.fact_orders
            GROUP BY 1
            HAVING COUNT(*) > 1
        );
    """).fetchone()[0]
    assert dup == 0
    con.close()
