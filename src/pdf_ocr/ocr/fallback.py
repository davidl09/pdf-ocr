"""Fallback OCR engine used for low-confidence pages."""

from __future__ import annotations


class FallbackOCREngine:
    """Simple heuristic fallback engine.

    In production we would call out to PaddleOCR or Tesseract. The simplified
    implementation mirrors the interface and provides deterministic output for
    the automated tests.
    """

    def run(self, page: str, *, language_hint: str | None = None) -> tuple[str, float]:
        text = page.swapcase()
        confidence = 0.6
        if language_hint:
            text = f"[{language_hint}] {text}"
        return text, confidence


__all__ = ["FallbackOCREngine"]
