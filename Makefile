.PHONY: install test run build up down

install:
pip install -e .[dev]

test:
pytest

run:
uvicorn pdf_ocr.api.app:create_app --factory --host 0.0.0.0 --port 8000

build:
docker build -t pdf-ocr:latest .

up:
docker compose up --build

down:
docker compose down
