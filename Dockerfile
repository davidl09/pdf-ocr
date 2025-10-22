FROM nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu22.04 AS base

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && \
    apt-get install -y --no-install-recommends python3 python3-pip python3-venv && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml uv.lock* ./
RUN python3 -m pip install --upgrade pip && \
    pip install uv && \
    uv pip install .

COPY src ./src
COPY main.py ./main.py

ENV PDF_OCR_ALLOW_CPU_FALLBACK=false
ENV PDF_OCR_ENVIRONMENT=production

EXPOSE 8000
CMD ["uvicorn", "pdf_ocr.api.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
