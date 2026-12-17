# ╔══════════════════════════════════════════════════════════════════════════════════════
# ⌬ ZADEIAN-RHEA Sentinel v5.2 · Recursive Memory Vector Engine (SOVEREIGN)
# ⌬ File: /rhea_ucm/utils/core/recursive_memory.py
# ⌬ Tier: Sovereign · Glyphset: ♻🧠ΔΦ⸸
# ⌬ Description:
#     Hierarchical Recursive Memory Adaptation + Trust/Energy Reinforcement +
#     Full Trust Propagation Spine Integration + External Collapse Awareness
# ═══════════════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import os
import sys
import time
import math
import uuid
import threading
from collections import deque
from typing import Any, Dict, List, Tuple

import numpy as np

from rhea_ucm.utils.entropy_analysis import EntropyAnalyzer
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.core.trust_propagation import (
    publish_trust_frame,
    trust_bus,
    TrustStateFrame,
)

# Handle frozen paths
if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


# ──────────────────────────────────────────────────────────────────────────────
# Compatibility helpers
# ──────────────────────────────────────────────────────────────────────────────
def estimate_entropy(values: List[float]) -> float:
    if not values:
        return 0.0

    arr = np.asarray(values, dtype=np.float64)

    if np.allclose(arr, arr[0]):
        return 0.0

    try:
        bins = min(32, max(4, int(np.sqrt(len(arr)))))
        hist, _ = np.histogram(arr, bins=bins)
        probs = hist[hist > 0] / float(hist.sum())
        return float(-np.sum(probs * np.log2(probs)))
    except Exception:
        return 0.0


def analyze_pattern_stability(values: List[float]) -> float:
    if len(values) < 2:
        return 1.0 if values else 0.0

    arr = np.asarray(values, dtype=np.float64)

    try:
        std = float(np.std(arr))
        diffs = np.diff(arr)
        diff_std = float(np.std(diffs)) if len(diffs) > 0 else 0.0

        score = 1.0 - min(1.0, 0.65 * std + 0.35 * diff_std)
        return float(max(0.0, min(1.0, score)))
    except Exception:
        return 0.0


