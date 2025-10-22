"""FastAPI dependency wiring."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Depends
from redis import Redis

from ..observability.metrics import MetricsRegistry
from ..queue import JobQueue, QueuePayload, RQJobQueue
from ..repository import InMemoryJobRepository, JobRepository, RedisJobRepository
from ..settings import Settings, get_settings
from ..storage import InMemoryObjectStorage, ObjectStorage, S3ObjectStorage


@dataclass
class ServiceContainer:
    settings: Settings
    storage: ObjectStorage
    queue: JobQueue
    repository: JobRepository
    metrics: MetricsRegistry


def provide_settings() -> Settings:
    return get_settings()


def build_storage(settings: Settings) -> ObjectStorage:
    if settings.environment == "test":
        return InMemoryObjectStorage()
    return S3ObjectStorage(settings)


def build_repository(settings: Settings) -> JobRepository:
    if settings.environment == "test":
        return InMemoryJobRepository()
    try:
        client = Redis.from_url(settings.redis_url)
    except Exception:  # pragma: no cover - Redis connection errors
        return InMemoryJobRepository()
    return RedisJobRepository(client)


def build_queue(settings: Settings) -> JobQueue:
    if settings.environment == "test":
        return InMemoryJobQueue()
    try:
        client = Redis.from_url(settings.redis_url)
    except Exception:  # pragma: no cover - Redis connection errors
        return InMemoryJobQueue()
    return RQJobQueue(client, max_length=settings.queue_max_length)


def build_metrics(settings: Settings) -> MetricsRegistry:
    return MetricsRegistry(settings)


def get_container(
    settings: Settings = Depends(provide_settings),
) -> ServiceContainer:
    storage = build_storage(settings)
    repository = build_repository(settings)
    queue = build_queue(settings)
    metrics = build_metrics(settings)
    return ServiceContainer(
        settings=settings,
        storage=storage,
        queue=queue,
        repository=repository,
        metrics=metrics,
    )


class InMemoryJobQueue(JobQueue):
    """Fallback queue used in tests when Redis is unavailable."""

    def __init__(self) -> None:
        self._items: list[tuple[str, QueuePayload]] = []

    def enqueue(self, payload: QueuePayload) -> str:
        self._items.append((payload.job_id, payload))
        return payload.job_id

    def depth(self) -> int:
        return len(self._items)

    def pop(self) -> tuple[str, QueuePayload] | None:
        if not self._items:
            return None
        return self._items.pop(0)


def create_job_metadata(job_id: str):
    from ..domain import JobMetadata, JobStatus

    return JobMetadata(job_id=job_id, status=JobStatus.QUEUED)


__all__ = [
    "ServiceContainer",
    "build_metrics",
    "build_queue",
    "build_repository",
    "build_storage",
    "create_job_metadata",
    "get_container",
    "provide_settings",
]
