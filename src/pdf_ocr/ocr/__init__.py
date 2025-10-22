"""OCR pipeline components."""

from .gpu import ensure_pascal_gpu
from .pipeline import OCRPipeline, OCRPageResult

__all__ = ["ensure_pascal_gpu", "OCRPipeline", "OCRPageResult"]
