# -*- coding: utf-8 -*-
# ════════════════════════════════════════════════════════════════════════════════
# ⌞ ZADEIAN-RHEA Sentinel v5.2 · Memory Manager (Sovereign Hardened)
# ⌞ File: /rhea_ucm/utils/memory_manager.py
# ⌞ Tier: Sovereign · Glyphset: ♻ 🧠 Δ Φ ⬸ ☣ ✫
# ⌞ Description:
#     Secure entropy-aware memory core with:
#       • Adaptive buffering
#       • Entropy + gradient tracking
#       • Predictive reseal triggers
#       • Symbolic feedback integration
#       • Encryption-bound integrity enforcement
#       • Legacy API compatibility preserved
#       • Thread-safe hardened state handling
#       • In-use ciphertext reference retention
#       • Trust propagation publishing + intake
#       • Cross-module trust spine participation
# ════════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import os
import sys
import math
import time
import random
import hashlib
import threading
from collections import deque
from typing import Any, Dict, List, Optional

from rhea_ucm.utils.core.quantum_memory_fabric import QuantumMemoryFabric
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.symbolic_memory_cache import SymbolicMemoryCache
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants
from rhea_ucm.utils.core.trust_propagation import publish_trust_frame, trust_bus, TrustStateFrame

# Path handling
if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Adaptive system parameters
sys_constants = get_latest_system_constants()
ram_gb = sys_constants.get("ram_gb", 8)
cpu_cores = sys_constants.get("cpu_cores", 4)

ADAPTIVE_MAXLEN = min(4096, 1024 + int(128 * ram_gb) + 64 * cpu_cores)
ADAPTIVE_LOGLEN = min(400, 100 + int(16 * ram_gb))
ADAPTIVE_FLUSH_LIMIT = int(0.88 * ADAPTIVE_MAXLEN)

ADAPTIVE_ENTROPY_THRESHOLD = 0.002
ADAPTIVE_GRADIENT_THRESHOLD = 0.18

TRUST_BUS_COLLAPSE_THRESHOLD = 0.22
TRUST_BUS_RESEAL_COOLDOWN_S = 2.5


# ════════════════════════════════════════════════════════════════════════════════
# MEMORY BUFFER
# ════════════════════════════════════════════════════════════════════════════════
class MemoryBuffer:
    def __init__(self, maxlen: int = ADAPTIVE_MAXLEN):
        self.buffer = deque(maxlen=maxlen)
        self.entropy_vector: List[float] = []
        self.gradient_vector: List[float] = []
        self._lock = threading.RLock()

    # ----------------------------------------------------------------------
    # LEGACY + CANONICAL VECTOR INTERFACE
    # ----------------------------------------------------------------------
    def get_recent_vector(self, window: Optional[int] = None) -> List[float]:
        """
        Canonical vector retrieval for GUI + analytics.
        """
        with self._lock:
            data = list(self.buffer)
            if window is not None:
                return data[-window:]
            return data

    def get_entropy_vector(self) -> List[float]:
        with self._lock:
            return list(self.entropy_vector)

    def get_gradient_vector(self) -> List[float]:
        with self._lock:
            return list(self.gradient_vector)

    def get_state_vector(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "psi": list(self.buffer),
                "entropy": list(self.entropy_vector),
                "gradient": list(self.gradient_vector),
                "avg": self.average(),
                "latest_entropy": self.entropy(),
                "latest_gradient": self.gradient(),
                "count": len(self.buffer),
            }

    def append(self, value: float) -> None:
        with self._lock:
            if isinstance(value, bytes):
                try:
                    value = float(value.decode().strip())
                except Exception as e:
                    glyph_log("error", f"MemoryBuffer decode failure: {e}", glyph="☣")
                    return

            self.buffer.append(float(value))

            entropy = self._entropy()
            self.entropy_vector.append(entropy)

            if len(self.entropy_vector) > 1:
                grad = abs(self.entropy_vector[-1] - self.entropy_vector[-2])
                self.gradient_vector.append(grad)
                glyph_log("gradient", f"ε(t)={grad:.5f}", glyph="Δ")

            self._adaptive_flush_policy()

    def average(self) -> float:
        with self._lock:
            return sum(self.buffer) / len(self.buffer) if self.buffer else 0.0

    def _entropy(self) -> float:
        if not self.buffer:
            return 0.0

        data = list(self.buffer)
        probs = {}

        for v in data:
            probs[v] = probs.get(v, 0) + 1

        total = len(data)
        return -sum((c / total) * math.log2(c / total) for c in probs.values())

    def entropy(self) -> float:
        with self._lock:
            return self.entropy_vector[-1] if self.entropy_vector else 0.0

    def gradient(self) -> float:
        with self._lock:
            return self.gradient_vector[-1] if self.gradient_vector else 0.0

    # ----------------------------------------------------------------------
    # LEGACY API COMPATIBILITY
    # ----------------------------------------------------------------------
    def entropy_gradient(self) -> float:
        return self.gradient()

    def reset(self) -> None:
        with self._lock:
            self.buffer.clear()
            self.entropy_vector.clear()
            self.gradient_vector.clear()

    def _adaptive_flush_policy(self) -> None:
        if len(self.buffer) > ADAPTIVE_FLUSH_LIMIT:
            glyph_log(
                "flush",
                f"[MemoryBuffer] Adaptive flush warning: {len(self.buffer)}/{self.buffer.maxlen}",
                glyph="♻",
            )


