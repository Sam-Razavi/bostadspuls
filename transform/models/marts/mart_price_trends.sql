-- Prices and sales over time, with the change from the same period a year earlier.
with sales as (
    select * from {{ ref('stg_scb__property_sales') }}
)

select
    s.region_code,
    s.region_name,
    s.region_level,
    s.county_code,
    s.property_type,
    s.period_type,
    s.period_start,
    s.sales_count,
    s.avg_price_sek,
    s.median_price_sek,
    prev.avg_price_sek                                              as prior_year_avg_price_sek,
    -- An average of a handful of sales says little, so no change is given for those
    case
        when least(s.sales_count, prev.sales_count) >= 10
            then round((s.avg_price_sek / prev.avg_price_sek - 1) * 100, 2)
    end                                                             as yoy_pct_change
from sales s
left join sales prev
    on  prev.region_code = s.region_code
    and prev.property_type = s.property_type
    and prev.period_type = s.period_type
    and prev.period_start = s.period_start - interval 1 year
