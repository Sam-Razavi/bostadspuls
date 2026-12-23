"""Read-only access to the DuckDB marts."""

from typing import Any

import duckdb

from .config import settings


def query(sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Run a query and return dict rows.

    Connects per call (a few ms) so the pipeline can refresh the file while the API runs.
    """
    with duckdb.connect(str(settings.duckdb_path), read_only=True) as con:
        cursor = con.execute(sql, params or {})
        columns = [c[0] for c in cursor.description]
        return [dict(zip(columns, row, strict=True)) for row in cursor.fetchall()]
