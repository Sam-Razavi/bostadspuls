-- House sales in the four quarters must add up to SCB's separate yearly table (within 2%).
with by_year as (
    select
        region_code,
        year(period_start)                                      as year,
        sum(sales_count) filter (where period_type = 'quarter') as quarterly,
        count(*) filter (where period_type = 'quarter')         as quarters,
        sum(sales_count) filter (where period_type = 'year')    as yearly
    from {{ ref('stg_scb__property_sales') }}
    where property_type = 'house'
    group by all
)

select *
from by_year
where quarters = 4
  and abs(quarterly - yearly) > 0.02 * yearly
