"""Domain objects shared across service components."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Mapping, MutableMapping


class JobStatus(str, Enum):
    """High-level job lifecycle states."""

    QUEUED = "queued"
    RUNNING = "running"
    DONE = "done"
    ERROR = "error"


@dataclass(slots=True)
class JobResult:
    """Structured OCR output for a single job."""

    text: str
    markdown: str | None = None
    json: Mapping[str, Any] | None = None


@dataclass(slots=True)
class JobMetadata:
    """Metadata persisted for job tracking."""

    job_id: str
    status: JobStatus
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    result: JobResult | None = None
    errors: list[str] = field(default_factory=list)
    attributes: MutableMapping[str, Any] = field(default_factory=dict)

    def mark_running(self) -> None:
        self.status = JobStatus.RUNNING
        self.updated_at = datetime.now(timezone.utc)

    def mark_done(self, result: JobResult) -> None:
        self.status = JobStatus.DONE
        self.result = result
        self.updated_at = datetime.now(timezone.utc)

    def mark_error(self, message: str) -> None:
        self.status = JobStatus.ERROR
        self.errors.append(message)
        self.updated_at = datetime.now(timezone.utc)


__all__ = ["JobStatus", "JobMetadata", "JobResult"]
