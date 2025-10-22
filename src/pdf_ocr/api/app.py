"""FastAPI application factory."""

from __future__ import annotations

import logging
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ..observability.metrics import MetricsRegistry
from ..settings import Settings, get_settings
from .dependencies import ServiceContainer, build_metrics, build_queue, build_repository, build_storage
from .dependencies import get_container as dependency_get_container
from .routes import extract, metrics, result, status

LOGGER = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="DeepSeek-OCR Service", version="1.0.0")

    container = ServiceContainer(
        settings=settings,
        storage=build_storage(settings),
        queue=build_queue(settings),
        repository=build_repository(settings),
        metrics=build_metrics(settings),
    )
    app.state.container = container

    def _get_container() -> ServiceContainer:
        return app.state.container

    app.dependency_overrides[dependency_get_container] = _get_container

    @app.on_event("startup")
    async def _startup() -> None:  # pragma: no cover - simple logging
        LOGGER.info(
            "service.startup",
            extra={"environment": settings.environment, "queue_max": settings.queue_max_length},
        )

    @app.middleware("http")
    async def metrics_middleware(request: Request, call_next: Callable):
        response = await call_next(request)
        metrics_registry: MetricsRegistry = app.state.container.metrics
        metrics_registry.requests_total.labels(request.url.path, request.method, str(response.status_code)).inc()
        return response

    app.include_router(extract.router)
    app.include_router(result.router)
    app.include_router(status.router)
    app.include_router(metrics.router)

    @app.exception_handler(Exception)
    async def _exception_handler(_: Request, exc: Exception) -> JSONResponse:  # pragma: no cover - defensive
        LOGGER.exception("Unhandled exception", exc_info=exc)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    return app


__all__ = ["create_app"]