# ──────────────────────────────────────────────────────────────────────────────
# Recursive Memory
# ──────────────────────────────────────────────────────────────────────────────
class RecursiveMemory:
    def __init__(self, maxlen: int = 512, *, entity_id: str = "recursive_memory", coupled_entities=()):
        if maxlen < 1 or not entity_id:
            raise ValueError("invalid memory configuration")
        self.entity_id = entity_id
        self.coupled_entities = frozenset(coupled_entities)
        self.corrective_trace = deque(maxlen=maxlen)
        self._lock = threading.RLock()

        self.memory = deque(maxlen=maxlen)
        self.entropy_trace: List[float] = []
        self.trust_vector: List[float] = []
        self.pattern_trace: List[float] = []

        self.last_update_time = time.time()

        # Canonical entropy observer
        self.entropy_analyzer = EntropyAnalyzer(
            window=min(maxlen, 128),
            threshold_k=3.0
        )

        # Trust bus integration
        self._bus_name = "recursive_memory." + uuid.uuid4().hex
        self._external_trust: float = 0.5
        self._external_entropy: float = 0.0

        try:
            trust_bus.subscribe(self._bus_name, self._on_trust_frame)
            glyph_log("signal", "RecursiveMemory subscribed to trust bus", glyph="Ψ")
        except Exception as e:
            glyph_log("error", f"RecursiveMemory bus subscribe fail: {e}", glyph="☣")

    # ------------------------------------------------------------------
    # TRUST BUS INTAKE
    # ------------------------------------------------------------------
    def _on_trust_frame(self, frame: TrustStateFrame) -> None:
        try:
            if frame.source.startswith("recursive_memory") or frame.entity_id not in ({self.entity_id} | self.coupled_entities):
                return

            with self._lock:
                self._external_trust = float(frame.trust)
                self._external_entropy = float(frame.entropy)

                # External collapse → inject defensive damping
                if frame.trust < 0.25 or frame.glyph == "☣":
                    if len(self.memory) > 0:
                        damped = self.memory[-1] * 0.85
                        self.corrective_trace.append(damped)

                        glyph_log(
                            "adaptive",
                            f"External collapse dampening applied: {damped:.5f}",
                            glyph="☣",
                        )

        except Exception as e:
            glyph_log("error", f"RecursiveMemory intake failure: {e}", glyph="☣")

    # ------------------------------------------------------------------
    # INTERNAL PUBLISH
    # ------------------------------------------------------------------
    def _publish(
        self,
        source: str,
        trust: float,
        entropy: float,
        delta: float,
        phi: float,
        psi: float,
        fingerprint: float,
        glyph: str,
        metadata: Dict[str, Any],
    ):
        try:
            publish_trust_frame(
                source=source,
                entity_id=self.entity_id,
                trust=trust,
                entropy=entropy,
                delta=delta,
                phi=phi,
                psi=psi,
                fingerprint=fingerprint,
                glyph=glyph,
                metadata=metadata,
            )
        except Exception as e:
            glyph_log("error", f"RecursiveMemory publish failure: {e}", glyph="☣")

    # ------------------------------------------------------------------
    # STORE
    # ------------------------------------------------------------------
    def store(self, signal: float) -> Tuple[float, float]:
        try:
            signal = float(signal)
            if not math.isfinite(signal):
                raise ValueError("nonfinite signal")
        except Exception:
            glyph_log("mem_store_fail", f"Invalid signal: {signal!r}", glyph="⸸")
            return 0.0, 0.0

        with self._lock:
            self.memory.append(signal)

            entropy = estimate_entropy(list(self.memory))
            self.entropy_trace.append(entropy)
            del self.entropy_trace[:-self.memory.maxlen]

            entropy_state = self.entropy_analyzer.update(entropy)

            trust = self._calculate_trust(entropy)
            self.trust_vector.append(trust)
            del self.trust_vector[:-self.memory.maxlen]

            self.last_update_time = time.time()

            delta = (
                self.entropy_analyzer.get_slope_trend()[-1]
                if self.entropy_analyzer.get_slope_trend()
                else 0.0
            )

            glyph = "♻" if trust > 0.5 else "Δ" if trust > 0.3 else "☣"

            glyph_log(
                "mem_store",
                f"Ψ:{signal:.5f} ε:{entropy:.4f} T:{trust:.3f}",
                glyph=glyph,
            )

            # Publish to trust spine
            self._publish(
                source="recursive_memory.store",
                trust=trust,
                entropy=entropy,
                delta=delta,
                phi=signal,
                psi=signal,
                fingerprint=0.0,
                glyph=glyph,
                metadata={
                    "alert": entropy_state.get("alert", False),
                },
            )

            return entropy, trust

    # ------------------------------------------------------------------
    # TRUST SYNTHESIS
    # ------------------------------------------------------------------
    def _calculate_trust(self, entropy: float) -> float:
        if entropy > 4.0:
            return float(max(0.1, 5.0 - entropy))
        elif entropy < 2.5:
            return float(max(0.1, entropy / 2.5))
        else:
            return float(1.0 - abs(3.25 - entropy) / 1.75)

    # ------------------------------------------------------------------
    # RECURSIVE UPDATE
    # ------------------------------------------------------------------
    def recursive_update(self) -> Tuple[float, float]:
        with self._lock:
            mem_list = list(self.memory)

            pattern_score = analyze_pattern_stability(mem_list)
            self.pattern_trace.append(pattern_score)
            del self.pattern_trace[:-self.memory.maxlen]

            avg_trust = (
                float(np.mean(self.trust_vector[-10:]))
                if self.trust_vector else 0.0
            )

            # Blend with external system trust
            blended_trust = 0.7 * avg_trust + 0.3 * self._external_trust

            glyph = "✫" if blended_trust > 0.7 else "Δ" if blended_trust > 0.4 else "☣"

            glyph_log(
                "recurse",
                f"Pattern:{pattern_score:.4f} T:{blended_trust:.4f}",
                glyph=glyph,
            )

            self._publish(
                source="recursive_memory.recursive_update",
                trust=blended_trust,
                entropy=self.entropy_analyzer.get_state_vector().get("mean", 0.0),
                delta=self.entropy_analyzer.get_state_vector().get("volatility", 0.0),
                phi=pattern_score,
                psi=self.memory[-1] if self.memory else 0.0,
                fingerprint=0.0,
                glyph=glyph,
                metadata={
                    "pattern_score": pattern_score,
                    "external_trust": self._external_trust,
                },
            )

            return pattern_score, blended_trust

    # ------------------------------------------------------------------
    # STATE ACCESS
    # ------------------------------------------------------------------
    def get_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "recent_signals": list(self.memory)[-10:],
                "entropy_vector": self.entropy_trace[-10:],
                "trust_vector": self.trust_vector[-10:],
                "pattern_vector": self.pattern_trace[-10:],
            }

    def get_full_state(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "recent_signals": list(self.memory),
                "entropy_vector": list(self.entropy_trace),
                "trust_vector": list(self.trust_vector),
                "pattern_vector": list(self.pattern_trace),
                "entropy_state": self.entropy_analyzer.get_state_vector(),
                "entropy_trend": self.entropy_analyzer.get_entropy_trend(),
                "slope_trend": self.entropy_analyzer.get_slope_trend(),
                "accel_trend": self.entropy_analyzer.get_accel_trend(),
                "external_trust": self._external_trust,
                "external_entropy": self._external_entropy,
                "last_update_time": self.last_update_time,
            }

    def get_recent_vector(self, n: int = 10) -> List[float]:
        return list(self.memory)[-n:]

    # ------------------------------------------------------------------
    # RESET
    # ------------------------------------------------------------------
    def reset(self) -> None:
        with self._lock:
            self.memory.clear()
            self.corrective_trace.clear()
            self.entropy_trace.clear()
            self.trust_vector.clear()
            self.pattern_trace.clear()

            self.entropy_analyzer = EntropyAnalyzer(
                window=min(self.memory.maxlen or 512, 128),
                threshold_k=3.0
            )

            self.last_update_time = time.time()

            glyph_log("reset", "Recursive memory reset", glyph="⸸")

    # ------------------------------------------------------------------
    # CLEANUP
    # ------------------------------------------------------------------
    def close(self) -> None:
        try:
            trust_bus.unsubscribe(self._bus_name)
        except Exception:
            pass


# ══════════[ Exported Instance ]══════════
recursive_memory = RecursiveMemory()