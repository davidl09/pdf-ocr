"""GPU compatibility checks."""

from __future__ import annotations

import importlib


class GPUNotAvailable(RuntimeError):
    """Raised when a suitable GPU cannot be located."""


def ensure_pascal_gpu(allow_cpu_fallback: bool = False) -> str:
    """Validate that the environment exposes an SM 6.1 capable GPU.

    Parameters
    ----------
    allow_cpu_fallback:
        When ``True`` the function returns ``"cpu"`` if CUDA is unavailable. This is
        primarily used by the automated test-suite where GPUs are not present.
    """

    torch_spec = importlib.util.find_spec("torch")
    if torch_spec is None:
        if allow_cpu_fallback:
            return "cpu"
        raise GPUNotAvailable("PyTorch is not installed; cannot verify GPU support")

    torch = importlib.import_module("torch")
    if not torch.cuda.is_available():
        if allow_cpu_fallback:
            return "cpu"
        raise GPUNotAvailable("CUDA is not available")

    capability = torch.cuda.get_device_capability()
    if capability != (6, 1):
        raise GPUNotAvailable(
            f"Unsupported GPU capability {capability}; Pascal SM 6.1 is required"
        )

    arch_list = getattr(torch.cuda, "get_arch_list", lambda: [])()
    if arch_list and "sm_61" not in arch_list:
        raise GPUNotAvailable(
            "PyTorch installation lacks SM 6.1 kernels; rebuild with TORCH_CUDA_ARCH_LIST=6.1"
        )

    return torch.cuda.get_device_name(0)


__all__ = ["ensure_pascal_gpu", "GPUNotAvailable"]
