"""End-to-end API tests on recorded SCB data."""

from __future__ import annotations

import pytest
from app.config import settings


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_health_degraded_without_warehouse(client, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "duckdb_path", tmp_path / "missing.duckdb")
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["status"] == "degraded"


def test_quarterly_trend_for_one_county(client):
    rows = client.get("/trends?period_type=quarter&region_code=SE-AB").json()
    assert [r["period_start"] for r in rows][-1] == "2025-10-01"
    assert len(rows) == 8
    assert all(r["county"] == "Stockholms län" for r in rows)
    first_quarter = next(r for r in rows if r["period_start"] == "2025-01-01")
    assert first_quarter["avg_price_sek"] == 6_984_000


def test_yoy_matches_prices(client):
    first, last = client.get("/trends?property_type=apartment&region_code=SE").json()
    assert first["yoy_pct_change"] is None
    assert last["prior_year_avg_price_sek"] == first["avg_price_sek"]
    expected = (last["avg_price_sek"] / first["avg_price_sek"] - 1) * 100
    assert last["yoy_pct_change"] == pytest.approx(expected, abs=0.01)


def test_regions_are_ranked_and_exclude_sweden(client):
    rows = client.get("/regions?property_type=house").json()
    assert [r["price_rank"] for r in rows] == [1, 2, 3, 4]
    assert rows[0]["region_code"] == "SE-AB"
    assert "SE" not in {r["region_code"] for r in rows}


def test_region_lists_each_property_type(client):
    rows = client.get("/regions/SE-I").json()
    assert {r["property_type"] for r in rows} == {"house", "apartment", "holiday_home"}


def test_unknown_region(client):
    assert client.get("/regions/SE-ZZ").status_code == 404


@pytest.mark.parametrize("param", ["period_type", "property_type"])
def test_invalid_filter_is_rejected(client, param):
    assert client.get("/trends", params={param: "x' OR 1=1 --"}).status_code == 422


def test_region_code_is_not_injectable(client):
    assert client.get("/trends", params={"region_code": "x' OR 1=1 --"}).json() == []
