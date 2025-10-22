# DeepSeek-OCR Service

This repository packages a production-minded HTTP API for DeepSeek-OCR that is
designed to run on a single NVIDIA GTX 1080 Ti (SM 6.1). The implementation
follows the specification by providing an async API layer, Redis-backed queue,
GPU worker, object storage integration, fallback OCR, observability, and a
comprehensive automated test-suite.

## Features

- **FastAPI gateway** with `/extract`, `/result/{job_id}`, `/status`, `/healthz`,
  `/livez`, and `/metrics` endpoints.
- **Redis + RQ orchestration** with pluggable queue abstraction and in-memory
  fallbacks for tests.
- **GPU-aware worker** that validates Pascal compatibility, performs
  preprocessing, runs DeepSeek-OCR, triggers fallback OCR for low-confidence
  pages, and persists results back to the repository.
- **Object storage** abstraction supporting S3/MinIO and in-memory storage for
  development.
- **Prometheus metrics** (queue depth, request counts, latency, page volumes)
  and placeholders for OpenTelemetry wiring.
- **Retention-friendly design** with configurable TTLs and janitor hook.
- **Docker & Compose** definitions for api, worker, redis, minio, nginx,
  prometheus, and grafana services.
- **Makefile** helpers and tests covering GPU guards, pipeline fallback, and
  end-to-end API flow.

## Quickstart

```bash
# install development dependencies
make install

# run the automated tests
make test

# start the API locally
make run
```

For a production-like stack with Redis, MinIO, NGINX, Prometheus, and Grafana:

```bash
make up
```

The API will be available on `https://localhost:8443` (proxied via NGINX) and
plain HTTP on `http://localhost:8000` when running locally.

## Configuration

Configuration is managed through environment variables (prefixed with
`PDF_OCR_`). Key settings include:

| Variable | Description | Default |
|----------|-------------|---------|
| `PDF_OCR_ENVIRONMENT` | Deployment mode (`development`, `production`, `test`) | `development` |
| `PDF_OCR_ALLOW_CPU_FALLBACK` | Allow boot without Pascal GPU (dev/test only) | `false` |
| `PDF_OCR_REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
| `PDF_OCR_S3_ENDPOINT` | Optional custom S3 endpoint (e.g. MinIO) | `None` |
| `PDF_OCR_S3_BUCKET` | Bucket used for artefacts | `pdf-ocr` |
| `PDF_OCR_QUALITY_TIER` | Default OCR quality tier | `conservative` |

The `Settings` object in `pdf_ocr.settings` documents all tunables including
page rasterisation DPI, retention windows, and queue sizing.

## Testing

The automated test-suite uses in-memory replacements for Redis and object
storage. Tests include:

- GPU capability guards with CPU fallback support.
- Pipeline fallback OCR behaviour.
- End-to-end API happy-path including queueing, worker execution, and metrics.

Run the suite with `pytest`. The repo ships with `pytest.ini` to ensure the
`src/` directory is on `PYTHONPATH`.

## Worker Operations

`pdf_ocr.worker.process_job` performs the full job lifecycle:

1. Fetch object payloads from storage.
2. Rasterise/normalise pages (simplified text extraction in this reference
   implementation).
3. Run DeepSeek-OCR with Pascal guard rails and micro-batching.
4. Trigger fallback OCR when heuristics flag low-confidence output.
5. Persist structured results (`text`, `markdown`, `json`) and metrics.

A convenience `run_worker` helper starts an RQ worker pointing at the default
queue.

## Observability

The service exposes Prometheus metrics (queue depth, request totals, latency,
fallback counts) and is ready for OpenTelemetry tracing. Prometheus and Grafana
compose services are pre-configured for local experimentation.

## Future Improvements

- Swap the placeholder DeepSeek model wrapper with the official checkpoints.
- Extend PDF preprocessing with true PyMuPDF rasterisation and table-aware
  heuristics.
- Implement the janitor process for retention enforcement.
- Wire OTLP exporters and dashboards in Grafana.
- Support SSE/websocket streaming for job progress updates.
