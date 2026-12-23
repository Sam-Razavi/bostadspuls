"""Configuration loaded from environment variables."""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DUCKDB_PATH = Path(os.getenv("DUCKDB_PATH") or REPO_ROOT / "data" / "bostadspuls.duckdb")

SCB_BASE_URL = "https://api.scb.se/OV0104/v1/doris/sv/ssd"
