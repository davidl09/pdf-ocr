"""Service status endpoints."""

from __future__ import annotations

import platform
import time

from fastapi import APIRouter, Depends

from ...ocr.gpu import GPUNotAvailable, ensure_pascal_gpu
from ..dependencies import ServiceContainer, get_container

router = APIRouter()


@router.get("/status", response_model=dict)
async def get_status(container: ServiceContainer = Depends(get_container)) -> dict:
    try:
        gpu_name = ensure_pascal_gpu(container.settings.allow_cpu_fallback)
    except GPUNotAvailable as exc:
        gpu_name = f"unavailable: {exc}" if container.settings.allow_cpu_fallback else "unavailable"
    queue_depth = container.queue.depth()
    container.metrics.queue_depth.set(queue_depth)
    return {
        "environment": container.settings.environment,
        "queue_depth": queue_depth,
        "gpu": gpu_name,
        "version": platform.version(),
        "time": time.time(),
    }


@router.get("/healthz", response_model=dict)
async def healthz() -> dict:
    return {"status": "ok"}


@router.get("/livez", response_model=dict)
async def livez() -> dict:
    return {"status": "alive"}


__all__ = ["router", "get_status", "healthz", "livez"]
