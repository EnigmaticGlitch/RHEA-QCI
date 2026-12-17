# -*- coding: utf-8 -*-
# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║  ⌬ ZADEIAN–RHEA Sentinel Sovereign Core                                     ║
# ║  ⌬ File: /rhea_ucm/utils/self_reflection.py                                 ║
# ║  ⌬ Tier: Sovereign · Glyphset: ♇ Ψ Δ Φ ⌬ ☣ ✫                               ║
# ║  ⌬ Description: Recursive Introspection + Trust Trajectory Monitor +        ║
# ║                 Encrypted Audit + Active Symbolic Feedback (HARDENED)       ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import os
import sys
import time
import json
import random
import threading
from collections import deque
from typing import Any, Dict, List, Optional

from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.core.quantum_memory_fabric import QuantumMemoryFabric

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


class SelfReflection:
    def __init__(self, engine: Any = None, maxlen: int = 250, shared_qmf: QuantumMemoryFabric | None = None):
        self.engine = engine

        # 🔥 USE SHARED FABRIC IF PROVIDED
        self.qmf = shared_qmf if shared_qmf else QuantumMemoryFabric()

        self.audit_log: deque[Dict[str, Any]] = deque(maxlen=maxlen)
        self._lock = threading.RLock()

        self.last_trust: Optional[float] = None

        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

        self._failure_count = 0

        glyph_log("phase_lock", "SelfReflection initialized", glyph="⌬")

    # --------------------------------------------------------------------------
    # ENGINE LINK
    # --------------------------------------------------------------------------
    def link_engine(self, engine: Any) -> None:
        self.engine = engine
        glyph_log("signal", "SelfReflection linked to adaptive engine", glyph="Ψ")

    # --------------------------------------------------------------------------
    # TRUST ACCESS
    # --------------------------------------------------------------------------
    def _get_trust_value(self) -> float:
        if self.engine is None:
            return 0.5

        try:
            if hasattr(self.engine, "get_trust_history"):
                hist = self.engine.get_trust_history()
                if hist:
                    return float(hist[-1])
        except Exception:
            pass

        try:
            if hasattr(self.engine, "current_trust"):
                return float(self.engine.current_trust)
        except Exception:
            pass

        try:
            if hasattr(self.engine, "history") and self.engine.history:
                return float(self.engine.history[-1])
        except Exception:
            pass

        return 0.5

    # --------------------------------------------------------------------------
    # GLYPH PREDICTION
    # --------------------------------------------------------------------------
    def _predictive_glyph(self, trust: float, delta: float) -> str:

        if trust < 0.35 and delta > 0.20:
            return "☣"

        if trust > 0.85 and delta < 0.05:
            return "✫"

        if len(self.audit_log) >= 2:
            t1 = trust
            t2 = float(self.audit_log[-1]["trust"])
            t3 = float(self.audit_log[-2]["trust"])

            velocity = t1 - t2
            acceleration = (t1 - t2) - (t2 - t3)

            if velocity < -0.05 and acceleration < 0.0:
                return "☣"

        if len(self.audit_log) >= 6:
            recent_trust = [float(s["trust"]) for s in list(self.audit_log)[-6:]]
            if min(recent_trust) < 0.30:
                return "☣"

        if delta > 0.12:
            return "Δ"

        return "ϕ"

    # --------------------------------------------------------------------------
    # FEEDBACK
    # --------------------------------------------------------------------------
    def _apply_symbolic_feedback(self, glyph: str, trust: float) -> None:
        if self.engine is None:
            return

        try:
            if hasattr(self.engine, "symbolic_feedback"):
                self.engine.symbolic_feedback(glyph, trust)
                glyph_log(
                    "feedback",
                    f"SelfReflection → glyph={glyph}, trust={trust:.4f}",
                    glyph=glyph,
                )
        except Exception as e:
            glyph_log("error", f"SelfReflection feedback failure: {e}", glyph="☣")

    # --------------------------------------------------------------------------
    # MAIN STEP
    # --------------------------------------------------------------------------
    def log_introspection(self, label: str = "AUTO") -> Optional[Dict[str, Any]]:

        if not self.engine:
            glyph_log("anomaly", "SelfReflection missing engine context", glyph="☣")
            return None

        try:
            trust = self._get_trust_value()
            delta = abs(trust - self.last_trust) if self.last_trust is not None else 0.0
            self.last_trust = trust

            packet = {
                "trust": round(trust, 6),
                "delta": round(delta, 6),
                "timestamp": time.time(),
                "label": label,
            }

            encoded = json.dumps(packet, sort_keys=True).encode("utf-8")

            sealed, ref_key = self.qmf.encrypt_in_use(encoded)

            if not sealed or not ref_key:
                raise RuntimeError("Encryption failed")

            restored = self.qmf.decrypt_in_use(ref_key)

            if not restored or restored != encoded:
                raise RuntimeError("Integrity failure")

            decoded = json.loads(restored.decode("utf-8"))

            glyph = self._predictive_glyph(decoded["trust"], decoded["delta"])

            with self._lock:
                snapshot = {
                    "timestamp": decoded["timestamp"],
                    "label": decoded["label"],
                    "trust": decoded["trust"],
                    "entropy_delta": decoded["delta"],
                    "glyph": glyph,
                }

                if len(self.audit_log) >= 2:
                    prev1 = float(self.audit_log[-1]["trust"])
                    prev2 = float(self.audit_log[-2]["trust"])
                    snapshot["velocity"] = decoded["trust"] - prev1
                    snapshot["acceleration"] = (decoded["trust"] - prev1) - (prev1 - prev2)
                else:
                    snapshot["velocity"] = 0.0
                    snapshot["acceleration"] = 0.0

                self.audit_log.append(snapshot)

            glyph_log(
                "introspect",
                f"[Ψ-Reflect] {label}: T={snapshot['trust']:.4f}, Δ={snapshot['entropy_delta']:.4f}",
                glyph=snapshot["glyph"],
            )

            self._failure_count = 0

            self._apply_symbolic_feedback(snapshot["glyph"], snapshot["trust"])

            return snapshot

        except Exception as e:
            self._failure_count += 1

            glyph_log("anomaly", f"SelfReflection failure: {e}", glyph="☣")

            # 🔥 HARD FAILURE ESCALATION
            if self._failure_count >= 3:
                glyph_log("reseal", "SelfReflection triggering reseal", glyph="☣")
                try:
                    self.qmf._force_reseal("reflection_failure")
                except Exception:
                    pass
                self._failure_count = 0

            return None

    # --------------------------------------------------------------------------
    # THREADING
    # --------------------------------------------------------------------------
    def start(self, interval: int = 20) -> None:
        if self._thread and self._thread.is_alive():
            return

        self._stop_event.clear()

        def loop() -> None:
            while not self._stop_event.is_set():
                self.log_introspection()

                # 🔥 JITTERED SLEEP
                sleep_time = interval + random.uniform(-0.15 * interval, 0.15 * interval)
                time.sleep(max(1.0, sleep_time))

        self._thread = threading.Thread(target=loop, daemon=True)
        self._thread.start()

        glyph_log("signal", "SelfReflection thread started", glyph="✫")

    def stop(self) -> None:
        self._stop_event.set()
        glyph_log("trust_loss", "SelfReflection thread stop requested", glyph="☣")

    # --------------------------------------------------------------------------
    # UTILITIES
    # --------------------------------------------------------------------------
    def export_audit_log(self) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self.audit_log)

    def dump_json(self, path: str = "self_reflection_audit.json") -> None:
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.export_audit_log(), f, indent=2)
            glyph_log("signal", f"SelfReflection exported → {path}", glyph="Ψ")
        except Exception as e:
            glyph_log("error", f"SelfReflection export failed: {e}", glyph="☣")

    def get_recent_memory(self, n: int = 12) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self.audit_log)[-n:]

    def get_symbolic_trace(self, n: int = 12) -> List[str]:
        return [s["glyph"] for s in self.get_recent_memory(n)]

    def get_recent_trust_vector(self, n: int = 12) -> List[float]:
        return [float(s["trust"]) for s in self.get_recent_memory(n)]