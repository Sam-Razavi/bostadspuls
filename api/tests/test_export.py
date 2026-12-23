"""The static files must hold exactly what the API returns."""

from __future__ import annotations

import json

from app.export import export


def test_export_matches_api(client, tmp_path):
    names = set(export(tmp_path))

    def file(name: str):
        return json.loads((tmp_path / f"{name}.json").read_text(encoding="utf-8"))

    assert {n for n in names if n.startswith("trends-")} == {
        "trends-house-quarter",
        "trends-house-year",
        "trends-apartment-year",
        "trends-holiday_home-year",
    }
    assert file("counties") == client.get("/regions").json()
    assert file("municipalities") == client.get("/regions?level=municipality").json()
    params = {"property_type": "house", "period_type": "quarter"}
    assert file("trends-house-quarter") == client.get("/trends", params=params).json()
    houses = [r for r in file("municipalities/0980") if r["property_type"] == "house"]
    assert houses == client.get("/trends?region_code=0980").json()
