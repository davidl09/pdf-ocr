from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from pdf_ocr.api.app import create_app
from pdf_ocr.settings import get_settings

FIXTURE_DIR = Path(__file__).parent / "fixtures"


def create_test_app(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("PDF_OCR_ENVIRONMENT", "test")
    monkeypatch.setenv("PDF_OCR_ALLOW_CPU_FALLBACK", "true")
    settings = get_settings()
    app = create_app(settings)
    return app


def test_extract_job_flow(monkeypatch):
    app = create_test_app(monkeypatch)
    client = TestClient(app)

    container = app.state.container
    storage = container.storage
    repository = container.repository
    metrics = container.metrics

    from pdf_ocr.worker import process_job

    monkeypatch.setattr("pdf_ocr.worker.build_storage", lambda settings: storage)
    monkeypatch.setattr("pdf_ocr.worker.build_repository", lambda settings: repository)
    monkeypatch.setattr("pdf_ocr.worker.build_metrics", lambda settings: metrics)

    pdf_bytes = (FIXTURE_DIR / "sample.pdf").read_bytes()

    response = client.post(
        "/extract",
        files={"files": ("sample.pdf", pdf_bytes, "application/pdf")},
        data={"quality": "conservative", "preserve_layout": True},
    )
    assert response.status_code == 202
    job_id = response.json()["job_id"]

    queue = container.queue
    job_entry = queue.pop()
    assert job_entry is not None
    queued_job_id, payload = job_entry
    assert queued_job_id == job_id

    payload_dict = payload.to_dict()
    payload_dict["content_type"] = "application/pdf"
    process_job(payload_dict)

    result = client.get(f"/result/{job_id}")
    assert result.status_code == 200
    body = result.json()
    assert body["status"] == "done"
    assert "DeepSeek OCR sample" in body["result"]["text"]

    metrics_response = client.get("/metrics")
    assert metrics_response.status_code == 200
    assert b"requests_total" in metrics_response.content

    status_response = client.get("/status")
    assert status_response.status_code == 200
