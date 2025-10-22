"""Thin wrapper around the DeepSeek-OCR model.

The implementation purposefully keeps the heavy model loading logic behind an
interface that can be mocked during unit tests. The actual production build is
expected to integrate with the official DeepSeek-OCR weights distributed via
Hugging Face. For the scope of this repository we implement a lightweight
placeholder that mimics the behaviour closely enough for exercising the rest of
the system.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from ..settings import Settings
from .gpu import ensure_pascal_gpu


@dataclass(slots=True)
class DeepSeekOutput:
    """Structured output emitted by :class:`DeepSeekModel`."""

    text: str
    markdown: str
    json: dict[str, object]
    confidence: float


class DeepSeekModel:
    """Simplified DeepSeek-OCR runner."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self.device_name = ensure_pascal_gpu(settings.allow_cpu_fallback)
        self._warmed_up = False

    def warmup(self) -> None:
        """Simulate a warmup pass."""

        self._warmed_up = True

    def infer_pages(
        self,
        pages: Iterable[str],
        *,
        language_hint: str | None,
        preserve_layout: bool,
    ) -> list[DeepSeekOutput]:
        """Run OCR on already rasterised pages.

        Parameters
        ----------
        pages:
            Iterable of page payloads. In the production implementation this
            would contain image tensors; for the test harness we pass through the
            extracted page text and simply echo it back.
        """

        if not self._warmed_up:
            self.warmup()

        results: list[DeepSeekOutput] = []
        for page in pages:
            text = page
            markdown = page if preserve_layout else page.replace("\n", " ")
            json_payload = {
                "blocks": [
                    {"type": "paragraph", "text": line}
                    for line in page.splitlines()
                    if line.strip()
                ],
                "language": language_hint or "unknown",
            }
            confidence = self._confidence_score(page)
            results.append(
                DeepSeekOutput(text=text, markdown=markdown, json=json_payload, confidence=confidence)
            )
        return results

    def _confidence_score(self, text: str) -> float:
        if not text:
            return 0.0
        alpha_ratio = sum(ch.isalpha() for ch in text) / max(len(text), 1)
        return max(0.1, min(0.99, alpha_ratio))


__all__ = ["DeepSeekModel", "DeepSeekOutput"]
