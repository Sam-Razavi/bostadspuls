"""Types shared by the routers."""

from __future__ import annotations

from datetime import date
from enum import StrEnum

from pydantic import BaseModel


class PropertyType(StrEnum):
    house = "house"
    apartment = "apartment"
    holiday_home = "holiday_home"


class PeriodType(StrEnum):
    quarter = "quarter"
    year = "year"


class TrendPoint(BaseModel):
    region_code: str
    county: str
    property_type: PropertyType
    period_type: PeriodType
    period_start: date
    sales_count: int
    avg_price_sek: float
    median_price_sek: float | None
    prior_year_avg_price_sek: float | None
    yoy_pct_change: float | None


class RegionSummary(BaseModel):
    region_code: str
    county: str
    property_type: PropertyType
    year: int
    sales_count: int
    avg_price_sek: float
    median_price_sek: float | None
    yoy_pct_change: float | None
    price_rank: int
    sales_rank: int
