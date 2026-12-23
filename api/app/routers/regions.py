"""Regional comparison endpoints: /regions and /regions/{code}"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from .. import queries
from ..limiter import limiter
from ..models import PropertyType, RegionSummary

router = APIRouter()


@router.get("", response_model=list[RegionSummary])
@limiter.limit("60/minute")
def get_regions(
    request: Request, property_type: PropertyType | None = None
) -> list[RegionSummary]:
    """Counties ranked by average price in the latest year; all property types by default."""
    return queries.get_regions(property_type)


@router.get("/{region_code}", response_model=list[RegionSummary])
@limiter.limit("60/minute")
def get_region(request: Request, region_code: str) -> list[RegionSummary]:
    """One county, one row per property type."""
    rows = queries.get_regions(region_code=region_code)
    if not rows:
        raise HTTPException(status_code=404, detail=f"Region '{region_code}' not found")
    return rows
