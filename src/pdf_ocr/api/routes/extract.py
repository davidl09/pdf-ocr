"""Upload endpoint."""

from __future__ import annotations

import hashlib
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from ...queue import QueueFull, QueuePayload
from ...settings import QualityTier
from ..dependencies import ServiceContainer, create_job_metadata, get_container

router = APIRouter()


@router.post("/extract", response_model=dict, status_code=202)
async def submit_extract_job(
    files: Annotated[list[UploadFile], File(...)],
    quality: QualityTier = "conservative",
    language_hint: str | None = None,
    preserve_layout: bool = True,
    container: ServiceContainer = Depends(get_container),
) -> dict:
    if not files:
        raise HTTPException(status_code=400, detail="At least one file must be provided")

    total_size = 0
    object_keys: list[str] = []
    for index, file in enumerate(files):
        payload = await file.read()
        total_size += len(payload)
        if total_size > container.settings.max_upload_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Upload too large")
        digest = hashlib.sha256(payload).hexdigest()
        key = f"jobs/{digest}/{index}-{file.filename}"
        container.storage.put_object(key, payload, file.content_type or "application/octet-stream")
        object_keys.append(key)

    queue_depth = container.queue.depth()
    container.metrics.queue_depth.set(queue_depth)

    if queue_depth >= container.settings.queue_max_length:
        raise HTTPException(status_code=429, detail="Queue is full, retry later")

    job_id = str(uuid.uuid4())
    job = create_job_metadata(job_id)
    job.attributes["objects"] = object_keys
    job.attributes["quality"] = quality
    job.attributes["language_hint"] = language_hint
    job.attributes["preserve_layout"] = preserve_layout
    container.repository.create(job)

    payload = QueuePayload(
        job_id=job_id,
        object_key=object_keys[0],
        quality=quality,
        options={
            "language_hint": language_hint,
            "preserve_layout": preserve_layout,
            "object_keys": object_keys,
        },
        content_type=files[0].content_type or "application/octet-stream",
    )

    try:
        container.queue.enqueue(payload)
    except QueueFull as exc:  # pragma: no cover - defensive, queue depth checked above
        raise HTTPException(status_code=429, detail=str(exc)) from exc

    container.metrics.requests_total.labels("/extract", "POST", "202").inc()
    return {"job_id": job_id}


__all__ = ["router", "submit_extract_job"]
