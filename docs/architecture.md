# Architecture

```
SCB PxWeb API (sales, incomes, mortgage rates)
    │  python -m bostadspuls_ingest: fetch all periods, replace the raw tables
    ▼
raw.scb_property_sales, scb_regions, scb_incomes, scb_mortgage_rates
    │  dbt views: periods to dates, thousand SEK to SEK
    ▼
staging.stg_scb__property_sales, stg_scb__incomes, stg_scb__mortgage_rates
    │  dbt table: adds year-over-year change and affordability
    ▼
marts.mart_price_trends ──► marts.mart_regional_comparison (latest year, ranked)
    │                              │
    └──────────────┬───────────────┘
                   ▼
             api/app/queries.py
              │             │
              ▼             ▼
        app.export       FastAPI
        JSON files       (local development)
              │             │
              └──────┬──────┘
                     ▼
              Vue dashboard
```

## Decisions

- **DuckDB, not a cloud warehouse.** The full dataset is about 40,000 rows in one file.
- **Full reload every run.** SCB revises old figures, and a reload takes seconds.
- **The API opens the file read-only per request**, so the pipeline can refresh it meanwhile.
- **Tests use recorded SCB responses** and run the real dbt build, so a mismatch between ingestion, SQL and API fails CI.
- `test_quarters_match_year` checks two independent SCB tables against each other, and `test_municipalities_match_county` checks that municipalities add up to their county.
- **Few sales, no ratios.** Year-over-year change and affordability are left empty when a figure rests on fewer than 10 sales.
- **Published as static files.** The data changes quarterly, so a server would only add cost. The export and the API share the same queries, and a test checks that they return the same data.

See [deployment.md](deployment.md) for the weekly refresh.
