from __future__ import annotations
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Tuple
from .logging_utils import get_logger

log = get_logger("transform")

def _parse_ts(s: pd.Series) -> pd.Series:
    # robust parse: allow mixed formats; coerce errors to NaT
    return pd.to_datetime(s, errors="coerce", utc=True)

def _dedupe_by_pk(df: pd.DataFrame, pk: str, created_at: str | None = None) -> pd.DataFrame:
    if pk not in df.columns:
        return df
    if df[pk].duplicated().any():
        log.warning("Found duplicate PKs in %s; de-duplicating.", pk)
        if created_at and created_at in df.columns:
            df = df.sort_values(created_at, ascending=True)
        df = df.drop_duplicates(subset=[pk], keep="first")
    return df

def clean_website_sessions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["created_at"] = _parse_ts(df["created_at"])
    # normalize text fields (empty -> NA)
    for c in ["utm_source","utm_campaign","utm_content","device_type","http_referer"]:
        df[c] = df[c].astype("string").str.strip()
        df.loc[df[c].isin(["", "None", "nan", "NaN"]), c] = pd.NA
    df["website_session_id"] = pd.to_numeric(df["website_session_id"], errors="coerce").astype("Int64")
    df["user_id"] = pd.to_numeric(df["user_id"], errors="coerce").astype("Int64")
    df["is_repeat_session"] = pd.to_numeric(df["is_repeat_session"], errors="coerce").astype("Int64")
    df = _dedupe_by_pk(df, "website_session_id", "created_at")
    return df

def clean_website_pageviews(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["created_at"] = _parse_ts(df["created_at"])
    df["website_pageview_id"] = pd.to_numeric(df["website_pageview_id"], errors="coerce").astype("Int64")
    df["website_session_id"] = pd.to_numeric(df["website_session_id"], errors="coerce").astype("Int64")
    df["pageview_url"] = df["pageview_url"].astype("string").str.strip()
    df.loc[df["pageview_url"].isin(["", "None", "nan", "NaN"]), "pageview_url"] = pd.NA
    df = _dedupe_by_pk(df, "website_pageview_id", "created_at")
    return df

def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["created_at"] = _parse_ts(df["created_at"])
    int_cols = ["order_id","website_session_id","user_id","primary_product_id","items_purchased"]
    for c in int_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")
    for c in ["price_usd","cogs_usd"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = _dedupe_by_pk(df, "order_id", "created_at")
    return df

def clean_order_items(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["created_at"] = _parse_ts(df["created_at"])
    int_cols = ["order_item_id","order_id","product_id","is_primary_item"]
    for c in int_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")
    for c in ["price_usd","cogs_usd"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = _dedupe_by_pk(df, "order_item_id", "created_at")
    return df

def clean_order_item_refunds(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["created_at"] = _parse_ts(df["created_at"])
    int_cols = ["order_item_refund_id","order_item_id","order_id"]
    for c in int_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")
    df["refund_amount_usd"] = pd.to_numeric(df["refund_amount_usd"], errors="coerce")
    df = _dedupe_by_pk(df, "order_item_refund_id", "created_at")
    return df

def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["created_at"] = _parse_ts(df["created_at"])
    df["product_id"] = pd.to_numeric(df["product_id"], errors="coerce").astype("Int64")
    df["product_name"] = df["product_name"].astype("string").str.strip()
    df = _dedupe_by_pk(df, "product_id", "created_at")
    return df

CLEANERS = {
    "website_sessions": clean_website_sessions,
    "website_pageviews": clean_website_pageviews,
    "orders": clean_orders,
    "order_items": clean_order_items,
    "order_item_refunds": clean_order_item_refunds,
    "products": clean_products,
}

def clean_all(raw_dir: Path, clean_dir: Path, compression: str = "zstd") -> Dict[str, Path]:
    clean_dir.mkdir(parents=True, exist_ok=True)
    outputs: Dict[str, Path] = {}
    for name, fn in CLEANERS.items():
        path = raw_dir / f"{name}.csv"
        df = pd.read_csv(path)
        log.info("Loaded %s: %s rows", name, len(df))
        df = fn(df)
        # basic sanity: drop rows with null PK
        pk = [c for c in df.columns if c.endswith("_id")][0]
        df = df[df[pk].notna()].copy()
        out = clean_dir / f"{name}.parquet"
        df.to_parquet(out, index=False, compression=compression)
        outputs[name] = out
        log.info("Wrote %s", out.as_posix())
    # data dictionary kept as csv (reference)
    outputs["data_dictionary"] = raw_dir / "data_dictionary.csv"
    return outputs
