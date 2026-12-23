"""SCB (Statistics Sweden) PxWeb API client for property sales.

Free, open data (CC0), no API key. Table browser:
https://www.statistikdatabasen.scb.se/pxweb/sv/ssd/START__BO__BO0501/
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import httpx
import polars as pl
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

from .config import SCB_BASE_URL
from .regions import COUNTY_CODE_MAP, COUNTY_NAMES

NATIONAL_REGION = "00"
REGION_CODES = {NATIONAL_REGION: "SE", **COUNTY_CODE_MAP}
REGION_NAMES = {"SE": "Sweden", **COUNTY_NAMES}

SALES_SCHEMA = {
    "region_code": pl.String,
    "county": pl.String,
    "property_type": pl.String,
    "period_type": pl.String,
    "period": pl.String,
    "sales_count": pl.Int64,
    "avg_price_ksek": pl.Float64,
    "median_price_ksek": pl.Float64,
}


@dataclass(frozen=True)
class SalesTable:
    """One SCB table, and how its codes map onto our columns."""

    path: str
    period_type: str
    contents: dict[str, str]  # SCB ContentsCode -> our column
    property_type: str | None = None  # fixed type, when the table covers only one
    property_types: dict[str, str] = field(default_factory=dict)  # Fastighetstyp -> our type


SALES_TABLES = (
    SalesTable(
        path="BO/BO0501/BO0501B/FastprisPSRegKv",
        period_type="quarter",
        property_type="house",
        contents={"BO0501L2": "sales_count", "BO0501L3": "avg_price_ksek"},
    ),
    SalesTable(
        path="BO/BO0501/BO0501B/FastprisSHRegionAr",
        period_type="year",
        property_types={"220": "house", "221": "holiday_home"},
        contents={"BO0501C1": "sales_count", "BO0501C2": "avg_price_ksek"},
    ),
    SalesTable(
        path="BO/BO0501/BO0501C/FastprisBRFRegionAr",
        period_type="year",
        property_type="apartment",
        contents={
            "BO0501R6": "sales_count",
            "BO0501R7": "avg_price_ksek",
            "BO0501R8": "median_price_ksek",
        },
    ),
)


def _is_transient(exc: BaseException) -> bool:
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code == 429 or exc.response.status_code >= 500
    return isinstance(exc, httpx.TransportError)


def build_query(table: SalesTable) -> dict[str, Any]:
    """Build a PxWeb query for all counties plus the whole country, all periods."""

    def item(code: str, values: list[str]) -> dict[str, Any]:
        return {"code": code, "selection": {"filter": "item", "values": values}}

    query = [item("Region", list(REGION_CODES)), item("ContentsCode", list(table.contents))]
    if table.property_types:
        query.append(item("Fastighetstyp", list(table.property_types)))
    query.append({"code": "Tid", "selection": {"filter": "all", "values": ["*"]}})
    return {"query": query, "response": {"format": "json"}}


@retry(
    retry=retry_if_exception(_is_transient),
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=2, max=30),
    reraise=True,
)
def fetch_table(table: SalesTable, client: httpx.Client) -> dict[str, Any]:
    """POST the query for one table and return the JSON response."""
    resp = client.post(f"{SCB_BASE_URL}/{table.path}", json=build_query(table))
    resp.raise_for_status()
    return resp.json()


def parse_scb_response(data: dict[str, Any]) -> pl.DataFrame:
    """Flatten a PxWeb JSON response: one column per dimension and per measure.

    Column types: "d" = dimension, "t" = time, "c" = contents (the measures).
    SCB marks missing values with ".." or similar, which become null.
    """
    dims = [c["code"] for c in data["columns"] if c["type"] != "c"]
    measures = [c["code"] for c in data["columns"] if c["type"] == "c"]
    schema = {**dict.fromkeys(dims, pl.String), **dict.fromkeys(measures, pl.Float64)}
    rows = [
        [*row["key"], *(_to_float(value) for value in row["values"])] for row in data["data"]
    ]
    return pl.DataFrame(rows, schema=schema, orient="row")


def _to_float(value: str) -> float | None:
    try:
        return float(value)
    except ValueError:
        return None


def parse_sales(table: SalesTable, data: dict[str, Any]) -> pl.DataFrame:
    """Parse one table's response into the shared SALES_SCHEMA layout."""
    df = parse_scb_response(data).rename({"Tid": "period", **table.contents})
    if table.property_types:
        property_type = pl.col("Fastighetstyp").replace_strict(table.property_types)
    else:
        property_type = pl.lit(table.property_type)
    if "median_price_ksek" not in df.columns:
        df = df.with_columns(pl.lit(None).alias("median_price_ksek"))
    return (
        df.with_columns(
            pl.col("Region").replace_strict(REGION_CODES).alias("region_code"),
            property_type.alias("property_type"),
            pl.lit(table.period_type).alias("period_type"),
        )
        .with_columns(pl.col("region_code").replace_strict(REGION_NAMES).alias("county"))
        .select(pl.col(name).cast(dtype) for name, dtype in SALES_SCHEMA.items())
    )


def fetch_sales() -> pl.DataFrame:
    """Fetch every configured SCB table and combine them."""
    with httpx.Client(timeout=60) as client:
        return pl.concat(parse_sales(t, fetch_table(t, client)) for t in SALES_TABLES)
