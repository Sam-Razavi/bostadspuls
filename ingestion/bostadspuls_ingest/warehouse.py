"""Loads raw data into the local DuckDB file."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import duckdb
import polars as pl


def load_sales(df: pl.DataFrame, path: Path) -> None:
    """Replace raw.scb_property_sales. SCB revises old figures, so always reload it all."""
    if df.is_empty():
        raise ValueError("SCB returned no rows; keeping the existing data")
    path.parent.mkdir(parents=True, exist_ok=True)
    sales = df.with_columns(pl.lit(datetime.now(UTC)).alias("ingested_at")).to_arrow()
    with duckdb.connect(str(path)) as con:
        con.register("sales", sales)
        con.execute("create schema if not exists raw")
        con.execute("create or replace table raw.scb_property_sales as select * from sales")
