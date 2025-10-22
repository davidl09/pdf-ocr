"""Result retrieval endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ...domain import JobStatus
from ...repository import JobRepository
from ..dependencies import get_repository

router = APIRouter()


@router.get("/result/{job_id}", response_model=dict)
async def get_result(job_id: str, repository: JobRepository = Depends(get_repository)) -> dict:
    job = repository.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Unknown job")
    payload: dict[str, object] = {
        "job_id": job.job_id,
        "status": job.status.value,
        "errors": job.errors,
    }
    if job.status == JobStatus.DONE and job.result is not None:
        payload["result"] = {
            "text": job.result.text,
            "markdown": job.result.markdown,
            "json": job.result.json,
        }
    return payload


__all__ = ["router", "get_result"]
