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

REGIONS_SCHEMA = {
    "region_code": pl.String,  # SE, SE-AB (county) or 0180 (municipality)
    "region_name": pl.String,
    "region_level": pl.String,
    "county_code": pl.String,
}

SALES_SCHEMA = {
    "region_code": pl.String,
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
    municipalities: bool = False  # whether the table also covers municipalities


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
        municipalities=True,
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

INCOME_PATH = "HE/HE0110/HE0110A/SamForvInk1"
INCOME_QUERY = {
    "Region": ["*"],
    "Kon": ["1+2"],
    "Alder": ["20-64"],
    "Inkomstklass": ["TOT"],
    "ContentsCode": ["HE0110J8"],  # median, thousand SEK
    "Tid": ["*"],
}

MORTGAGE_PATH = "FM/FM5001/FM5001C/RantaT04N"
MORTGAGE_QUERY = {
    "Referenssektor": ["1"],  # all lenders
    "Motpartssektor": ["2c"],  # households
    "Avtal": ["0100"],  # new and renegotiated loans
    "Rantebindningstid": ["1"],  # all fixation periods
    "ContentsCode": ["000004ZW"],  # percent
    "Tid": ["*"],
}


def _is_transient(exc: BaseException) -> bool:
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code == 429 or exc.response.status_code >= 500
    return isinstance(exc, httpx.TransportError)


def build_query(selections: dict[str, list[str]]) -> dict[str, Any]:
    """Build a PxWeb query. ["*"] selects every value of a variable."""
    return {
        "query": [
            {
                "code": code,
                "selection": {"filter": "all" if values == ["*"] else "item", "values": values},
            }
            for code, values in selections.items()
        ],
        "response": {"format": "json"},
    }


def sales_query(table: SalesTable) -> dict[str, Any]:
    """Query every region and period we use from a sales table."""
    selections = {
        "Region": ["*"] if table.municipalities else list(REGION_CODES),
        "ContentsCode": list(table.contents),
        "Tid": ["*"],
    }
    if table.property_types:
        selections["Fastighetstyp"] = list(table.property_types)
    return build_query(selections)


@retry(
    retry=retry_if_exception(_is_transient),
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=2, max=30),
    reraise=True,
)
def fetch_table(
    client: httpx.Client, path: str, query: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Return a table's data, or its metadata when no query is given."""
    url = f"{SCB_BASE_URL}/{path}"
    resp = client.post(url, json=query) if query else client.get(url)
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


def normalise_region(scb_code: pl.Expr) -> pl.Expr:
    """SCB region code -> ISO code for Sweden and counties; municipality codes stay as is."""
    return scb_code.replace(REGION_CODES).alias("region_code")


def parse_regions(metadata: dict[str, Any]) -> pl.DataFrame:
    """List all regions from a table's metadata, with the county each municipality is in."""
    region = next(v for v in metadata["variables"] if v["code"] == "Region")
    rows = []
    for scb_code, name in zip(region["values"], region["valueTexts"], strict=True):
        if scb_code == NATIONAL_REGION:
            rows.append(("SE", REGION_NAMES["SE"], "country", None))
        elif len(scb_code) == 2:
            code = COUNTY_CODE_MAP[scb_code]
            rows.append((code, REGION_NAMES[code], "county", code))
        else:
            rows.append((scb_code, name, "municipality", COUNTY_CODE_MAP[scb_code[:2]]))
    return pl.DataFrame(rows, schema=REGIONS_SCHEMA, orient="row")


def parse_sales(table: SalesTable, data: dict[str, Any]) -> pl.DataFrame:
    """Parse one table's response into the shared SALES_SCHEMA layout."""
    df = parse_scb_response(data).rename({"Tid": "period", **table.contents})
    if table.property_types:
        property_type = pl.col("Fastighetstyp").replace_strict(table.property_types)
    else:
        property_type = pl.lit(table.property_type)
    if "median_price_ksek" not in df.columns:
        df = df.with_columns(pl.lit(None).alias("median_price_ksek"))
    return df.with_columns(
        normalise_region(pl.col("Region")),
        property_type.alias("property_type"),
        pl.lit(table.period_type).alias("period_type"),
    ).select(pl.col(name).cast(dtype) for name, dtype in SALES_SCHEMA.items())


def parse_incomes(data: dict[str, Any]) -> pl.DataFrame:
    """Median yearly income before tax, ages 20-64, per region."""
    return parse_scb_response(data).select(
        normalise_region(pl.col("Region")),
        pl.col("Tid").cast(pl.Int32).alias("year"),
        pl.col("HE0110J8").alias("median_income_ksek"),
    )


def parse_mortgage_rates(data: dict[str, Any]) -> pl.DataFrame:
    """Average interest rate on new mortgages per month ("2026M10")."""
    return parse_scb_response(data).select(
        pl.col("Tid").str.to_date("%YM%m").alias("month"),
        pl.col("000004ZW").alias("rate_pct"),
    )


def fetch_all() -> dict[str, pl.DataFrame]:
    """Fetch everything from SCB: one DataFrame per raw table."""
    with httpx.Client(timeout=60) as client:
        regions_source = next(t for t in SALES_TABLES if t.municipalities)
        return {
            "scb_regions": parse_regions(fetch_table(client, regions_source.path)),
            "scb_property_sales": pl.concat(
                parse_sales(t, fetch_table(client, t.path, sales_query(t))) for t in SALES_TABLES
            ),
            "scb_incomes": parse_incomes(
                fetch_table(client, INCOME_PATH, build_query(INCOME_QUERY))
            ),
            "scb_mortgage_rates": parse_mortgage_rates(
                fetch_table(client, MORTGAGE_PATH, build_query(MORTGAGE_QUERY))
            ),
        }
