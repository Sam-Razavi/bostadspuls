-- Yearly average. Years without all 12 months (the first and the current one) are left out.
select
    cast(year(month) as integer) as year,
    round(avg(rate_pct), 2)      as mortgage_rate_pct
from {{ source('raw_scb', 'scb_mortgage_rates') }}
where rate_pct is not null
group by 1
having count(*) = 12
