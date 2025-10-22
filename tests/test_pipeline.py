from pdf_ocr.observability.metrics import MetricsRegistry
from pdf_ocr.ocr.deepseek import DeepSeekOutput
from pdf_ocr.ocr.fallback import FallbackOCREngine
from pdf_ocr.ocr.pipeline import OCRPipeline
from pdf_ocr.settings import Settings


class DummyModel:
    def __init__(self, outputs):
        self._outputs = outputs

    def infer_pages(self, pages, *, language_hint, preserve_layout):
        return self._outputs


def test_pipeline_triggers_fallback():
    settings = Settings()
    metrics = MetricsRegistry(settings)
    fallback = FallbackOCREngine()
    low_confidence_output = DeepSeekOutput(
        text="xzy", markdown="xzy", json={}, confidence=0.1
    )
    model = DummyModel([low_confidence_output])
    pipeline = OCRPipeline(model, fallback, metrics, settings)
    result = pipeline.process_document(
        b"plain text page",
        content_type="text/plain",
        quality="conservative",
        language_hint="en",
        preserve_layout=True,
    )
    assert "[en]" in result.text
