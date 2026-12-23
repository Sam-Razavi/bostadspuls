# Bostadspuls

**Swedish housing prices by county and municipality, since 1981.** Open data from Statistics Sweden (SCB), transformed with dbt in DuckDB, and shown in a Vue dashboard. No cloud account, API key or running cost.

**[Open the dashboard →](https://sam-razavi.github.io/bostadspuls/)**

[![CI](https://github.com/Sam-Razavi/bostadspuls/actions/workflows/ci.yml/badge.svg)](https://github.com/Sam-Razavi/bostadspuls/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

![Municipality table with average house prices, yearly change and price in yearly incomes](docs/screenshot.png)

## What you can look up

- **Your municipality:** house and holiday home prices in all 290, next to the county and Sweden.
- **Price map:** by county or municipality.
- **Trends:** houses since 1981 and apartments since 2000, with the change from a year earlier.
- **Affordability:** prices in years of local income, and mortgage interest as a share of income.

## How it works

```mermaid
flowchart LR
    SCB[SCB open API] -->|httpx + Polars| RAW[(DuckDB raw)]
    RAW -->|dbt models + tests| MARTS[(DuckDB marts)]
    MARTS -->|JSON export| VUE[Vue 3 + ECharts<br/>GitHub Pages]
    MARTS --> API[FastAPI]
    API -->|local development| VUE
```

## Quick start

Requires Python 3.12+ and Node 22.18+ (or 24.11+).

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev,api,dbt]"

# Load the data (creates data/bostadspuls.duckdb)
python -m bostadspuls_ingest
cd transform && dbt deps && dbt build && cd ..

# API: http://localhost:8000/docs
uvicorn app.main:app --app-dir api

# Dashboard, in a second terminal: http://localhost:5173
cd frontend && npm ci && npm run dev
```

Checks: `pytest`, `ruff check .`, and `npm run lint:ci` / `npm run build` in `frontend/`.

## Data

| Data | Period | From | SCB table |
|---|---|---|---|
| Houses | Quarterly | 1998 | `FastprisPSRegKv` |
| Houses and holiday homes | Yearly | 1981 | `FastprisSHRegionAr` |
| Apartments (bostadsrätter) | Yearly | 2000 | `FastprisBRFRegionAr` |
| Median income, ages 20–64 | Yearly | 1999 | `SamForvInk1` |
| Rate on new mortgages | Monthly | 2005 | `RantaT04N` |

Yearly house and holiday home prices and incomes cover Sweden, all 21 counties and all 290 municipalities. Apartment prices and quarterly figures stop at counties.

### Reading the figures

- Prices are **average sale prices**, not price per m², which these tables don't include. The average also moves with the mix of homes sold, not only with the market. Median prices exist for apartments only.
- Prices are **not adjusted for inflation**, so long-term increases look larger than they are in real terms.
- Yearly change and affordability are left out where there were **fewer than 10 sales**.
- Affordability compares the average price with **one** median income before tax. The interest measure assumes a loan for 85% of the price at that year's average rate, without repayments or the tax deduction (`loan_share` in `transform/dbt_project.yml`).

County and municipality borders are derived from SCB's RegSO 2025 open geodata and simplified.

## API

| Path | Returns |
|---|---|
| `/trends?property_type=&period_type=&region_code=` | Prices, sales and year-over-year change over time |
| `/regions?level=&property_type=` | Counties or municipalities ranked by price, latest full year |
| `/regions/{region_code}` | One county or municipality, per property type |
| `/health`, `/metrics` | Health check, Prometheus metrics |

`region_code` is `SE` for the whole country, ISO 3166-2 for a county (`SE-AB`), or SCB's code for a municipality (`0180`). Yearly rows in `/trends` include affordability: the price in years of local median income, and mortgage interest as a share of that income.

## Hosting

The published dashboard is a static site: `python -m app.export` writes the API's responses as JSON files, and the dashboard reads those instead of calling a server. GitHub Actions refreshes the data and republishes every week. See [docs/deployment.md](docs/deployment.md).

## Layout

| Folder | Contents |
|---|---|
| `ingestion/` | SCB client and DuckDB loader |
| `transform/` | dbt project: staging and marts |
| `api/` | FastAPI |
| `frontend/` | Vue 3 dashboard |
| `orchestration/` | Optional Dagster project with the same steps |
| `docs/` | [Architecture](docs/architecture.md) and [deployment](docs/deployment.md) |

## License

MIT, see [LICENSE](LICENSE). Data: Statistics Sweden (SCB).
