"""Fetch SCB data into DuckDB: python -m bostadspuls_ingest"""

from .config import DUCKDB_PATH
from .scb import fetch_all
from .warehouse import load_raw

if __name__ == "__main__":
    tables = fetch_all()
    load_raw(tables, DUCKDB_PATH)
    for name, df in tables.items():
        print(f"{name}: {len(df)} rows")
    print(f"Loaded into {DUCKDB_PATH}")
