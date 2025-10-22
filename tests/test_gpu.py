import importlib

import pytest

from pdf_ocr.ocr.gpu import GPUNotAvailable, ensure_pascal_gpu


def test_gpu_fallback_allows_cpu(monkeypatch):
    monkeypatch.setattr(importlib.util, "find_spec", lambda name: None)
    assert ensure_pascal_gpu(allow_cpu_fallback=True) == "cpu"


def test_gpu_missing_torch_raises(monkeypatch):
    original_find_spec = importlib.util.find_spec

    def fake_find_spec(name):
        if name == "torch":
            return None
        return original_find_spec(name)

    monkeypatch.setattr(importlib.util, "find_spec", fake_find_spec)
    with pytest.raises(GPUNotAvailable):
        ensure_pascal_gpu(allow_cpu_fallback=False)
