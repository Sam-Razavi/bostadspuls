select
    region_code,
    year,
    median_income_ksek * 1000 as median_income_sek
from {{ source('raw_scb', 'scb_incomes') }}
where median_income_ksek is not null
