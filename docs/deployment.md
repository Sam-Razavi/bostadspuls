# Deployment

The dashboard is a static site on GitHub Pages, which is free for public repositories. There is no server, database or secret to manage.

`.github/workflows/deploy.yml` runs on every push to `main`, every Monday, and on demand:

1. Fetch SCB data into DuckDB
2. `dbt build`: models and data tests
3. `python -m app.export`: write the data as JSON files
4. Build the dashboard with `VITE_STATIC_DATA=true` and publish it

If a step fails, nothing is published and the site keeps its previous version.

## Setup (once)

In the repository, open **Settings → Pages** and set **Source** to **GitHub Actions**. Then push to `main`, or run the workflow from the **Actions** tab.

## Good to know

- GitHub turns off scheduled workflows after 60 days without repository activity. The site stays up, but the data stops updating until you enable the workflow again in the Actions tab.
- Pages has no rewrite rules, so the build writes a copy of `index.html` for every page and municipality (`vite.config.ts`). Links such as `/map` then open with status 200. A new page in `src/pages.ts` gets its file automatically.

## Build it locally

```bash
cd api && python -m app.export ../frontend/public/data
cd ../frontend && VITE_STATIC_DATA=true npm run build && npm run preview
```

## Hosting the API

Not needed for the dashboard. To serve it anyway, run `uvicorn app.main:app` from `api/` with `DUCKDB_PATH` pointing to the DuckDB file, and build the dashboard with `VITE_API_URL`.
