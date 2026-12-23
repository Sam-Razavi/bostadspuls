# Bostadspuls

**Swedish housing prices by county, since 1981.** Open data from Statistics Sweden (SCB), transformed with dbt in DuckDB, and shown in a Vue dashboard. No cloud account, API key or running cost.

[![CI](https://github.com/Sam-Razavi/bostadspuls/actions/workflows/ci.yml/badge.svg)](https://github.com/Sam-Razavi/bostadspuls/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

```mermaid
flowchart LR
    SCB[SCB open API] -->|httpx + Polars| RAW[(DuckDB raw)]
    RAW -->|dbt models + tests| MARTS[(DuckDB marts)]
    MARTS -->|JSON export| VUE[Vue 3 + ECharts<br/>GitHub Pages]
    MARTS --> API[FastAPI]
    API -->|local development| VUE
```

## Quick start

Requires Python 3.12+ and Node 20+.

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

| Property type | Period | From | SCB table |
|---|---|---|---|
| Houses | Quarterly | 1998 | `FastprisPSRegKv` |
| Houses and holiday homes | Yearly | 1981 | `FastprisSHRegionAr` |
| Apartments (bostadsrätter) | Yearly | 2000 | `FastprisBRFRegionAr` |

Prices are **average sale prices**, not price per m², which these tables don't include. The average also moves with the mix of homes sold, not only with the market. Median prices exist for apartments only.

County borders are derived from SCB's RegSO 2025 open geodata and simplified.

## API

| Path | Returns |
|---|---|
| `/trends?property_type=&period_type=&region_code=` | Prices, sales and year-over-year change over time |
| `/regions?property_type=` | Counties ranked by price, latest full year |
| `/regions/{region_code}` | One county, per property type |
| `/health`, `/metrics` | Health check, Prometheus metrics |

`region_code` is ISO 3166-2 (`SE-AB`), or `SE` for the whole country.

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

## Not active

The project was first designed around Booli listings in BigQuery. That code is kept but unused: `booli.py`, `bigquery.py`, `quality/` (Soda), and the dbt models disabled in `dbt_project.yml`. The Docker files also still describe that setup.

## License

MIT, see [LICENSE](LICENSE). Data: Statistics Sweden (SCB).
