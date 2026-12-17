# -*- coding: utf-8 -*-
# ╔══════════════════════════════════════════════════════════════════════════╗
# ║ ® 2025 Paul M. Roe / EnigmaticGlitch — All Rights Reserved.             ║
# ║ ⌬ ZADEIAN-RHEA Sentinel Iteration_2                                     ║
# ║ ⌬ File: /rhea_ucm/utils/core/moniker_signatures.py                      ║
# ║ ⌬ Tier: Sovereign · Glyphset: ♇🧙‍♂️♏ · Patent: US 63/796,404            ║
# ║ ⌬ Description: Symbolic Moniker Core · Glyph Logging Engine             ║
# ╚══════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import logging
import os
import sys
import threading
from datetime import datetime
from typing import Any, Optional

try:
    from rich.console import Console
    from rich.text import Text
    RICH_AVAILABLE = True
except Exception:
    Console = None
    Text = None
    RICH_AVAILABLE = False

if getattr(sys, "frozen", False):
    # In packaged mode, use executable directory so logs persist properly.
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

LOGS_DIR = os.path.join(BASE_DIR, "logs")
LOG_PATH = os.path.join(LOGS_DIR, "interpreter.log")
os.makedirs(LOGS_DIR, exist_ok=True)

# ════════════════════════════════════════════════════════════════════════
# GLYPHSET — Symbol Definitions for Entropy, Trust, and Recursive States
# ════════════════════════════════════════════════════════════════════════

GLYPHSET = {
    "entropy": "Δ",
    "trust_gain": "⚖",
    "trust_loss": "⸸",
    "anomaly": "☣",
    "signal": "Ψ",
    "emergent": "🧠",
    "phase_lock": "♇",
    "regulation": "⟳",
    "adaptive": "♻",
    "recursive": "⌬",
    "bayesian": "⧊",
    "pluto_lock": "♇🜨",
    "fatal": "💥",
    "termination": "☯",
    "injection": "🦢",
    "introspect": "✫",
    "wipe": "⭸",
    "init": "Ψ",
    "error": "☣",
    "debug": "🔍",
    "memory": "🧠",
    "feedback": "⌬",
    "predict": "Φ",
    "gradient": "Δ",
    "rekey": "♻",
    "reseal": "☣",
    "flush": "♻",
    "guard": "🧠",
    "guard_alert": "⚖",
    "symbolic": "♇",
    "start": "▶",
    "stop": "⸸",
    "trust_estimate": "Φ",
    "trust_drop": "⸸",
    "cuda_init": "⚡",
    "cuda_init_fail": "☣",
    "gui_launch": "🖥",
    "gui_error": "☣",
    "shutdown": "☯",
    "shutdown_fail": "☣",
    "runtime": "⏳",
}

# ════════════════════════════════════════════════════════════════════════
# GLOBAL LOGGER INITIALIZATION
# ════════════════════════════════════════════════════════════════════════

_LOG_LOCK = threading.RLock()
_CONSOLE = Console() if RICH_AVAILABLE else None

global_logger = logging.getLogger("interpreter")
global_logger.setLevel(logging.INFO)
global_logger.propagate = False


def _ensure_file_handler() -> None:
    """
    Ensure exactly one file handler is attached to the interpreter logger
    for the resolved LOG_PATH.
    """
    with _LOG_LOCK:
        target = os.path.abspath(LOG_PATH)

        for h in global_logger.handlers:
            if isinstance(h, logging.FileHandler):
                try:
                    if os.path.abspath(h.baseFilename) == target:
                        return
                except Exception:
                    continue

        fh = logging.FileHandler(target, encoding="utf-8")
        formatter = logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S")
        fh.setFormatter(formatter)
        fh.setLevel(logging.INFO)
        global_logger.addHandler(fh)


_ensure_file_handler()

# ════════════════════════════════════════════════════════════════════════
# ZVLP COLOR MAP
# ════════════════════════════════════════════════════════════════════════

COLOR_MAP = {
    "entropy": "#00ffff",
    "signal": "#00ffff",
    "init": "#00ffff",
    "adaptive": "#00ffff",
    "introspect": "#00ffff",
    "recursive": "#00ffff",
    "regulation": "#00ffff",
    "emergent": "#00ffff",
    "phase_lock": "#00ff00",
    "trust_gain": "#33FF99",
    "trust_loss": "purple",
    "fatal": "#ff0033",
    "anomaly": "#ff6600",
    "error": "red",
    "bayesian": "#FFD700",
    "injection": "#66ccff",
    "termination": "#9999ff",
    "wipe": "#aaaaaa",
    "pluto_lock": "#cc66ff",
    "debug": "#aaaaaa",
    "memory": "#66ccff",
    "feedback": "#00ffff",
    "predict": "#FFD700",
    "gradient": "#00ffff",
    "rekey": "#33FF99",
    "reseal": "#ff3300",
    "flush": "#66ccff",
    "guard": "#66ccff",
    "guard_alert": "#ffcc00",
    "symbolic": "#cc66ff",
    "start": "#33FF99",
    "stop": "#9999ff",
    "trust_estimate": "#FFD700",
    "trust_drop": "purple",
    "cuda_init": "#33FF99",
    "cuda_init_fail": "#ff0033",
    "gui_launch": "#66ccff",
    "gui_error": "#ff3300",
    "shutdown": "#9999ff",
    "shutdown_fail": "#ff0033",
    "runtime": "#FFD700",
}

