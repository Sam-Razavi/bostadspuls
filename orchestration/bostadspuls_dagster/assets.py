"""Software-defined asset for SCB ingestion."""

from bostadspuls_ingest.config import DUCKDB_PATH
from bostadspuls_ingest.scb import fetch_sales
from bostadspuls_ingest.warehouse import load_sales
from dagster import AssetExecutionContext, asset


@asset(
    key=["raw_scb", "scb_property_sales"],  # the dbt source, so dbt models run after it
    group_name="ingestion",
    description="SCB property sales per county, loaded into DuckDB (raw.scb_property_sales).",
)
def scb_property_sales(context: AssetExecutionContext) -> None:
    sales = fetch_sales()
    load_sales(sales, DUCKDB_PATH)
    context.log.info(f"Loaded {len(sales)} rows into {DUCKDB_PATH}")
