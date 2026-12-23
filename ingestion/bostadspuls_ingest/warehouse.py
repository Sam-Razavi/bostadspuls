"""Loads raw data into the local DuckDB file."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import duckdb
import polars as pl


def load_raw(tables: dict[str, pl.DataFrame], path: Path) -> None:
    """Replace the raw tables, all or nothing. SCB revises old figures, so reload everything."""
    for name, df in tables.items():
        if df.is_empty():
            raise ValueError(f"No rows for {name}; keeping the existing data")
    path.parent.mkdir(parents=True, exist_ok=True)
    loaded_at = pl.lit(datetime.now(UTC)).alias("ingested_at")
    with duckdb.connect(str(path)) as con:
        con.begin()
        con.execute("create schema if not exists raw")
        for name, df in tables.items():
            con.register("incoming", df.with_columns(loaded_at).to_arrow())
            con.execute(f"create or replace table raw.{name} as select * from incoming")
            con.unregister("incoming")
        con.commit()
