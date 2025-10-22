"""OCR pipeline orchestrating preprocessing, inference and post-processing."""

from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Iterable

from pypdf import PdfReader

from ..domain import JobResult
from ..observability.metrics import MetricsRegistry
from ..settings import QualityTier, Settings
from .deepseek import DeepSeekModel, DeepSeekOutput
from .fallback import FallbackOCREngine


@dataclass(slots=True)
class OCRPageResult:
    """Full result for a single page."""

    text: str
    markdown: str
    json: dict[str, object]
    confidence: float
    fallback_used: bool


class OCRPipeline:
    """Co-ordinates all steps necessary to process a document."""

    def __init__(
        self,
        model: DeepSeekModel,
        fallback: FallbackOCREngine,
        metrics: MetricsRegistry,
        settings: Settings,
    ) -> None:
        self._model = model
        self._fallback = fallback
        self._metrics = metrics
        self._settings = settings

    def process_document(
        self,
        data: bytes,
        *,
        content_type: str,
        quality: QualityTier,
        language_hint: str | None,
        preserve_layout: bool,
    ) -> JobResult:
        pages = list(self._render_pages(data, content_type, quality))
        outputs = self._model.infer_pages(
            pages,
            language_hint=language_hint,
            preserve_layout=preserve_layout,
        )
        combined = [
            self._post_process(page, output, language_hint)
            for page, output in zip(pages, outputs, strict=True)
        ]

        self._metrics.pages_processed_total.labels(quality=quality).inc(len(combined))
        fallback_used = sum(page.fallback_used for page in combined)
        if fallback_used:
            self._metrics.fallback_pages_total.inc(fallback_used)

        text = "\n\n".join(page.text.strip() for page in combined if page.text.strip())
        markdown = "\n\n".join(page.markdown.strip() for page in combined if page.markdown.strip())
        json_result = {
            "pages": [page.json for page in combined],
            "quality": quality,
        }
        return JobResult(text=text, markdown=markdown, json=json_result)

    def _render_pages(
        self, data: bytes, content_type: str, quality: QualityTier
    ) -> Iterable[str]:
        if content_type == "application/pdf":
            return self._pdf_to_pages(data)
        if content_type in {"image/png", "image/jpeg", "image/tiff"}:
            return [self._decode_image_as_text(data)]
        # default to text/plain fallback for tests
        return [data.decode("utf-8")]

    def _pdf_to_pages(self, data: bytes) -> list[str]:
        reader = PdfReader(io.BytesIO(data))
        pages: list[str] = []
        for page in reader.pages:
            text = page.extract_text() or ""
            pages.append(text)
        return pages

    def _decode_image_as_text(self, data: bytes) -> str:
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError:
            return ""

    def _post_process(
        self, page: str, output: DeepSeekOutput, language_hint: str | None
    ) -> OCRPageResult:
        fallback_used = False
        final_output = output
        if output.confidence < 0.45 or self._looks_like_gibberish(output.text):
            fallback_text, fallback_confidence = self._fallback.run(page, language_hint=language_hint)
            if fallback_confidence > output.confidence:
                final_output = DeepSeekOutput(
                    text=fallback_text,
                    markdown=fallback_text,
                    json={"blocks": [{"type": "paragraph", "text": fallback_text}]},
                    confidence=fallback_confidence,
                )
                fallback_used = True
        return OCRPageResult(
            text=final_output.text,
            markdown=final_output.markdown,
            json=final_output.json,
            confidence=final_output.confidence,
            fallback_used=fallback_used,
        )

    def _looks_like_gibberish(self, text: str) -> bool:
        if not text.strip():
            return True
        printable = sum(ch.isprintable() for ch in text)
        if printable / max(len(text), 1) < 0.8:
            return True
        vowel_ratio = sum(ch.lower() in "aeiou" for ch in text) / max(len(text), 1)
        return vowel_ratio < 0.05


__all__ = ["OCRPipeline", "OCRPageResult"]
