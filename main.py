"""Command line entry point for the DeepSeek-OCR service."""

from __future__ import annotations

import uvicorn

from pdf_ocr.settings import get_settings


def main() -> None:  # pragma: no cover - thin wrapper
    settings = get_settings()
    uvicorn.run(
        "pdf_ocr.api.app:create_app",
        factory=True,
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "development",
    )


if __name__ == "__main__":  # pragma: no cover
    main()
