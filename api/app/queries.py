"""Mart queries, shared by the API routers and the static export."""

from __future__ import annotations

from .models import PeriodType, PropertyType, RegionLevel, RegionSummary, TrendPoint
from .warehouse import query


def get_trends(
    property_type: PropertyType, period_type: PeriodType, region_code: str | None = None
) -> list[TrendPoint]:
    """One region, or Sweden and every county when no region is given."""
    rows = query(
        """
        select * from marts.mart_price_trends
        where property_type = $property_type
          and period_type = $period_type
          and if($region_code is null, region_level != 'municipality', region_code = $region_code)
        order by period_start, region_name
        """,
        {
            "property_type": property_type.value,
            "period_type": period_type.value,
            "region_code": region_code,
        },
    )
    return [TrendPoint(**r) for r in rows]


def get_municipal_trends() -> list[TrendPoint]:
    """Every municipality, for the static export."""
    rows = query(
        """
        select * from marts.mart_price_trends
        where region_level = 'municipality'
        order by region_code, period_start, property_type
        """
    )
    return [TrendPoint(**r) for r in rows]


def get_regions(
    property_type: PropertyType | None = None,
    level: RegionLevel | None = None,
    region_code: str | None = None,
) -> list[RegionSummary]:
    rows = query(
        """
        select * from marts.mart_regional_comparison
        where ($property_type is null or property_type = $property_type)
          and ($level is null or region_level = $level)
          and ($region_code is null or region_code = $region_code)
        order by property_type, price_rank
        """,
        {
            "property_type": property_type.value if property_type else None,
            "level": level.value if level else None,
            "region_code": region_code,
        },
    )
    return [RegionSummary(**r) for r in rows]
