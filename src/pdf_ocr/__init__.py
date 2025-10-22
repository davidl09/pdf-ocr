"""Core package for the DeepSeek-OCR service."""

from importlib import metadata


try:  # pragma: no cover - fallback when package metadata missing
    __version__ = metadata.version("pdf-ocr")
except metadata.PackageNotFoundError:  # pragma: no cover
    __version__ = "0.0.0"

__all__ = ["__version__"]
