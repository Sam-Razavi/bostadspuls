-- SCB property sales: periods as dates, prices in SEK.
select
    s.region_code,
    r.region_name,
    r.region_level,
    r.county_code,
    s.property_type,
    s.period_type,
    case s.period_type
        -- "2026K3" -> 2026-07-01
        when 'quarter' then make_date(
            cast(left(period, 4) as integer), cast(right(period, 1) as integer) * 3 - 2, 1
        )
        else make_date(cast(period as integer), 1, 1)
    end                         as period_start,
    sales_count,
    avg_price_ksek * 1000       as avg_price_sek,
    median_price_ksek * 1000    as median_price_sek
from {{ source('raw_scb', 'scb_property_sales') }} s
left join {{ source('raw_scb', 'scb_regions') }} r using (region_code)
where avg_price_ksek is not null
  and sales_count > 0
