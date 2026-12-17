# ╔══════════════════════════════════════════════════════════════════════════════╗
# ⌬ ZADEIAN-RHEA Sentinel v5.0 — System Relativity Benchmark                    ⌬
# ⌬ File: /rhea_ucm/utils/core/system_relativity.py                             ⌬
# ⌬ Benchmarks runtime “physics constants” for adaptive system calibration      ⌬
# ╚══════════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import json
import multiprocessing
import os
import platform
import sys
import tempfile
import threading
import time
from datetime import datetime
from typing import Any, Dict, Tuple

import numpy as np
import psutil

try:
    import torch  # type: ignore
    TORCH_AVAILABLE = True
except Exception:
    torch = None
    TORCH_AVAILABLE = False


if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

LOGS_DIR = os.path.join(BASE_DIR, "logs")

_CACHE_LOCK = threading.RLock()
_CACHED_CONSTANTS: Dict[str, Any] | None = None
_CACHED_PATH: str | None = None


# ──────────────────────────────────────────────────────────────────────────────
# Internal helpers
# ──────────────────────────────────────────────────────────────────────────────
def _ensure_logs_dir() -> None:
    os.makedirs(LOGS_DIR, exist_ok=True)


def _atomic_json_write(path: str, payload: Dict[str, Any]) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    fd, tmp_path = tempfile.mkstemp(
        prefix=".tmp_system_constants_",
        suffix=".json",
        dir=parent or None,
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    finally:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass


def detect_avx2() -> bool:
    try:
        from numpy._core._multiarray_umath import __cpu_features__  # type: ignore
        return bool(__cpu_features__.get("AVX2", False))
    except Exception:
        return False


def detect_cuda() -> bool:
    try:
        return bool(TORCH_AVAILABLE and torch is not None and torch.cuda.is_available())
    except Exception:
        return False


def get_cuda_device_name() -> str:
    try:
        if detect_cuda():
            return str(torch.cuda.get_device_name(0))
    except Exception:
        pass
    return ""


def _find_latest_constants_file() -> str | None:
    _ensure_logs_dir()
    files = [
        f for f in os.listdir(LOGS_DIR)
        if f.startswith("system_constants_") and f.endswith(".json")
    ]
    if not files:
        return None
    files.sort(reverse=True)
    return os.path.join(LOGS_DIR, files[0])


# ──────────────────────────────────────────────────────────────────────────────
# Public benchmarks
# ──────────────────────────────────────────────────────────────────────────────
def benchmark_speed_of_light(sample_size: int = 10_000_000) -> float:
    """
    Approximate vectorized memory/compute throughput in elements per second.
    """
    arr = np.zeros(sample_size, dtype=np.float64)
    t0 = time.perf_counter()
    arr += 1.0
    t1 = time.perf_counter()
    elapsed = max(t1 - t0, 1e-8)
    return float(sample_size / elapsed)


def benchmark_gravitational_constant(byte_count: int = 10_000_000) -> float:
    """
    Approximate write-latency proxy as inverse IO speed.

    Kept under the original naming convention for compatibility.
    Lower values indicate faster write throughput.
    """
    _ensure_logs_dir()
    temp_file = os.path.join(LOGS_DIR, "bench_grav.tmp")
    try:
        payload = b"0" * byte_count
        t0 = time.perf_counter()
        with open(temp_file, "wb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        t1 = time.perf_counter()
        io_speed = byte_count / max(t1 - t0, 1e-8)
        return float(1.0 / io_speed) if io_speed > 0 else float("inf")
    finally:
        try:
            os.remove(temp_file)
        except Exception:
            pass


def benchmark_event_horizon(
    max_iter: int = 50_000,
    time_budget_s: float = 0.20,
) -> Tuple[int, bool]:
    """
    Measures loop-depth budget within a fixed time envelope.

    Returns:
        (count, capped)

    count:
        number of iterations completed before time budget expiry or cap
    capped:
        True if max_iter was reached before the time budget expired

    This replaces the old recursion-based probe with an iterative scan to avoid
    artificial recursion fragility.
    """
    t0 = time.perf_counter()
    depth = 0
    capped = True

    for i in range(1, max_iter + 1):
        depth = i
        if (time.perf_counter() - t0) > time_budget_s:
            capped = False
            break

    return int(depth), bool(capped)


# ──────────────────────────────────────────────────────────────────────────────
# Constants gathering
# ──────────────────────────────────────────────────────────────────────────────
def gather_system_constants() -> Dict[str, Any]:
    vm = psutil.virtual_memory()
    eh_count, eh_capped = benchmark_event_horizon()

    constants = {
        "timestamp": datetime.now().isoformat(),
        "platform": platform.platform(),
        "platform_system": platform.system(),
        "platform_release": platform.release(),
        "platform_version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": sys.version.split()[0],
        "numpy_version": np.__version__,
        "cpu_cores": int(multiprocessing.cpu_count()),
        "ram_gb": round(vm.total / 1e9, 2),
        "ram_available_gb": round(vm.available / 1e9, 2),
        "avx2_available": bool(detect_avx2()),
        "torch_available": bool(TORCH_AVAILABLE),
        "cuda_available": bool(detect_cuda()),
        "cuda_device_name": get_cuda_device_name(),
        "speed_of_light": benchmark_speed_of_light(),
        "gravitational_constant": benchmark_gravitational_constant(),

        # Compatibility field retained
        "event_horizon": eh_count,

        # New explicit metadata so the cap is not mistaken for a measurement
        "event_horizon_capped": eh_capped,
        "event_horizon_time_budget_s": float(0.20),
        "event_horizon_max_iter": int(50_000),
        "event_horizon_ratio": float(eh_count / 50_000.0),
    }
    return constants


def log_system_constants() -> Dict[str, Any]:
    """
    Benchmarks the current system and writes a timestamped JSON snapshot.
    """
    global _CACHED_CONSTANTS, _CACHED_PATH

    _ensure_logs_dir()
    metrics = gather_system_constants()
    fname = f"system_constants_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    fpath = os.path.join(LOGS_DIR, fname)

    _atomic_json_write(fpath, metrics)

    with _CACHE_LOCK:
        _CACHED_CONSTANTS = metrics
        _CACHED_PATH = fpath

    print(f"[SYSTEM-RELATIVITY] Logged system constants to {fpath}")
    return metrics


def get_latest_system_constants(force_refresh: bool = False) -> Dict[str, Any]:
    """
    Returns the latest system constants as a dict.
    If no constants file is found, runs a benchmark.

    Args:
        force_refresh: if True, run a fresh benchmark and overwrite cache.
    """
    global _CACHED_CONSTANTS, _CACHED_PATH

    with _CACHE_LOCK:
        if not force_refresh and _CACHED_CONSTANTS is not None:
            return dict(_CACHED_CONSTANTS)

    latest_path = None if force_refresh else _find_latest_constants_file()

    if latest_path:
        try:
            with open(latest_path, "r", encoding="utf-8") as f:
                payload = json.load(f)

            with _CACHE_LOCK:
                _CACHED_CONSTANTS = payload
                _CACHED_PATH = latest_path

            return dict(payload)
        except Exception:
            pass

    return log_system_constants()


# Optional: run automatically if main
if __name__ == "__main__":
    log_system_constants()