"""The static files must hold exactly what the API returns."""

from __future__ import annotations

import json

from app.export import export


def test_export_matches_api(client, tmp_path):
    files = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in export(tmp_path)}

    assert set(files) == {
        "regions",
        "trends-house-quarter",
        "trends-house-year",
        "trends-apartment-year",
        "trends-holiday_home-year",
    }
    assert files["regions"] == client.get("/regions").json()
    params = {"property_type": "house", "period_type": "quarter"}
    assert files["trends-house-quarter"] == client.get("/trends", params=params).json()
