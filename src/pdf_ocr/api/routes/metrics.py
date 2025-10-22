"""Prometheus metrics endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from ..dependencies import ServiceContainer, get_container

router = APIRouter()


@router.get("/metrics")
async def metrics(container: ServiceContainer = Depends(get_container)) -> Response:
    data = generate_latest(container.metrics.registry)
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)


__all__ = ["router", "metrics"]
