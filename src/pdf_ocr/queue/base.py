"""Queue protocol definitions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(slots=True)
class QueuePayload:
    """Payload enqueued for OCR processing."""

    job_id: str
    object_key: str
    quality: str
    options: dict[str, object]
    content_type: str

    def to_dict(self) -> dict[str, object]:
        return {
            "job_id": self.job_id,
            "object_key": self.object_key,
            "quality": self.quality,
            "options": self.options,
            "content_type": self.content_type,
        }


class QueueFull(RuntimeError):
    """Raised when the queue refuses to accept more jobs."""


class JobQueue(Protocol):
    """Minimal interface required by the API layer."""

    def enqueue(self, payload: QueuePayload) -> str:
        ...

    def depth(self) -> int:
        ...
