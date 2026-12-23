-- Counties ranked within each property type, for the latest year SCB has published.
with yearly as (
    select *
    from {{ ref('mart_price_trends') }}
    where period_type = 'year'
      and region_code != 'SE'
    qualify period_start = max(period_start) over (partition by property_type)
)

select
    region_code,
    county,
    property_type,
    cast(year(period_start) as integer)                                             as year,
    sales_count,
    avg_price_sek,
    median_price_sek,
    yoy_pct_change,
    cast(rank() over (partition by property_type order by avg_price_sek desc) as integer) as price_rank,
    cast(rank() over (partition by property_type order by sales_count desc) as integer)   as sales_rank
from yearly
