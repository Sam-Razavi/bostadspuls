-- House sales in a county's municipalities must add up to the county figure (within 2%).
-- Municipalities with suppressed or no sales are missing, hence the margin.
with latest as (
    select * from {{ ref('mart_regional_comparison') }} where property_type = 'house'
),

municipal as (
    select county_code, sum(sales_count) as sales
    from latest
    where region_level = 'municipality'
    group by county_code
)

select c.region_code, c.sales_count, m.sales
from latest c
left join municipal m using (county_code)
where c.region_level = 'county'
  and (m.sales is null or abs(m.sales - c.sales_count) > 0.02 * c.sales_count)
