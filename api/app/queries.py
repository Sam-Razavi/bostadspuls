"""Mart queries, shared by the API routers and the static export."""

from __future__ import annotations

from .models import PeriodType, PropertyType, RegionSummary, TrendPoint
from .warehouse import query


def get_trends(
    property_type: PropertyType, period_type: PeriodType, region_code: str | None = None
) -> list[TrendPoint]:
    rows = query(
        """
        select * from marts.mart_price_trends
        where property_type = $property_type
          and period_type = $period_type
          and ($region_code is null or region_code = $region_code)
        order by period_start, county
        """,
        {
            "property_type": property_type.value,
            "period_type": period_type.value,
            "region_code": region_code,
        },
    )
    return [TrendPoint(**r) for r in rows]


def get_regions(
    property_type: PropertyType | None = None, region_code: str | None = None
) -> list[RegionSummary]:
    rows = query(
        """
        select * from marts.mart_regional_comparison
        where ($property_type is null or property_type = $property_type)
          and ($region_code is null or region_code = $region_code)
        order by property_type, price_rank
        """,
        {
            "property_type": property_type.value if property_type else None,
            "region_code": region_code,
        },
    )
    return [RegionSummary(**r) for r in rows]
