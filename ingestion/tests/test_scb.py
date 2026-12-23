"""SCB ingestion tests, run against responses recorded from the real API."""

from __future__ import annotations

import json
import pathlib

import httpx
import polars as pl
import pytest
from bostadspuls_ingest import scb
from bostadspuls_ingest.regions import COUNTY_CODE_MAP, COUNTY_NAMES
from bostadspuls_ingest.warehouse import load_raw

FIXTURE = pathlib.Path(__file__).parent / "fixtures" / "scb.json"
RESPONSES = json.loads(FIXTURE.read_text(encoding="utf-8"))
QUARTERLY, YEARLY, APARTMENTS = scb.SALES_TABLES


def test_parse_quarterly_houses():
    df = scb.parse_sales(QUARTERLY, RESPONSES[QUARTERLY.path])
    row = df.row(by_predicate=(pl.col("region_code") == "SE-AB") & (pl.col("period") == "2025K1"),
                 named=True)
    assert row["property_type"] == "house"
    assert row["sales_count"] == 2140
    assert row["avg_price_ksek"] == 6984
    assert row["median_price_ksek"] is None


def test_parse_splits_property_types():
    df = scb.parse_sales(YEARLY, RESPONSES[YEARLY.path])
    assert set(df["property_type"]) == {"house", "holiday_home"}


def test_parse_apartments_have_median():
    df = scb.parse_sales(APARTMENTS, RESPONSES[APARTMENTS.path])
    assert df["median_price_ksek"].null_count() == 0


def test_parse_regions():
    df = scb.parse_regions(RESPONSES["regions"])
    rows = {r["region_code"]: r for r in df.iter_rows(named=True)}
    assert df["region_level"].value_counts().height == 3
    assert rows["SE-AB"]["region_name"] == "Stockholms län"
    assert rows["0180"] == {
        "region_code": "0180",
        "region_name": "Stockholm",
        "region_level": "municipality",
        "county_code": "SE-AB",
    }


def test_missing_values_become_null():
    data = {
        "columns": [
            {"code": "Region", "type": "d"},
            {"code": "Tid", "type": "t"},
            {"code": "X", "type": "c"},
        ],
        "data": [{"key": ["00", "2025"], "values": [".."]}],
    }
    assert scb.parse_scb_response(data)["X"].to_list() == [None]


def test_all_tables_share_one_schema():
    for table in scb.SALES_TABLES:
        assert dict(scb.parse_sales(table, RESPONSES[table.path]).schema) == scb.SALES_SCHEMA


def test_bad_request_is_not_retried(respx_mock):
    route = respx_mock.post(url__regex=".*").respond(400)
    with httpx.Client() as client, pytest.raises(httpx.HTTPStatusError):
        scb.fetch_table(client, QUARTERLY.path, scb.sales_query(QUARTERLY))
    assert route.call_count == 1


def test_empty_result_does_not_wipe_warehouse(tmp_path):
    with pytest.raises(ValueError):
        load_raw({"scb_property_sales": pl.DataFrame(schema=scb.SALES_SCHEMA)}, tmp_path / "x.duckdb")


def test_county_maps_are_complete():
    assert len(COUNTY_CODE_MAP) == 21
    assert set(COUNTY_CODE_MAP.values()) == set(COUNTY_NAMES)


def test_parse_incomes():
    df = scb.parse_incomes(RESPONSES[scb.INCOME_PATH])
    assert df.schema == {
        "region_code": pl.String,
        "year": pl.Int32,
        "median_income_ksek": pl.Float64,
    }
    assert {"SE", "SE-AB", "0180"} <= set(df["region_code"])


def test_parse_mortgage_rates():
    df = scb.parse_mortgage_rates(RESPONSES[scb.MORTGAGE_PATH])
    assert len(df) == 24
    assert str(df["month"].min()) == "2024-01-01"
