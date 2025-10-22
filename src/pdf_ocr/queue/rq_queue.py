"""RQ implementation of :class:`JobQueue`."""

from __future__ import annotations

from redis import Redis
from rq import Queue

from .base import JobQueue, QueueFull, QueuePayload


class RQJobQueue(JobQueue):
    """Redis Queue backed job queue."""

    def __init__(self, redis: Redis, name: str = "pdf-ocr", max_length: int | None = None) -> None:
        self._queue = Queue(name, connection=redis, is_async=True)
        self._max_length = max_length

    def enqueue(self, payload: QueuePayload) -> str:
        if self._max_length is not None and self.depth() >= self._max_length:
            raise QueueFull("Queue length exceeded")
        job = self._queue.enqueue("pdf_ocr.worker.process_job", payload.to_dict())
        return job.id

    def depth(self) -> int:
        return self._queue.count
