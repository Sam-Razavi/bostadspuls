"""Fetch SCB data into DuckDB: python -m bostadspuls_ingest"""

from .config import DUCKDB_PATH
from .scb import fetch_sales
from .warehouse import load_sales

if __name__ == "__main__":
    sales = fetch_sales()
    load_sales(sales, DUCKDB_PATH)
    print(f"Loaded {len(sales)} rows into {DUCKDB_PATH}")
