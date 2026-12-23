"""Health check endpoint."""

from __future__ import annotations

import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from ..warehouse import query

logger = logging.getLogger(__name__)
router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    detail: str | None = None


@router.get("/health", response_model=HealthResponse)
def health() -> JSONResponse:
    try:
        query("select 1 from marts.mart_price_trends limit 1")
        return JSONResponse(status_code=200, content={"status": "ok"})
    except Exception as exc:
        logger.warning("Health check: warehouse unavailable: %s", exc)
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "detail": "Warehouse unavailable"},
        )