# ════════════════════════════════════════════════════════════════════════════════
# ENTROPY TRACKER
# ════════════════════════════════════════════════════════════════════════════════
class EntropyTracker:
    def __init__(self, loglen: int = ADAPTIVE_LOGLEN):
        self.entropy_log = deque(maxlen=loglen)
        self.hash_log = deque(maxlen=loglen)
        self._lock = threading.RLock()

    def update(self, val: float) -> None:
        with self._lock:
            if val > 0:
                self.entropy_log.append(val)
                h = hashlib.sha256(str(val).encode()).hexdigest()
                self.hash_log.append(h)
                glyph_log("hash", f"EntropyHash {h[:8]}...", glyph="⛓")

    def current(self) -> float:
        with self._lock:
            return self.entropy_log[-1] if self.entropy_log else 0.0

    def get_entropy_log(self) -> List[float]:
        with self._lock:
            return list(self.entropy_log)

    def get_hash_log(self) -> List[str]:
        with self._lock:
            return list(self.hash_log)

    def reset(self) -> None:
        with self._lock:
            self.entropy_log.clear()
            self.hash_log.clear()


# ════════════════════════════════════════════════════════════════════════════════
# MEMORY MANAGER
# ════════════════════════════════════════════════════════════════════════════════
class MemoryManager:
    def __init__(self):
        self._lock = threading.RLock()

        self.buffer = MemoryBuffer()
        self.entropy = EntropyTracker()

        self.enclave = QuantumMemoryFabric(
            emergency_wipe_callback=self.emergency_wipe
        )

        self.symbolic_cache = SymbolicMemoryCache()

        self.benchmark_log: List[float] = []

        # State tracking for predictive reseal
        self.trust_history: List[float] = []

        # In-use encrypted reference tracking
        self.last_ref_key: Optional[bytes] = None
        self.last_cipher_digest: Optional[str] = None
        self.last_plain_value: Optional[float] = None

        self.ref_history = deque(maxlen=256)

        # Legacy-compatible thresholds / switches
        self.entropy_threshold = ADAPTIVE_ENTROPY_THRESHOLD
        self.gradient_threshold = ADAPTIVE_GRADIENT_THRESHOLD
        self.flush_limit = ADAPTIVE_FLUSH_LIMIT
        self.idle_fallback_enabled = True

        # Trust bus intake
        self._bus_subscription_name = "memory_manager"
        self._last_external_reseal_ts = 0.0

        try:
            trust_bus.subscribe(self._bus_subscription_name, self._on_trust_frame)
            glyph_log("signal", "MemoryManager subscribed to trust bus", glyph="Ψ")
        except Exception as e:
            glyph_log("error", f"MemoryManager trust bus subscribe failure: {e}", glyph="☣")

    # --------------------------------------------------------------------------
    # INTERNAL TRUST PROPAGATION HELPERS
    # --------------------------------------------------------------------------
    def _publish_memory_frame(
        self,
        source: str,
        trust: float,
        glyph: str,
        *,
        psi: float = 0.0,
        phi: float = 0.0,
        delta: Optional[float] = None,
        entropy: Optional[float] = None,
        fingerprint: float = 0.0,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        try:
            publish_trust_frame(
                source=source,
                entity_id="memory",
                trust=float(trust),
                entropy=float(self.entropy.current() if entropy is None else entropy),
                delta=float(self.buffer.gradient() if delta is None else delta),
                phi=float(phi),
                psi=float(psi),
                fingerprint=float(fingerprint),
                glyph=str(glyph),
                metadata=dict(metadata or {}),
            )
        except Exception as e:
            glyph_log("error", f"MemoryManager publish failure: {e}", glyph="☣")

    def _on_trust_frame(self, frame: TrustStateFrame) -> None:
        """
        Intake from the global trust spine.

        Purpose:
          • keep local trust history aware of external system collapse
          • allow memory to reseal on severe external instability
          • avoid infinite self-feedback by ignoring own frames
        """
        try:
            if frame.source.startswith("memory_manager"):
                return

            with self._lock:
                self.trust_history.append(float(frame.trust))

                severe_collapse = (
                    float(frame.trust) < TRUST_BUS_COLLAPSE_THRESHOLD
                    or str(frame.glyph) == "☣"
                )

                now = time.time()
                if severe_collapse and (now - self._last_external_reseal_ts) > TRUST_BUS_RESEAL_COOLDOWN_S:
                    self._last_external_reseal_ts = now

                    glyph_log(
                        "rekey",
                        f"External trust collapse propagated from {frame.source} → reseal",
                        glyph="☣",
                    )
                    self.enclave.rotate_keys()
                    self.symbolic_cache.store(float(frame.trust), str(frame.glyph))

        except Exception as e:
            glyph_log("error", f"MemoryManager trust bus intake failure: {e}", glyph="☣")

    # --------------------------------------------------------------------------
    # EMERGENCY WIPE
    # --------------------------------------------------------------------------
    def emergency_wipe(self, reason: str = "unknown") -> None:
        with self._lock:
            self.buffer.reset()
            self.entropy.reset()
            self.enclave.rotate_keys()

            self.last_ref_key = None
            self.last_cipher_digest = None
            self.last_plain_value = None
            self.ref_history.clear()

            glyph_log("wipe", f"Memory wipe: {reason}", glyph="⬸")

            self._publish_memory_frame(
                source="memory_manager.emergency_wipe",
                trust=0.0,
                glyph="☣",
                metadata={"reason": reason, "action": "wipe"},
            )

    # --------------------------------------------------------------------------
    # LEGACY COMPATIBILITY
    # --------------------------------------------------------------------------
    def update_entropy(self, new_val: float) -> None:
        self.entropy.update(float(new_val))

    def get_avg_store_time(self) -> float:
        return self.avg_store_time()

    def get_last_ref_key(self) -> Optional[bytes]:
        with self._lock:
            return self.last_ref_key

    def get_recent_refs(self) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self.ref_history)

    def get_bus_aggregate(self, n: int = 32) -> Dict[str, Any]:
        try:
            return trust_bus.aggregate(n)
        except Exception:
            return {}

    # --------------------------------------------------------------------------
    # SECURE STORE
    # --------------------------------------------------------------------------
    def secure_store(self, value: float) -> None:
        start = time.perf_counter()

        try:
            with self._lock:
                if isinstance(value, bytes):
                    try:
                        value = float(value.decode().strip())
                    except Exception as e:
                        glyph_log("error", f"secure_store decode failure: {e}", glyph="☣")
                        return

                value = float(value)

                self.buffer.append(value)
                ent = self.buffer.entropy()
                grad = self.buffer.gradient()
                self.entropy.update(ent)

                # Feed the enclave entropy channel directly
                try:
                    self.enclave.update_entropy(ent)
                    self.enclave.update_entropy(grad)
                except Exception as e:
                    glyph_log("error", f"enclave entropy update failure: {e}", glyph="☣")

                packed = f"{value:.6f}".encode("utf-8")
                encrypted, ref = self.enclave.encrypt_in_use(packed)

                if not encrypted or not ref:
                    raise RuntimeError("Encryption failed")

                digest = hashlib.sha256(encrypted).hexdigest()

                # Retain encrypted reference state
                self.last_ref_key = ref
                self.last_cipher_digest = digest
                self.last_plain_value = value
                self.ref_history.append(
                    {
                        "timestamp": time.time(),
                        "ref_key": ref.decode(errors="ignore") if isinstance(ref, (bytes, bytearray)) else str(ref),
                        "digest": digest,
                        "value": value,
                        "entropy": ent,
                        "gradient": grad,
                    }
                )

                glyph_log(
                    "memory",
                    f"Ψ stored → {digest[:8]} | ε={ent:.5f} | Δ={grad:.5f}",
                    glyph="🧠",
                )

                # Proactive entropy/gradient reseal
                if grad > self.gradient_threshold:
                    glyph_log("rekey", f"Gradient threshold exceeded: {grad:.5f}", glyph="Δ")
                    self.enclave.rotate_keys()

                # Publish into the trust propagation spine
                estimated_trust = max(0.0, min(1.0, 1.0 - grad))
                self._publish_memory_frame(
                    source="memory_manager.secure_store",
                    trust=estimated_trust,
                    glyph="🧠" if grad < self.gradient_threshold else "Δ",
                    psi=value,
                    phi=value,
                    delta=grad,
                    entropy=ent,
                    metadata={
                        "digest": digest,
                        "ref_key": ref.decode(errors="ignore") if isinstance(ref, (bytes, bytearray)) else str(ref),
                    },
                )

        except Exception as e:
            glyph_log("error", f"secure_store failure: {e}", glyph="☣")

        finally:
            dt = (time.perf_counter() - start) * 1000
            with self._lock:
                self.benchmark_log.append(dt)

    # --------------------------------------------------------------------------
    # RETRIEVAL
    # --------------------------------------------------------------------------
    def retrieve_last(self) -> bytes:
        with self._lock:
            if not self.last_ref_key:
                return b""

            data = self.enclave.decrypt_in_use(self.last_ref_key)

            self._publish_memory_frame(
                source="memory_manager.retrieve_last",
                trust=0.70 if data else 0.15,
                glyph="🔐" if data else "☣",
                psi=self.last_plain_value or 0.0,
                metadata={"action": "retrieve_last"},
            )
            return data

    def retrieve_by_ref(self, ref_key: bytes) -> bytes:
        data = self.enclave.decrypt_in_use(ref_key)

        self._publish_memory_frame(
            source="memory_manager.retrieve_by_ref",
            trust=0.70 if data else 0.15,
            glyph="🔐" if data else "☣",
            psi=self.last_plain_value or 0.0,
            metadata={
                "action": "retrieve_by_ref",
                "ref_key": ref_key.decode(errors="ignore") if isinstance(ref_key, (bytes, bytearray)) else str(ref_key),
            },
        )
        return data

    # --------------------------------------------------------------------------
    # SELF OSCILLATION (ENTROPY INJECTION)
    # --------------------------------------------------------------------------
    def self_oscillate(self, threshold: float | None = None) -> None:
        if threshold is None:
            threshold = self.entropy_threshold

        with self._lock:
            if self.idle_fallback_enabled and self.buffer.entropy() < threshold:
                synthetic = random.uniform(0.25, 0.85)
                glyph_log("injection", f"Ψ synthetic={synthetic:.5f}", glyph="♻")
                self.secure_store(synthetic)

                self._publish_memory_frame(
                    source="memory_manager.self_oscillate",
                    trust=0.55,
                    glyph="♻",
                    psi=synthetic,
                    phi=synthetic,
                    metadata={"action": "synthetic_injection"},
                )

    # --------------------------------------------------------------------------
    # SYMBOLIC FEEDBACK (CORE CONTROL POINT)
    # --------------------------------------------------------------------------
    def symbolic_reseal_feedback(self, glyph: str, trust: float) -> None:
        """
        Central reseal logic — all collapse prevention flows through here.
        """
        if not glyph:
            return

        with self._lock:
            self.trust_history.append(float(trust))

            try:
                # --- HARD COLLAPSE ---
                if glyph == "☣":
                    self.emergency_wipe(reason="collapse glyph")

                # --- PREDICTIVE COLLAPSE ---
                elif len(self.trust_history) >= 3:
                    t1, t2, t3 = self.trust_history[-1], self.trust_history[-2], self.trust_history[-3]

                    velocity = t1 - t2
                    acceleration = (t1 - t2) - (t2 - t3)

                    if velocity < -0.05 and acceleration < 0:
                        glyph_log("rekey", "Predictive collapse reseal", glyph="☣")
                        self.enclave.rotate_keys()

                # --- ENTROPY GRADIENT ---
                elif glyph in {"Δ", "∆"} and self.buffer.gradient() > self.gradient_threshold:
                    glyph_log("rekey", "Entropy gradient reseal", glyph="Δ")
                    self.enclave.rotate_keys()

                # --- STABLE BASIN ---
                elif glyph == "✫" and trust > 0.9:
                    glyph_log("trust_gain", f"Stable trust {trust:.4f}", glyph="✫")

                # --- LEGACY BAYESIAN RESEAL GLYPH ---
                elif glyph == "⧒" and trust < 0.45:
                    glyph_log("rekey", f"⧒ reseal at trust={trust:.4f}", glyph="⬸")
                    self.enclave.rotate_keys()

                # --- STORE SYMBOLIC EVENT ---
                self.symbolic_cache.store(float(trust), glyph)

                # --- PUBLISH FEEDBACK INTO TRUST SPINE ---
                self._publish_memory_frame(
                    source="memory_manager.symbolic_reseal_feedback",
                    trust=float(trust),
                    glyph=glyph,
                    psi=self.last_plain_value or 0.0,
                    delta=self.buffer.gradient(),
                    entropy=self.entropy.current(),
                    metadata={"action": "symbolic_reseal_feedback"},
                )

            except Exception as e:
                glyph_log("error", f"reseal_feedback failure: {e}", glyph="☣")

    # --------------------------------------------------------------------------
    # STATE ACCESSORS
    # --------------------------------------------------------------------------
    def get_state_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            bus_agg = self.get_bus_aggregate(24)

            return {
                "buffer": self.buffer.get_state_vector(),
                "entropy_current": self.entropy.current(),
                "entropy_log": self.entropy.get_entropy_log()[-20:],
                "hash_log": self.entropy.get_hash_log()[-20:],
                "trust_history": self.trust_history[-20:],
                "last_ref_key": (
                    self.last_ref_key.decode(errors="ignore")
                    if isinstance(self.last_ref_key, (bytes, bytearray))
                    else None
                ),
                "last_cipher_digest": self.last_cipher_digest,
                "last_plain_value": self.last_plain_value,
                "avg_store_time_ms": self.avg_store_time(),
                "trust_bus_aggregate": bus_agg,
            }

    # --------------------------------------------------------------------------
    # PERFORMANCE
    # --------------------------------------------------------------------------
    def avg_store_time(self) -> float:
        with self._lock:
            return sum(self.benchmark_log) / len(self.benchmark_log) if self.benchmark_log else 0.0

    # --------------------------------------------------------------------------
    # LIFECYCLE
    # --------------------------------------------------------------------------
    def close(self) -> None:
        try:
            trust_bus.unsubscribe(self._bus_subscription_name)
        except Exception:
            pass


# Global instance
memory_manager = MemoryManager()