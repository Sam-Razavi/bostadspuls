"""Software-defined asset for SCB ingestion."""

from bostadspuls_ingest.config import DUCKDB_PATH
from bostadspuls_ingest.scb import fetch_all
from bostadspuls_ingest.warehouse import load_raw
from dagster import AssetExecutionContext, AssetSpec, multi_asset

# The keys match the dbt sources, so the dbt models run after ingestion
RAW_TABLES = ["scb_regions", "scb_property_sales", "scb_incomes", "scb_mortgage_rates"]


@multi_asset(specs=[AssetSpec(["raw_scb", t], group_name="ingestion") for t in RAW_TABLES])
def scb_raw(context: AssetExecutionContext):
    """Fetch all SCB data and replace the raw tables in DuckDB."""
    tables = fetch_all()
    load_raw(tables, DUCKDB_PATH)
    context.log.info(f"Loaded {', '.join(tables)} into {DUCKDB_PATH}")
