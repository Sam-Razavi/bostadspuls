"""Writes the API's responses as JSON files, so the dashboard can be hosted without a server.

Usage, from api/: python -m app.export ../frontend/public/data
"""

from __future__ import annotations

import sys
from itertools import product
from pathlib import Path

from pydantic import BaseModel, TypeAdapter

from .models import PeriodType, PropertyType
from .queries import get_regions, get_trends


def export(out: Path) -> list[Path]:
    """Write regions.json and one trends-<type>-<period>.json per series SCB publishes."""
    files: dict[str, list[BaseModel]] = {"regions": get_regions()}
    for property_type, period_type in product(PropertyType, PeriodType):
        if rows := get_trends(property_type, period_type):
            files[f"trends-{property_type}-{period_type}"] = rows

    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name, rows in files.items():
        if not rows:
            raise ValueError(f"No rows for {name}; run the ingestion and dbt build first")
        path = out / f"{name}.json"
        path.write_bytes(TypeAdapter(list[type(rows[0])]).dump_json(rows))
        written.append(path)
    return written


if __name__ == "__main__":
    for file in export(Path(sys.argv[1])):
        print(f"{file} ({file.stat().st_size // 1024} kB)")
