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


class RegionLevel(StrEnum):
    country = "country"
    county = "county"
    municipality = "municipality"


class Region(BaseModel):
    region_code: str
    region_name: str
    region_level: RegionLevel
    county_code: str | None


class TrendPoint(Region):
    property_type: PropertyType
    period_type: PeriodType
    period_start: date
    sales_count: int
    avg_price_sek: float
    median_price_sek: float | None
    prior_year_avg_price_sek: float | None
    yoy_pct_change: float | None
    # Yearly rows only
    median_income_sek: float | None
    mortgage_rate_pct: float | None
    price_to_income: float | None
    interest_pct_of_income: float | None


class RegionSummary(Region):
    property_type: PropertyType
    year: int
    sales_count: int
    avg_price_sek: float
    median_price_sek: float | None
    yoy_pct_change: float | None
    price_to_income: float | None
    price_to_income_year: int | None
    price_rank: int
    sales_rank: int
