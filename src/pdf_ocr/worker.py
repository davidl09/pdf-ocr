"""RQ worker entrypoint and job processor."""

from __future__ import annotations

import logging
import time
from typing import Any

from redis import Redis
from rq import Connection, Queue, Worker

from .api.dependencies import build_metrics, build_repository, build_storage
from .ocr.deepseek import DeepSeekModel
from .ocr.fallback import FallbackOCREngine
from .ocr.pipeline import OCRPipeline
from .settings import get_settings

LOGGER = logging.getLogger(__name__)


def process_job(payload: dict[str, Any]) -> None:
    """Process a single OCR job.

    The payload originates from :class:`QueuePayload` and contains metadata such
    as the job identifier, selected quality tier and the object storage keys.
    """

    settings = get_settings()
    repository = build_repository(settings)
    storage = build_storage(settings)
    metrics = build_metrics(settings)
    model = DeepSeekModel(settings)
    fallback = FallbackOCREngine()
    pipeline = OCRPipeline(model, fallback, metrics, settings)

    job_id: str = payload["job_id"]
    job = repository.get(job_id)
    if job is None:
        LOGGER.error("Job %s missing from repository", job_id)
        return

    job.mark_running()
    repository.update(job)

    start_time = time.perf_counter()
    try:
        object_keys = payload.get("options", {}).get("object_keys") or [payload["object_key"]]
        data = storage.get_object(object_keys[0])
        options = payload.get("options", {})
        quality = payload.get("quality", settings.quality_tier)
        language_hint = options.get("language_hint")
        preserve_layout = options.get("preserve_layout", True)
        result = pipeline.process_document(
            data,
            content_type=payload.get("content_type", "application/pdf"),
            quality=quality,
            language_hint=language_hint,
            preserve_layout=preserve_layout,
        )
        job.mark_done(result)
        metrics.job_latency_seconds.observe(time.perf_counter() - start_time)
    except Exception as exc:  # pragma: no cover - error handling path
        LOGGER.exception("Failed to process job %s", job_id, exc_info=exc)
        job.mark_error(str(exc))
    finally:
        repository.update(job)


def run_worker() -> None:  # pragma: no cover - integration hook
    settings = get_settings()
    redis = Redis.from_url(settings.redis_url)
    with Connection(redis):
        worker = Worker([Queue("pdf-ocr")])
        worker.work()


__all__ = ["process_job", "run_worker"]
