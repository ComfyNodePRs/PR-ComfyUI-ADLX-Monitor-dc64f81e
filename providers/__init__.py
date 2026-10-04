"""
providers/__init__.py — AMD-first provider registry for the fork.

This fork intentionally narrows runtime support to AMD telemetry paths:

- Windows → AMDProvider using ADLX
- Linux/ROCm → AMDProvider using AMD SMI / ROCm SMI
- PyTorch provides allocator statistics when available

If no supported AMD telemetry backend is available, the registry exposes
a clear configuration error instead of falling back to Intel or NVIDIA.
"""

import logging
import os
from .base import BaseGPUProvider, ErrorGPUProvider, GPUSnapshot
from .config_store import DEFAULT_PROVIDER_MODE, load_plugin_config

logger = logging.getLogger("ADLXMonitor")


def _get_provider_mode() -> str:
    return load_plugin_config().get("provider_mode", DEFAULT_PROVIDER_MODE)


def _build_provider(provider_name: str, interval_ms: int) -> BaseGPUProvider:
    if provider_name == "amd":
        from .amd import AMDProvider
        return AMDProvider(interval_ms=interval_ms)
    raise ValueError(f"Unsupported provider name: {provider_name}")


def _provider_ready(provider_name: str, provider: BaseGPUProvider) -> bool:
    if provider_name == "amd":
        return bool(
            getattr(provider, "_adlx_ok", False)
            or getattr(provider, "_amdsmi_ok", False)
            or getattr(provider, "_rocm_ok", False)
        )
    return False


def _provider_failure_reason(provider_name: str, provider: BaseGPUProvider) -> str:
    if provider_name == "amd":
        adlx_ok = bool(getattr(provider, "_adlx_ok", False))
        amdsmi_ok = bool(getattr(provider, "_amdsmi_ok", False))
        rocm_ok = bool(getattr(provider, "_rocm_ok", False))

        if os.name == "nt":
            if not adlx_ok:
                if not _can_try_amd_adlx():
                    return "ADLXPybind is not installed or cannot be imported on Windows."
                return "ADLX is present, but no AMD GPU telemetry could be initialized."

        if not amdsmi_ok and not rocm_ok:
            return "Neither AMD SMI nor ROCm SMI telemetry is available."

        return "AMD provider did not expose usable telemetry."

    return "Requested provider could not be initialized."


def _try_provider(provider_name: str, interval_ms: int) -> tuple[BaseGPUProvider | None, str | None]:
    try:
        provider = _build_provider(provider_name, interval_ms)
        if _provider_ready(provider_name, provider):
            return provider, None
        reason = _provider_failure_reason(provider_name, provider)
        provider.stop()
        return None, reason
    except Exception as exc:
        logger.warning(f"ADLXMonitor: {provider_name} provider init failed — {exc}")
        return None, str(exc)


def _make_forced_provider_error(provider_name: str, reason: str | None, interval_ms: int) -> BaseGPUProvider:
    reason_text = reason or "No detailed diagnostic reason was captured."
    message = (
        f"Forced provider '{provider_name}' is unavailable. "
        f"Reason: {reason_text} "
        "Change Provider Mode or fix the driver/runtime."
    )
    return ErrorGPUProvider(message, gpu_vendor=provider_name, interval_ms=interval_ms)


def auto_detect_provider(interval_ms: int = 1000) -> BaseGPUProvider:
    """
    Detect AMD telemetry support and return the AMD provider.

    This fork no longer falls back to Intel or NVIDIA providers.
    """

    provider_mode = _get_provider_mode()

    if provider_mode == "force-amd":
        provider, reason = _try_provider("amd", interval_ms)

        if provider is not None:
            logger.info(
                "ADLXMonitor: forced AMD provider mode selected."
            )
            return provider

        logger.error(
            f"ADLXMonitor: forced AMD provider unavailable — "
            f"{reason or 'unknown reason'}."
        )

        return _make_forced_provider_error(
            "amd",
            reason,
            interval_ms,
        )

    # auto
    provider, reason = _try_provider("amd", interval_ms)

    if provider is not None:
        logger.info(
            "ADLXMonitor: AMD telemetry available — using AMDProvider."
        )
        return provider

    logger.error(
        f"ADLXMonitor: no supported AMD telemetry path detected — "
        f"{reason or 'unknown reason'}."
    )

    return ErrorGPUProvider(
        f"No supported AMD telemetry path was detected. "
        f"Reason: {reason or 'unknown reason'}",
        gpu_vendor="amd",
        interval_ms=interval_ms,
    )

# ---------------------------------------------------------------------------
# Primary detectors — AMD torch-based checks
# ---------------------------------------------------------------------------

def _can_try_amd_adlx() -> bool:
    """Return True if Windows AMD ADLX support is installed and worth trying."""
    if os.name != "nt":
        return False

    try:
        import ADLXPybind  # noqa: F401
        return True
    except Exception:
        return False


__all__ = [
    "BaseGPUProvider",
    "ErrorGPUProvider",
    "GPUSnapshot",
    "auto_detect_provider",
]
