"""Price trends endpoint: /trends"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Query, Request

from .. import queries
from ..limiter import limiter
from ..models import PeriodType, PropertyType, TrendPoint

router = APIRouter()


@router.get("", response_model=list[TrendPoint])
@limiter.limit("60/minute")
def get_trends(
    request: Request,
    property_type: PropertyType = PropertyType.house,
    period_type: Annotated[
        PeriodType, Query(description="Only houses have quarterly figures")
    ] = PeriodType.year,
    region_code: Annotated[
        str | None, Query(description="SE, a county (SE-AB) or a municipality (0180)")
    ] = None,
) -> list[TrendPoint]:
    return queries.get_trends(property_type, period_type, region_code)
