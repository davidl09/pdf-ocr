import os

import pytest

from pdf_ocr.settings import get_settings


@pytest.fixture(autouse=True)
def reset_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
    os.environ.pop("PDF_OCR_ENVIRONMENT", None)
    os.environ.pop("PDF_OCR_ALLOW_CPU_FALLBACK", None)
