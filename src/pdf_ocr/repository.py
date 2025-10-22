"""Persistence abstractions for job metadata."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Protocol

from redis import Redis

from .domain import JobMetadata, JobResult, JobStatus


class JobRepository(Protocol):
    """Interface used by the API and workers to manage jobs."""

    def create(self, job: JobMetadata) -> None:
        ...

    def get(self, job_id: str) -> JobMetadata | None:
        ...

    def update(self, job: JobMetadata) -> None:
        ...


class InMemoryJobRepository:
    """Simple in-memory repository primarily used for tests."""

    def __init__(self) -> None:
        self._jobs: dict[str, JobMetadata] = {}

    def create(self, job: JobMetadata) -> None:
        self._jobs[job.job_id] = job

    def get(self, job_id: str) -> JobMetadata | None:
        return self._jobs.get(job_id)

    def update(self, job: JobMetadata) -> None:
        self._jobs[job.job_id] = job


class RedisJobRepository:
    """Redis-backed implementation storing JSON payloads per job."""

    def __init__(self, client: Redis, prefix: str = "job:") -> None:
        self._client = client
        self._prefix = prefix

    def _key(self, job_id: str) -> str:
        return f"{self._prefix}{job_id}"

    def create(self, job: JobMetadata) -> None:
        payload = json.dumps(self._serialise(job))
        self._client.set(self._key(job.job_id), payload)

    def get(self, job_id: str) -> JobMetadata | None:
        payload = self._client.get(self._key(job_id))
        if not payload:
            return None
        data = json.loads(payload)
        return self._deserialise(data)

    def update(self, job: JobMetadata) -> None:
        self.create(job)

    def _serialise(self, job: JobMetadata) -> dict:
        result: dict[str, object] = asdict(job)
        if job.result is not None:
            result["result"] = {
                "text": job.result.text,
                "markdown": job.result.markdown,
                "json": job.result.json,
            }
        result["status"] = job.status.value
        result["created_at"] = job.created_at.isoformat()
        result["updated_at"] = job.updated_at.isoformat()
        return result

    def _deserialise(self, data: dict) -> JobMetadata:
        result_payload = data.get("result")
        result: JobResult | None = None
        if result_payload:
            result = JobResult(
                text=result_payload.get("text", ""),
                markdown=result_payload.get("markdown"),
                json=result_payload.get("json"),
            )
        job = JobMetadata(
            job_id=data["job_id"],
            status=JobStatus(data["status"]),
            created_at=datetime.fromisoformat(data["created_at"]).astimezone(timezone.utc),
            updated_at=datetime.fromisoformat(data["updated_at"]).astimezone(timezone.utc),
            result=result,
            errors=list(data.get("errors", [])),
            attributes=dict(data.get("attributes", {})),
        )
        return job


__all__ = [
    "JobRepository",
    "InMemoryJobRepository",
    "RedisJobRepository",
]
