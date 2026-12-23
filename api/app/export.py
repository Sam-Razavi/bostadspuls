"""Writes the API's responses as JSON files, so the dashboard can be hosted without a server.

Usage, from api/: python -m app.export ../frontend/public/data
"""

from __future__ import annotations

import sys
from collections import defaultdict
from collections.abc import Sequence
from itertools import product
from pathlib import Path

from pydantic import BaseModel, TypeAdapter

from .models import PeriodType, PropertyType, RegionLevel
from .queries import get_municipal_trends, get_regions, get_trends


def export(out: Path) -> dict[str, int]:
    """Write all files and return their sizes in bytes.

    <level>.json                             latest year, every region on that level
    trends-<property type>-<period>.json     Sweden and counties
    municipalities/<code>.json               one municipality, yearly, all property types
    """
    files: dict[str, Sequence[BaseModel]] = {
        "counties": get_regions(level=RegionLevel.county),
        "municipalities": get_regions(level=RegionLevel.municipality),
    }
    for property_type, period_type in product(PropertyType, PeriodType):
        if rows := get_trends(property_type, period_type):
            files[f"trends-{property_type}-{period_type}"] = rows

    municipal = defaultdict(list)
    for point in get_municipal_trends():
        municipal[f"municipalities/{point.region_code}"].append(point)
    files |= municipal

    (out / "municipalities").mkdir(parents=True, exist_ok=True)
    sizes = {}
    for name, rows in files.items():
        if not rows:
            raise ValueError(f"No rows for {name}; run the ingestion and dbt build first")
        content = TypeAdapter(list[type(rows[0])]).dump_json(rows)
        (out / f"{name}.json").write_bytes(content)
        sizes[name] = len(content)
    return sizes


if __name__ == "__main__":
    sizes = export(Path(sys.argv[1]))
    print(f"Wrote {len(sizes)} files, {sum(sizes.values()) / 1e6:.1f} MB, to {sys.argv[1]}")
