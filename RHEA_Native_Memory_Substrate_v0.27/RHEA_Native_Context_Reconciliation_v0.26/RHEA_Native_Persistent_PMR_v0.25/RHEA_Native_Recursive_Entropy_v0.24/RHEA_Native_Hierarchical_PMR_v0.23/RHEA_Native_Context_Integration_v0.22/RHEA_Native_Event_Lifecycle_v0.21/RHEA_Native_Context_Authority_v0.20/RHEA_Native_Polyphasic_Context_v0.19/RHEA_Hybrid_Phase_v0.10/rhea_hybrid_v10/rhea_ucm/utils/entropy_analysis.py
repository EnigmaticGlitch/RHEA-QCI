# ╔══════════════════════════════════════════════════════════════════════════════════════
# ⌬ ZADEIAN-RHEA Sentinel v5.0 · Entropy Analysis & Trend Mapping (Rebuilt)
# ⌬ File: entropy_analysis.py
# ⌬ Tier: Sovereign · Glyphset: Δ🧠Φ📉
# ⌬ Description: Stable entropy observer with Λ-compatible volatility + trend analysis
# ═══════════════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import os
import sys
import time
import math
import logging
from collections import deque
from typing import List, Optional, Dict

import numpy as np

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


# ════════════════════════════════════════════════════════════════════════════
# ENTROPY ANALYZER (Observer — NOT controller)
# ════════════════════════════════════════════════════════════════════════════
class EntropyAnalyzer:
    def __init__(self, window: int = 100, threshold_k: float = 3.0):
        self.window_size = int(window)

        # Core buffers
        self.entropy_window = deque(maxlen=window)
        self.slope_window = deque(maxlen=window)
        self.accel_window = deque(maxlen=window)

        # Adaptive threshold config
        self.threshold_k = float(threshold_k)

        # Dynamic thresholds (derived, not static)
        self.spike_threshold = 0.20
        self.drop_threshold = 0.15

        # State memory
        self.last_entropy: Optional[float] = None
        self.last_slope: Optional[float] = None

        # History
        self.log = deque(maxlen=max(1, window * 10))
        self.adaptive_thresh_history = deque(maxlen=window)
        self.alert_history = deque(maxlen=window)

        # Cached stats (avoid recompute storms)
        self._cached_std = 0.0
        self._cached_mean = 0.0

    # ════════════════════════════════════════════════════════════════════════
    # CORE UPDATE
    # ════════════════════════════════════════════════════════════════════════
    def update(self, entropy_value: float) -> Dict:
        """
        Primary update loop.

        Returns a structured signal snapshot for upstream modules.
        """
        timestamp = time.time()
        if not math.isfinite(entropy_value):
            raise ValueError("Entropy must be finite")
        prior = tuple(self.entropy_window)
        self.entropy_window.append(entropy_value)

        slope = None
        accel = None

        # --- SLOPE ---
        if len(self.entropy_window) >= 2:
            slope = self.entropy_window[-1] - self.entropy_window[-2]
            self.slope_window.append(slope)

        # --- ACCELERATION ---
        if len(self.entropy_window) >= 3:
            accel = (
                self.entropy_window[-1]
                - 2 * self.entropy_window[-2]
                + self.entropy_window[-3]
            )
            self.accel_window.append(accel)

        # --- BASIC EVENT DETECTION ---
        event = None
        if self.last_entropy is not None:
            delta = entropy_value - self.last_entropy

            if delta >= self.spike_threshold:
                event = "spike"
                logging.info(f"[Δ] Spike detected: +{delta:.4f}")

            elif delta <= -self.drop_threshold:
                event = "drop"
                logging.warning(f"[Δ] Drop detected: {delta:.4f}")

        self.last_entropy = entropy_value

        # --- ADAPTIVE THRESHOLD ---
        adaptive_thresh = None
        alert = False

        if len(prior) >= self.window_size:
            arr = np.array(prior)

            self._cached_mean = float(arr.mean())
            self._cached_std = float(arr.std())

            adaptive_thresh = self._cached_mean - self.threshold_k * self._cached_std
            self.adaptive_thresh_history.append(adaptive_thresh)

            upper_threshold = self._cached_mean + self.threshold_k * self._cached_std
            alert = entropy_value < adaptive_thresh - 1e-12 or entropy_value > upper_threshold + 1e-12
            self.alert_history.append(alert)

            if alert:
                logging.warning(
                    f"[Δ] ALERT: {entropy_value:.4f} outside [{adaptive_thresh:.4f}, {upper_threshold:.4f}]"
                )

        # --- ANOMALY FLAGS ---
        slope_anomaly = slope is not None and abs(slope) > self.spike_threshold
        accel_anomaly = accel is not None and abs(accel) > self.spike_threshold

        # --- LOGGING (lightweight) ---
        if event or alert or slope_anomaly or accel_anomaly:
            self.log.append(
                (
                    timestamp,
                    event,
                    entropy_value,
                    slope,
                    accel,
                    adaptive_thresh,
                )
            )

        self.last_slope = slope

        # --- RETURN SNAPSHOT ---
        return {
            "entropy": entropy_value,
            "slope": slope,
            "accel": accel,
            "event": event,
            "alert": alert,
            "adaptive_threshold": adaptive_thresh,
        }

    # ════════════════════════════════════════════════════════════════════════
    # Λ COMPATIBILITY — VOLATILITY
    # ════════════════════════════════════════════════════════════════════════
    def get_volatility(self) -> float:
        """
        Λ-compatible volatility (σ of entropy field).
        """
        if len(self.entropy_window) < 2:
            return 0.0
        return self._cached_std or float(np.std(self.entropy_window))

    # ════════════════════════════════════════════════════════════════════════
    # TREND ACCESSORS
    # ════════════════════════════════════════════════════════════════════════
    def get_entropy_trend(self) -> List[float]:
        return list(self.entropy_window)

    def get_slope_trend(self) -> List[float]:
        return list(self.slope_window)

    def get_accel_trend(self) -> List[float]:
        return list(self.accel_window)

    def get_adaptive_thresh_trend(self) -> List[float]:
        return list(self.adaptive_thresh_history)

    def get_alert_trend(self) -> List[bool]:
        return list(self.alert_history)

    def get_log(self):
        return list(self.log)

    # ════════════════════════════════════════════════════════════════════════
    # STATISTICS
    # ════════════════════════════════════════════════════════════════════════
    def get_moving_average(self) -> float:
        if not self.entropy_window:
            return 0.0
        return float(sum(self.entropy_window) / len(self.entropy_window))

    def get_entropy_score(self) -> float:
        """
        Stability score (0–1)
        Penalizes:
            - entropy variance
            - slope volatility (fast oscillations)
        """
        if not self.entropy_window:
            return 0.0

        std_dev = self.get_volatility()
        slope_vol = (
            float(np.std(self.slope_window)) if self.slope_window else 0.0
        )

        base_score = max(0.0, 1.0 - std_dev)
        swing_penalty = min(0.5, slope_vol)

        return max(0.0, base_score - swing_penalty)

    # ════════════════════════════════════════════════════════════════════════
    # EXTRA — FIELD STATE (useful for future modules)
    # ════════════════════════════════════════════════════════════════════════
    def get_state_vector(self) -> Dict:
        return {
            "mean": self._cached_mean,
            "std": self._cached_std,
            "volatility": self.get_volatility(),
            "score": self.get_entropy_score(),
        }