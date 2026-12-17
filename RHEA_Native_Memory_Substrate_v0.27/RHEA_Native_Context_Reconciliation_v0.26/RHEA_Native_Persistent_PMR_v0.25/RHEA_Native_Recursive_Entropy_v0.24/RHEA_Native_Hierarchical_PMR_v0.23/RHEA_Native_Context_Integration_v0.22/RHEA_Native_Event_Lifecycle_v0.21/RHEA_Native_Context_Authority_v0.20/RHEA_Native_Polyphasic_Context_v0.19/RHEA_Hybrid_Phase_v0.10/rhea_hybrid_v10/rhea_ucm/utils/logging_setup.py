# -*- coding: utf-8 -*-
# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ®  2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.            ║
# ║ ⌬ ZADEIAN-RHEA Sentinel Iteration_2                                     ║
# ║ ⌬ File: /rhea_ucm/utils/logging_setup.py                                ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♇🧙‍♂️♏                                     ║
# ║ ⌬ Description: Centralized Logging System                               ║
# ╚══════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import json
import logging
import os
import sys
import threading
from datetime import datetime
from typing import Any, Optional

import numpy as np

# Frozen path compatibility (Nuitka, PyInstaller, etc.)
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

LOGS_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

THREAT_EVENT_LOG = os.path.join(LOGS_DIR, "threat_events.jsonl")

# Global synchronization
_LOGGER_LOCK = threading.RLock()
_THREAT_LOCK = threading.RLock()

# Session state
_GLOBAL_LOG_FILE: Optional[str] = None
_GLOBAL_SESSION_ID: Optional[str] = None

# Optional guard suppression hook
_FILE_GUARD_STATE = None


# ════════════════════════════════════════════════════════════════════════════
# SESSION / PATH HELPERS
# ════════════════════════════════════════════════════════════════════════════
def get_log_dir(base: str = "logs", session_prefix: str = "RTS") -> str:
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = os.path.join(BASE_DIR, base, f"{session_prefix}_{now}")
    os.makedirs(log_dir, exist_ok=True)
    return log_dir


def get_global_log_file() -> Optional[str]:
    return _GLOBAL_LOG_FILE


def get_global_session_id() -> Optional[str]:
    return _GLOBAL_SESSION_ID


def register_file_guard_state(file_guard_state: Any) -> None:
    """
    Optional integration point so logging writes can suppress FileGuard storms.
    """
    global _FILE_GUARD_STATE
    _FILE_GUARD_STATE = file_guard_state


def _maybe_suppress_guard(path: str, duration_s: float = 1.5) -> None:
    """
    Best-effort guard suppression before internal writes.
    """
    if _FILE_GUARD_STATE is None:
        return
    try:
        from rhea_ucm.utils.file_guard import suppress_file_guard_for_path
        suppress_file_guard_for_path(_FILE_GUARD_STATE, path, duration_s=duration_s)
    except Exception:
        pass


# ════════════════════════════════════════════════════════════════════════════
# LOGGER FACTORY — Per-module or session-based logger
# ════════════════════════════════════════════════════════════════════════════
def setup_logger(name: str, log_dir: str, logfile: str | None = None) -> logging.Logger:
    if not logfile:
        logfile = name

    os.makedirs(log_dir, exist_ok=True)
    full_path = os.path.join(log_dir, f"{logfile}.log")

    with _LOGGER_LOCK:
        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)
        logger.propagate = False

        # Avoid duplicate handlers for same target file
        for h in logger.handlers:
            if isinstance(h, logging.FileHandler):
                try:
                    if os.path.abspath(h.baseFilename) == os.path.abspath(full_path):
                        return logger
                except Exception:
                    continue

        _maybe_suppress_guard(full_path)

        file_handler = logging.FileHandler(full_path, encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(
            logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S")
        )

        logger.addHandler(file_handler)
        return logger


# ════════════════════════════════════════════════════════════════════════════
# GLOBAL LOGGING INIT (MAIN EXECUTION ENTRY POINT)
# ════════════════════════════════════════════════════════════════════════════
def initialize_global_logging() -> str:
    """
    Used when `Zadeian-RHEA_Sentinel.py` is launched standalone.
    Creates a unique interpreter log and sets base logging level.

    Returns:
        Path to the global interpreter log file.
    """
    global _GLOBAL_LOG_FILE, _GLOBAL_SESSION_ID

    os.makedirs(LOGS_DIR, exist_ok=True)

    with _LOGGER_LOCK:
        if _GLOBAL_LOG_FILE is not None:
            return _GLOBAL_LOG_FILE

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        _GLOBAL_SESSION_ID = timestamp
        _GLOBAL_LOG_FILE = os.path.join(LOGS_DIR, f"interpreter_{timestamp}.log")

        _maybe_suppress_guard(_GLOBAL_LOG_FILE)

        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)

        # Avoid duplicate root file handlers to same file
        already_present = False
        for h in root_logger.handlers:
            if isinstance(h, logging.FileHandler):
                try:
                    if os.path.abspath(h.baseFilename) == os.path.abspath(_GLOBAL_LOG_FILE):
                        already_present = True
                        break
                except Exception:
                    continue

        if not already_present:
            file_handler = logging.FileHandler(_GLOBAL_LOG_FILE, encoding="utf-8")
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(
                logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
            )
            root_logger.addHandler(file_handler)

        print(f"[INIT] Global logging initialized: {_GLOBAL_LOG_FILE}")
        logging.info("🌐 Global logging initialized by initialize_global_logging().")

        return _GLOBAL_LOG_FILE


# ════════════════════════════════════════════════════════════════════════════
# THREAT EVENT LOGGING
# ════════════════════════════════════════════════════════════════════════════
def append_threat_event(event: dict) -> None:
    """
    Appends a structured threat event to both:
      • a human-readable logger
      • a machine-readable .jsonl stream
    """
    try:
        event_serializable = make_json_serializable(event)
        os.makedirs(os.path.dirname(THREAT_EVENT_LOG), exist_ok=True)

        # Human-readable channel
        logger = setup_logger("threat_event", os.path.dirname(THREAT_EVENT_LOG))
        logger.info(f"ThreatEvent: {event_serializable}")

        # Machine-readable channel
        with _THREAT_LOCK:
            _maybe_suppress_guard(THREAT_EVENT_LOG)

            with open(THREAT_EVENT_LOG, "a", encoding="utf-8") as f:
                json.dump(event_serializable, f, ensure_ascii=False)
                f.write("\n")
                f.flush()
                os.fsync(f.fileno())

    except Exception as e:
        try:
            from rhea_ucm.utils.core.moniker_signatures import glyph_log
            glyph_log("anomaly", f"Failed to append threat event: {e}", glyph="☣")
        except Exception:
            print(f"[ERROR] Failed to append threat event: {e}")


# ════════════════════════════════════════════════════════════════════════════
# SERIALIZATION
# ════════════════════════════════════════════════════════════════════════════
def make_json_serializable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: make_json_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [make_json_serializable(v) for v in obj]
    elif isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    elif isinstance(obj, (np.integer, int)):
        return int(obj)
    elif isinstance(obj, (np.floating, float)):
        return float(obj)
    elif isinstance(obj, datetime):
        return obj.isoformat()
    else:
        return obj