# ════════════════════════════════════════════════════════════════════════
# INTERNAL HELPERS
# ════════════════════════════════════════════════════════════════════════

def _coerce_message(message: Any) -> str:
    """
    Stringify message robustly without creating secondary failures.
    """
    from json import dumps as _json_dumps

    if isinstance(message, (dict, list, tuple)):
        try:
            return _json_dumps(message, default=str, ensure_ascii=False)
        except Exception:
            try:
                return str(message)
            except Exception:
                return repr(message)

    if isinstance(message, bool):
        return str(message)

    try:
        return str(message)
    except Exception:
        return repr(message)


def _resolve_symbol(event_type: str, glyph: Optional[str]) -> str:
    if glyph:
        return glyph
    return GLYPHSET.get(event_type, "?")


def _resolve_color(event_type: str, color: Optional[str]) -> str:
    if color:
        return color
    return COLOR_MAP.get(event_type.lower(), "#00ffff")


# ════════════════════════════════════════════════════════════════════════
# LOGGING WRAPPER — Glyph-Based Logger
# ════════════════════════════════════════════════════════════════════════

def glyph_log(
    event_type: str,
    message: Any,
    glyph: str = None,
    phase: str = "",
    color: str = None,
) -> None:
    """Log with symbolic prefix and glyph to console and file, styled per ZVLP standard.
    Handles any type of 'message', including dict, bool, or custom objects.
    """
    with _LOG_LOCK:
        _ensure_file_handler()

        symbol = _resolve_symbol(event_type, glyph)
        timestamp = datetime.now().strftime("%H:%M:%S")
        msg_str = _coerce_message(message)

        full_message = f"{timestamp} :: [{symbol}] ({event_type.upper()}) {msg_str} {phase}".strip()
        resolved_color = _resolve_color(event_type, color)

        # Styled terminal output
        try:
            if RICH_AVAILABLE and _CONSOLE is not None and Text is not None:
                styled = Text(full_message, style=resolved_color)
                _CONSOLE.print(styled)
            else:
                print(full_message)
        except Exception:
            try:
                print(full_message)
            except Exception:
                pass

        # File logging
        try:
            global_logger.info(f"[{symbol}] ({event_type.upper()}) {msg_str}")
        except Exception as e:
            try:
                print(f"[✖ LOGGING ERROR] Failed to log entry: {e} | {repr(msg_str)}", file=sys.stderr)
            except Exception:
                pass


# ════════════════════════════════════════════════════════════════════════
# LOGGER CONTROL UTILITIES
# ════════════════════════════════════════════════════════════════════════

def get_log_path() -> str:
    return LOG_PATH


def get_logs_dir() -> str:
    return LOGS_DIR


def reset_moniker_logger() -> None:
    """
    Detach and rebuild handlers for the interpreter logger.
    Useful in rare runtime recovery scenarios.
    """
    with _LOG_LOCK:
        handlers = list(global_logger.handlers)
        for h in handlers:
            try:
                h.flush()
            except Exception:
                pass
            try:
                h.close()
            except Exception:
                pass
            try:
                global_logger.removeHandler(h)
            except Exception:
                pass

        _ensure_file_handler()


# ════════════════════════════════════════════════════════════════════════
# SIGNATURE BLOCK — Footer Moniker
# ════════════════════════════════════════════════════════════════════════

def get_footer():
    return (
        "\n"
        "█████████® 2025 PAUL M. ROE / ENIGMATICGLITCH ███████████████████████████\n"
        "█ LICENSED TIER: ZADEIAN-SOVEREIGN | PAT. PEND. #63/796,404               █\n"
        "█ SYMBOLIC INTERFACE ACTIVE | SFI · RUM · PMR · UWC · ADO               █\n"
        "█ ♇🧙‍♂️♏ Trust is not given. It is oscillated into being.               █\n"
        "▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀\n"
    )


# ════════════════════════════════════════════════════════════════════════
# SELF-TEST
# ════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    glyph_log("entropy", "Entropy spike detected at runtime", glyph="Δ", color="#ff00ff")
    glyph_log("phase_lock", "Phase-lock initialized successfully", glyph="♇", color="#00ff00")
    print(get_footer())