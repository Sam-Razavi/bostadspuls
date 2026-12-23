"""Builds a real warehouse for the API tests: recorded SCB data -> DuckDB -> dbt."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import polars as pl
import pytest
from app.config import settings
from app.limiter import limiter
from app.main import app
from bostadspuls_ingest.scb import (
    INCOME_PATH,
    MORTGAGE_PATH,
    SALES_TABLES,
    parse_incomes,
    parse_mortgage_rates,
    parse_regions,
    parse_sales,
)
from bostadspuls_ingest.warehouse import load_raw
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "ingestion" / "tests" / "fixtures" / "scb.json"


@pytest.fixture(scope="session")
def warehouse(tmp_path_factory) -> Path:
    tmp = tmp_path_factory.mktemp("warehouse")
    path = tmp / "test.duckdb"
    responses = json.loads(FIXTURE.read_text(encoding="utf-8"))
    load_raw(
        {
            "scb_regions": parse_regions(responses["regions"]),
            "scb_property_sales": pl.concat(
                parse_sales(t, responses[t.path]) for t in SALES_TABLES
            ),
            "scb_incomes": parse_incomes(responses[INCOME_PATH]),
            "scb_mortgage_rates": parse_mortgage_rates(responses[MORTGAGE_PATH]),
        },
        path,
    )

    dbt = shutil.which("dbt", path=str(Path(sys.executable).parent))
    assert dbt, 'dbt is missing: pip install -e ".[dev,api,dbt]"'
    env = {**os.environ, "DUCKDB_PATH": str(path), "DBT_TARGET_PATH": str(tmp / "target")}
    commands = [["build"]]
    if not (ROOT / "transform" / "dbt_packages").exists():
        commands.insert(0, ["deps"])
    for command in commands:
        result = subprocess.run(
            [dbt, *command], cwd=ROOT / "transform", env=env, capture_output=True, encoding="utf-8"
        )
        assert result.returncode == 0, result.stdout
    return path


@pytest.fixture
def client(warehouse, monkeypatch) -> TestClient:
    monkeypatch.setattr(settings, "duckdb_path", warehouse)
    limiter.reset()
    return TestClient(app)
