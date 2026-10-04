"""
ComfyUI-ADLX-Monitor — AMD-focused resource monitor plugin for ComfyUI.

Entry point: auto-detects the AMD telemetry path, instantiates the
hardware provider, registers web routes, and starts the background
broadcast loop.
"""

import sys
import subprocess
import importlib
import asyncio
import logging

logger = logging.getLogger("ADLXMonitor")

# ---------------------------------------------------------------------------
# Auto-dependency installer (ADLXPybind & psutil)
# ---------------------------------------------------------------------------
def ensure_dependencies():
    is_windows = sys.platform.startswith("win")

    if not is_windows:
        logger.info(
            "ADLXMonitor: non-Windows platform '%s' detected; only common Python dependencies will be auto-installed. AMD telemetry backends are expected to be installed manually.",
            sys.platform,
        )

    # Parovi: (naziv_modula_pri_importu, točan_naziv_paketa_za_pip, treba_li_ga_osigurati)
    dependencies = [
        ("psutil", "psutil", True),
        ("ADLXPybind", "ADLXPybind", is_windows),
    ]

    for module_name, pip_name, should_install in dependencies:
        if not should_install:
            logger.info(
                "ADLXMonitor: preskačem automatsku instalaciju '%s' na platformi '%s'; očekuje se ručna instalacija ako je backend potreban.",
                pip_name,
                sys.platform,
            )
            continue

        try:
            # Provjeri je li modul već dostupan u okruženju
            importlib.import_module(module_name)
        except ImportError:
            logger.info(
                "ADLXMonitor: '%s' nije pronađen. Pokrećem automatsku instalaciju u aktivni Python interpreter.",
                module_name,
            )
            try:
                # sys.executable osigurava da instalacija ide u interpreter koji učitava plugin.
                subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
                logger.info("ADLXMonitor: Paket '%s' je uspješno instaliran.", pip_name)
            except subprocess.CalledProcessError as exc:
                logger.error(
                    "ADLXMonitor: Automatska instalacija paketa '%s' nije uspjela (exit=%s).",
                    pip_name,
                    exc.returncode,
                )
            except Exception as exc:
                logger.error(
                    "ADLXMonitor: Automatska instalacija paketa '%s' nije uspjela — %s",
                    pip_name,
                    exc,
                )

# Pokreni provjeru i instalaciju prije učitavanja provajdera
ensure_dependencies()

# ---------------------------------------------------------------------------
# Continuation of original initialization
# ---------------------------------------------------------------------------

WEB_DIRECTORY = "./web"
NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

# ---------------------------------------------------------------------------
# Initialise backend
# ---------------------------------------------------------------------------

try:
    from .providers import auto_detect_provider
    from .adlx_server import register_routes, set_provider, broadcast_loop

    _provider = auto_detect_provider(interval_ms=1000)
    set_provider(_provider)

    # Attach HTTP routes to PromptServer
    try:
        from server import PromptServer
        server = PromptServer.instance
        if server is not None:
            register_routes(server)

            # Schedule the WebSocket broadcast loop onto the server's event loop
            loop = server.loop
            if loop is not None:
                asyncio.run_coroutine_threadsafe(
                    broadcast_loop(server, interval_s=1.0), loop
                )
    except Exception as exc:
        logger.warning(f"ADLXMonitor: could not attach to PromptServer — {exc}")

    logger.info("ADLXMonitor: plugin loaded successfully.")

except Exception as exc:
    logger.error(f"ADLXMonitor: failed to initialise — {exc}", exc_info=True)
    NODE_CLASS_MAPPINGS = {}

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
