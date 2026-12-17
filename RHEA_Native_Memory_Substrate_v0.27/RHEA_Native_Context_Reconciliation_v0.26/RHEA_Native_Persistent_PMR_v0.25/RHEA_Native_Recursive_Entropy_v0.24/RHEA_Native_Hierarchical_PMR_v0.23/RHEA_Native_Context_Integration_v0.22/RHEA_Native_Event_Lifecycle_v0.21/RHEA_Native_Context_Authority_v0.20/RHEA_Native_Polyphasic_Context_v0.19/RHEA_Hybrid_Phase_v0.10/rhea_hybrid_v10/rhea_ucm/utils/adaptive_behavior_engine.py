# -*- coding: utf-8 -*-
# ════════════════════════════════════════════════════════════════════════════════
# ⌞ ZADEIAN-RHEA Sentinel v5.3 · Adaptive Behavioral Engine (SOVEREIGN HARDENED)
# ⌞ File: /rhea_ucm/utils/adaptive_behavior_engine.py
# ⌞ Tier: Sovereign · Glyphset: ♻ 🧠 Δ Φ ⚔ ⧊ ☣ ✫
# ⌞ Description:
#     Unified Entropy–Trust Behavioral Core with:
#       • Recursive Trust Modeling
#       • Symbolic Feedback Integration
#       • Reflector Link Support
#       • Predictive Φ Loop
#       • Encryption-bound State Logging
#       • Stability Enforcement Hooks
#       • Legacy surface preserved for downstream module compatibility
#       • Thread-safe hardened state handling
#       • Explicit reseal enforcement path
#       • Shared-QMF support for unified memory / reflection / behavior domains
#       • Extended diagnostics / state accessors for GUI + runtime tooling
#       • Full Trust Propagation Spine Integration
#       • External collapse awareness and bus-aware damping
# ════════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import os
import sys
import math
import time
import hashlib
import threading
from collections import defaultdict, deque
from typing import Any, Deque, Dict, List, Optional

from rhea_ucm.interpreter import RHEAInterpreter
from rhea_ucm.utils.symbolic_memory_cache import SymbolicMemoryCache
from rhea_ucm.utils.trust_logic import QuantumAdversarialBayesianTrust
from rhea_ucm.utils.core.quantum_memory_fabric import QuantumMemoryFabric
from rhea_ucm.utils.core.system_relativity import get_latest_system_constants
from rhea_ucm.utils.core.moniker_signatures import glyph_log, get_footer
from rhea_ucm.utils.logging_setup import setup_logger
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

GLYPH_WHITELIST = {"♻", "☯", "⌞", "⚛", "🧠", "♇", "䷸", "☣"}
TRUST_DECAY_RATE = 0.08
RESEAL_TRIGGER_THRESHOLD = 0.65

EXTERNAL_COLLAPSE_TRUST = 0.20
EXTERNAL_RESEAL_COOLDOWN_S = 2.0
EXTERNAL_ENTROPY_ALERT = 0.80


# ════════════════════════════════════════════════════════════════════════════════
# ADAPTIVE BEHAVIOR ENGINE
# ════════════════════════════════════════════════════════════════════════════════
class AdaptiveBehaviorEngine:
    """
    Central behavioral control authority.

    Design goals:
      • preserve all major legacy method surfaces
      • unify trust flow through QuantumAdversarialBayesianTrust
      • keep symbolic feedback active, not decorative
      • support shared QMF so memory / reflection / behavior can operate
        in the same cryptographic / reseal domain when desired
      • participate in the global trust propagation spine
    """

    def __init__(self, log_dir: str = "logs", shared_qmf: Optional[QuantumMemoryFabric] = None):
        self.sys_constants = get_latest_system_constants()
        self.logger = setup_logger("adaptive_behavior_engine", log_dir)

        # Synchronization
        self._lock = threading.RLock()

        # Core state traces
        self.memory_log: List[float] = []
        self.entropy_log: List[float] = []
        self.history: List[float] = []
        self.glyph_history: List[str] = []
        self.phi_history: List[float] = []
        self.reseal_history: List[Dict[str, Any]] = []
        self.signal_snapshots: Deque[Dict[str, Any]] = deque(maxlen=256)

        # Linked reflection / external control surfaces
        self.reflector: Optional[Any] = None

        # Learning + targets
        self.learning_rate = 0.05
        self.target_mean = 0.8
        self.trust_threshold = 0.75
        self.reseal_trigger_threshold = RESEAL_TRIGGER_THRESHOLD

        # Crypto + symbolic systems
        self.qmf = shared_qmf if shared_qmf is not None else QuantumMemoryFabric()
        self.symbolic_cache = SymbolicMemoryCache()
        self.model = QuantumAdversarialBayesianTrust()

        # Hash tracking
        self.hash_memory = {"md5": set(), "sha1": set(), "sha256": set()}

        # Secure-log references
        self._secure_refs: Deque[bytes] = deque(maxlen=256)

        # Last entity context for reflection/glyph feedback
        self.last_entity = "global"

        # Rolling counters / diagnostics
        self._total_signals = 0
        self._total_reseals = 0
        self._last_process_time = 0.0
        self._last_feedback_time = 0.0

        # External trust spine state
        self._bus_name = "adaptive_behavior_engine"
        self._external_trust = 0.5
        self._external_entropy = 0.0
        self._external_delta = 0.0
        self._external_phi = 0.0
        self._external_psi = 0.0
        self._external_fingerprint = 0.0
        self._external_glyph = "✫"
        self._external_source = ""
        self._last_external_reseal_ts = 0.0

        try:
            trust_bus.subscribe(self._bus_name, self._on_trust_frame)
            glyph_log("signal", "AdaptiveBehaviorEngine subscribed to trust bus", glyph="Ψ")
        except Exception as e:
            glyph_log("error", f"AdaptiveBehaviorEngine bus subscribe failure: {e}", glyph="☣")

        glyph_log("phase_lock", "AdaptiveBehaviorEngine initialized", glyph="♇")
        self.logger.info(get_footer())

    # --------------------------------------------------------------------------
    # LINKING
    # --------------------------------------------------------------------------
    def link_reflector(self, reflector: Any) -> None:
        """
        Attach the self-reflection module after initialization.

        Preserves the contract expected by SentinelManager and allows
        reflection to feed symbolic feedback back into behavior control.
        """
        with self._lock:
            self.reflector = reflector
        glyph_log("signal", "AdaptiveBehaviorEngine linked to SelfReflection", glyph="Ψ")

    # --------------------------------------------------------------------------
    # TRUST BUS INTAKE
    # --------------------------------------------------------------------------
    def _on_trust_frame(self, frame: TrustStateFrame) -> None:
        try:
            if frame.source.startswith("adaptive_behavior_engine"):
                return

            with self._lock:
                self._external_trust = float(frame.trust)
                self._external_entropy = float(frame.entropy)
                self._external_delta = float(frame.delta)
                self._external_phi = float(frame.phi)
                self._external_psi = float(frame.psi)
                self._external_fingerprint = float(frame.fingerprint)
                self._external_glyph = str(frame.glyph)
                self._external_source = str(frame.source)

                # Mild global damping under external turbulence
                if frame.glyph == "☣" or frame.trust < EXTERNAL_COLLAPSE_TRUST:
                    self.learning_rate = max(self.learning_rate * 0.92, 0.01)

                    now = time.time()
                    if (now - self._last_external_reseal_ts) > EXTERNAL_RESEAL_COOLDOWN_S:
                        self._last_external_reseal_ts = now
                        glyph_log(
                            "rekey",
                            f"External collapse seen from {frame.source} → behavior reseal damping",
                            glyph="☣",
                        )
                        try:
                            self.qmf.update_entropy(max(frame.entropy, frame.delta))
                        except Exception:
                            pass

                elif frame.entropy > EXTERNAL_ENTROPY_ALERT:
                    self.learning_rate = max(self.learning_rate * 0.97, 0.01)

        except Exception as e:
            glyph_log("error", f"AdaptiveBehaviorEngine trust bus intake failure: {e}", glyph="☣")

    # --------------------------------------------------------------------------
    # TRUST ACCESSORS
    # --------------------------------------------------------------------------
    @property
    def current_trust(self) -> float:
        """
        Expose current trust for reflector fallback.
        """
        with self._lock:
            return float(self.history[-1]) if self.history else 0.5

    def get_trust_history(self) -> List[float]:
        with self._lock:
            return list(self.history)

    def get_recent_glyphs(self, n: int = 12) -> List[str]:
        with self._lock:
            return self.glyph_history[-n:]

    def get_learning_rate(self) -> float:
        with self._lock:
            return float(self.learning_rate)

    def get_phi_history(self, n: int = 32) -> List[float]:
        with self._lock:
            return self.phi_history[-n:]

    def get_entropy_history(self, n: int = 32) -> List[float]:
        with self._lock:
            return self.entropy_log[-n:]

    def get_memory_history(self, n: int = 32) -> List[float]:
        with self._lock:
            return self.memory_log[-n:]

    def get_reseal_history(self, n: int = 32) -> List[Dict[str, Any]]:
        with self._lock:
            return self.reseal_history[-n:]

    def get_last_signal_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self.signal_snapshots[-1]) if self.signal_snapshots else {}

    def get_state_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "last_entity": self.last_entity,
                "current_trust": self.current_trust,
                "learning_rate": self.learning_rate,
                "trust_threshold": self.trust_threshold,
                "reseal_trigger_threshold": self.reseal_trigger_threshold,
                "signals_seen": self._total_signals,
                "reseals": self._total_reseals,
                "history_len": len(self.history),
                "entropy_log_len": len(self.entropy_log),
                "memory_log_len": len(self.memory_log),
                "phi_log_len": len(self.phi_history),
                "recent_glyphs": self.glyph_history[-12:],
                "external_state": {
                    "trust": self._external_trust,
                    "entropy": self._external_entropy,
                    "delta": self._external_delta,
                    "phi": self._external_phi,
                    "psi": self._external_psi,
                    "fingerprint": self._external_fingerprint,
                    "glyph": self._external_glyph,
                    "source": self._external_source,
                },
                "trust_bus_aggregate": trust_bus.aggregate(24),
            }

    # --------------------------------------------------------------------------
    # INTERNAL HELPERS
    # --------------------------------------------------------------------------
    def _sanitize_scalar(self, value: Any, default: float = 0.0) -> float:
        try:
            value = float(value)
            if math.isfinite(value):
                return value
            return default
        except Exception:
            return default

    def _publish_behavior_frame(
        self,
        *,
        source: str,
        entity_id: str,
        trust: float,
        delta: float = 0.0,
        phi: float = 0.0,
        psi: float = 0.0,
        entropy: Optional[float] = None,
        fingerprint: float = 0.0,
        glyph: str = "Δ",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        try:
            publish_trust_frame(
                source=source,
                entity_id=entity_id,
                trust=float(trust),
                entropy=float(delta if entropy is None else entropy),
                delta=float(delta),
                phi=float(phi),
                psi=float(psi),
                fingerprint=float(fingerprint),
                glyph=str(glyph),
                metadata=dict(metadata or {}),
            )
        except Exception as e:
            glyph_log("error", f"AdaptiveBehaviorEngine publish failure: {e}", glyph="☣")

    def _record_signal_snapshot(
        self,
        entity_id: str,
        psi: float,
        delta: float,
        phi: float,
        trust: float,
        meta: Optional[Dict[str, Any]] = None,
    ) -> None:
        snapshot = {
            "timestamp": time.time(),
            "entity_id": entity_id,
            "psi": float(psi),
            "delta": float(delta),
            "phi": float(phi),
            "trust": float(trust),
            "meta": dict(meta) if isinstance(meta, dict) else {},
        }
        self.signal_snapshots.append(snapshot)

    def _verify_secure_ref(self, ref: bytes) -> None:
        """
        Lightweight integrity probe. Does not raise unless the QMF itself
        fails critically.
        """
        try:
            restored = self.qmf.decrypt_in_use(ref)
            if restored == b"":
                raise ValueError("empty secure-log restore")
        except Exception as e:
            glyph_log("error", f"secure_log verify failure: {e}", glyph="☣")
            try:
                self.qmf._force_reseal("adaptive_behavior_log_integrity_failure")
            except Exception:
                pass

    # --------------------------------------------------------------------------
    # INTERNAL SIGNAL CONTRACT
    # --------------------------------------------------------------------------
    def process_signal(
        self,
        entity_id: str,
        psi: float,
        delta: float,
        phi: float,
        meta: Optional[Dict[str, Any]] = None,
    ) -> float:
        """
        Canonical trust-processing entry point for unified callers.
        """
        with self._lock:
            psi = self._sanitize_scalar(psi, 0.0)
            delta = self._sanitize_scalar(delta, 0.0)
            phi = self._sanitize_scalar(phi, 0.0)

            # Blend mild external state to keep behavior globally aware
            delta = 0.85 * delta + 0.15 * self._external_delta
            phi = 0.85 * phi + 0.15 * self._external_phi

            self.last_entity = entity_id
            self.memory_log.append(float(psi))
            self.entropy_log.append(float(delta))
            self.phi_history.append(float(phi))
            self._total_signals += 1
            self._last_process_time = time.time()

            try:
                self.qmf.update_entropy(float(delta))
            except Exception as e:
                glyph_log("error", f"QMF entropy update failure: {e}", glyph="☣")

            trust = self.model.update(entity_id, float(psi), float(delta), float(phi), meta)

            if not math.isfinite(trust):
                trust = 0.0

            trust = min(max(trust, 0.0), 1.0)
            self.history.append(trust)

            self._record_signal_snapshot(entity_id, psi, delta, phi, trust, meta)

            # Reflection sync if linked
            if self.reflector is not None:
                try:
                    if hasattr(self.reflector, "log_introspection"):
                        self.reflector.log_introspection(label=entity_id)
                except Exception as e:
                    glyph_log("error", f"Reflector sync failure: {e}", glyph="☣")

            # Hard enforcement path
            if trust < self.reseal_trigger_threshold:
                self._handle_reseal_condition(entity_id, trust, psi, delta, phi)

            if trust > self.trust_threshold:
                glyph_log("trust_gain", f"{entity_id}: T↑ {trust:.4f}", glyph="⚔")
                out_glyph = "⚔"
            elif trust < self.reseal_trigger_threshold:
                glyph_log("trust_drop", f"{entity_id}: T↓ {trust:.4f}", glyph="☣")
                out_glyph = "☣"
            else:
                glyph_log("trust_drop", f"{entity_id}: T↓ {trust:.4f}", glyph="ϕ")
                out_glyph = "Δ"

            self._publish_behavior_frame(
                source="adaptive_behavior_engine.process_signal",
                entity_id=entity_id,
                trust=trust,
                delta=delta,
                phi=phi,
                psi=psi,
                glyph=out_glyph,
                metadata=meta or {},
            )

            return trust

    def _handle_reseal_condition(
        self,
        entity_id: str,
        trust: float,
        psi: float,
        delta: float,
        phi: float,
    ) -> None:
        """
        Explicit reseal enforcement path.

        This does not replace deeper memory/system reseal logic, but it
        ensures the behavior engine does not passively observe collapse.
        """
        try:
            severity_glyph = "☣" if trust < 0.40 else "Δ"

            self.symbolic_cache.store("auto_reseal_trigger", severity_glyph)

            self.learning_rate *= 0.5
            self.learning_rate = max(self.learning_rate, 0.01)

            # Hard reseal when severity is collapse-grade
            if trust < 0.40:
                try:
                    self.qmf._force_reseal("adaptive_behavior_collapse")
                except Exception:
                    pass

            self._secure_log(
                f"reseal,{entity_id},{trust:.5f},{float(psi):.5f},{float(delta):.5f},{float(phi):.5f}"
            )

            self.reseal_history.append(
                {
                    "timestamp": time.time(),
                    "entity_id": entity_id,
                    "trust": float(trust),
                    "psi": float(psi),
                    "delta": float(delta),
                    "phi": float(phi),
                    "glyph": severity_glyph,
                }
            )
            self._total_reseals += 1

            glyph_log(
                "reseal",
                f"{entity_id} reseal trigger | T={trust:.4f} | Ψ={float(psi):.4f} | Δ={float(delta):.4f} | Φ={float(phi):.4f}",
                glyph=severity_glyph,
            )

            self._publish_behavior_frame(
                source="adaptive_behavior_engine.reseal",
                entity_id=entity_id,
                trust=trust,
                delta=delta,
                phi=phi,
                psi=psi,
                glyph=severity_glyph,
                metadata={"action": "reseal"},
            )

        except Exception as e:
            glyph_log("error", f"reseal handler failure: {e}", glyph="☣")

    # --------------------------------------------------------------------------
    # CORE SIGNAL PROCESSING (LEGACY METHODS PRESERVED)
    # --------------------------------------------------------------------------
    def delta(self, new_value: float) -> float:
        """
        Legacy delta channel.
        """
        with self._lock:
            new_value = self._sanitize_scalar(new_value, 0.0)
            delta_val = abs(float(new_value) - self.memory_log[-1]) if self.memory_log else 0.0
            self.memory_log.append(float(new_value))
            self.entropy_log.append(delta_val)

            try:
                self.qmf.update_entropy(delta_val)
            except Exception:
                pass

            self._secure_log(f"entropy,{delta_val:.5f}")
            glyph_log("entropy", f"Δ={delta_val:.5f}", glyph="Δ")
            self.logger.info(f"Entropy Delta: {delta_val:.5f}")

            self._publish_behavior_frame(
                source="adaptive_behavior_engine.delta",
                entity_id=self.last_entity,
                trust=self.current_trust,
                delta=delta_val,
                psi=new_value,
                phi=0.0,
                glyph="Δ",
                metadata={"action": "delta"},
            )

            return delta_val

    def estimate_trust(self, delta: float, glyph: str | None = None) -> float:
        """
        Legacy fast trust approximation surface.
        """
        with self._lock:
            delta = self._sanitize_scalar(delta, 0.0)

            if glyph:
                self.glyph_history.append(glyph)
                try:
                    self.model.apply_glyph_memory(self.last_entity, glyph)
                except Exception:
                    pass

            trust = max(min(0.9 - float(delta), 1.0), 0.0)
            self.history.append(trust)

            if trust < self.reseal_trigger_threshold:
                self._handle_reseal_condition(self.last_entity, trust, 0.0, float(delta), 0.0)

            glyph_log("trust_estimate", f"T={trust:.4f} (Δ={delta:.4f})", glyph="Φ")

            self._publish_behavior_frame(
                source="adaptive_behavior_engine.estimate_trust",
                entity_id=self.last_entity,
                trust=trust,
                delta=delta,
                phi=0.0,
                psi=0.0,
                glyph=glyph or ("☣" if trust < self.reseal_trigger_threshold else "Φ"),
                metadata={"action": "estimate_trust"},
            )

            return trust

    def evaluate_trust(self, t: float, t_osc: float) -> float:
        """
        Legacy trust surface retained for compatibility.
        """
        with self._lock:
            t = self._sanitize_scalar(t, 0.0)
            t_osc = self._sanitize_scalar(t_osc, 0.0)

            trust_score = self.model.compute_entropy_score(float(t), float(t_osc))

            if not math.isfinite(trust_score):
                trust_score = 0.0

            trust_score = min(max(trust_score, 0.0), 1.0)
            self.history.append(trust_score)

            if trust_score < self.reseal_trigger_threshold:
                self._handle_reseal_condition(self.last_entity, trust_score, float(t), float(t_osc), 0.0)

            if trust_score > self.trust_threshold:
                glyph_log("trust_gain", f"T↑ {trust_score:.4f}", glyph="⚔")
                out_glyph = "⚔"
            else:
                glyph_log("trust_drop", f"T↓ {trust_score:.4f}", glyph="ϕ")
                out_glyph = "Δ"

            self._publish_behavior_frame(
                source="adaptive_behavior_engine.evaluate_trust",
                entity_id=self.last_entity,
                trust=trust_score,
                delta=t_osc,
                phi=0.0,
                psi=t,
                glyph=out_glyph,
                metadata={"action": "evaluate_trust"},
            )

            return trust_score

    # --------------------------------------------------------------------------
    # Φ PREDICTION LOOP
    # --------------------------------------------------------------------------
    def predict_phi(self, psi: float, delta: float) -> float:
        with self._lock:
            psi = self._sanitize_scalar(psi, 0.0)
            delta = self._sanitize_scalar(delta, 0.0)

            trust = self.current_trust
            phi = float(psi) + float(delta) * math.sin(trust) - (float(delta) ** 2)

            self.phi_history.append(float(phi))
            glyph_log("predict", f"Φ={phi:.4f}", glyph="Φ")
            self.logger.info(f"Phi Prediction: {phi:.6f}")

            self._publish_behavior_frame(
                source="adaptive_behavior_engine.predict_phi",
                entity_id=self.last_entity,
                trust=trust,
                delta=delta,
                phi=phi,
                psi=psi,
                glyph="Φ",
                metadata={"action": "predict_phi"},
            )

            return phi

    # --------------------------------------------------------------------------
    # ADAPTIVE LEARNING
    # --------------------------------------------------------------------------
    def adaptive_learning(self, score: float) -> None:
        with self._lock:
            score = self._sanitize_scalar(score, 0.0)
            error = self.target_mean - float(score)
            self.learning_rate += 0.02 * error
            self.learning_rate = min(max(self.learning_rate, 0.01), 1.0)

            self._secure_log(f"learn,{self.learning_rate:.5f}")
            glyph_log("adaptive", f"LR={self.learning_rate:.4f}", glyph="♻")
            self.logger.info(f"Learning Rate: {self.learning_rate:.6f}")

            self._publish_behavior_frame(
                source="adaptive_behavior_engine.adaptive_learning",
                entity_id=self.last_entity,
                trust=self.current_trust,
                delta=error,
                phi=0.0,
                psi=score,
                glyph="♻",
                metadata={"action": "adaptive_learning", "learning_rate": self.learning_rate},
            )

    # --------------------------------------------------------------------------
    # SYMBOLIC FEEDBACK (CRITICAL)
    # --------------------------------------------------------------------------
    def symbolic_feedback(self, glyph: str, trust: float) -> None:
        """
        Control surface between reflection → behavior → trust.
        """
        with self._lock:
            try:
                entity = self.last_entity
                trust = self._sanitize_scalar(trust, 0.0)
                self.glyph_history.append(glyph)
                self._last_feedback_time = time.time()

                self.model.apply_glyph_memory(entity, glyph)

                if glyph == "☣":
                    self.learning_rate *= 0.5
                    self.learning_rate = max(self.learning_rate, 0.01)
                    self._secure_log("collapse_detected")
                    self._handle_reseal_condition(entity, float(trust), 0.0, 0.0, 0.0)
                    glyph_log("feedback", "☣ Collapse response engaged", glyph="☣")

                elif glyph == "Δ":
                    self.learning_rate *= 0.9
                    self.learning_rate = max(self.learning_rate, 0.01)
                    try:
                        self.qmf.update_entropy(0.5)
                    except Exception:
                        pass
                    if float(trust) < self.reseal_trigger_threshold:
                        self._handle_reseal_condition(entity, float(trust), 0.0, 0.0, 0.0)
                    glyph_log("feedback", "Δ Drift dampening applied", glyph="Δ")

                elif glyph == "✫":
                    self.learning_rate = min(self.learning_rate * 1.05, 1.0)
                    glyph_log("feedback", "✫ Stability reinforcement", glyph="✫")

                else:
                    glyph_log("feedback", f"Glyph feedback applied: {glyph}", glyph=glyph)

                self.symbolic_cache.store("last_feedback", glyph)

                self._publish_behavior_frame(
                    source="adaptive_behavior_engine.symbolic_feedback",
                    entity_id=entity,
                    trust=trust,
                    delta=self.entropy_log[-1] if self.entropy_log else 0.0,
                    phi=self.phi_history[-1] if self.phi_history else 0.0,
                    psi=self.memory_log[-1] if self.memory_log else 0.0,
                    glyph=glyph,
                    metadata={"action": "symbolic_feedback"},
                )

            except Exception as e:
                glyph_log("error", f"symbolic_feedback failure: {e}", glyph="☣")

    # --------------------------------------------------------------------------
    # BAYESIAN EVAL
    # --------------------------------------------------------------------------
    def bayes(self, value: float, mu: float = 0.5, sigma: float = 0.15) -> float:
        with self._lock:
            value = self._sanitize_scalar(value, 0.0)
            mu = self._sanitize_scalar(mu, 0.5)
            sigma = self._sanitize_scalar(sigma, 0.15)

            z = (float(value) - mu) / (sigma or 1e-6)
            likelihood = math.exp(-0.5 * z ** 2)

            self._secure_log(f"bayes,{value:.4f},{likelihood:.4f}")
            glyph_log("bayesian", f"{likelihood:.4f}", glyph="⧊")
            self.logger.info(f"Bayes Eval: input={value:.4f}, likelihood={likelihood:.4f}")

            self._publish_behavior_frame(
                source="adaptive_behavior_engine.bayes",
                entity_id=self.last_entity,
                trust=self.current_trust,
                delta=0.0,
                phi=likelihood,
                psi=value,
                glyph="⧊",
                metadata={"action": "bayes"},
            )

            return likelihood

    # --------------------------------------------------------------------------
    # EMERGENT STATE
    # --------------------------------------------------------------------------
    def emergent(self) -> float:
        with self._lock:
            window = self.memory_log[-5:]
            val = sum(window) / len(window) if window else 0.0

            self._secure_log(f"emergent,{val:.4f}")
            glyph_log("emergent", f"{val:.4f}", glyph="🧠")
            self.logger.info(f"Emergent Value: {val:.6f}")

            self._publish_behavior_frame(
                source="adaptive_behavior_engine.emergent",
                entity_id=self.last_entity,
                trust=self.current_trust,
                delta=0.0,
                phi=0.0,
                psi=val,
                glyph="🧠",
                metadata={"action": "emergent"},
            )

            return val

    # --------------------------------------------------------------------------
    # HASHING
    # --------------------------------------------------------------------------
    def compute_hashes(self, data: Any) -> Dict[str, str]:
        with self._lock:
            if isinstance(data, str):
                data = data.encode("utf-8")

            hashes = {
                "md5": hashlib.md5(data).hexdigest(),
                "sha1": hashlib.sha1(data).hexdigest(),
                "sha256": hashlib.sha256(data).hexdigest(),
            }

            for k, v in hashes.items():
                self.hash_memory[k].add(v)

            self._secure_log(f"hash,{hashes['sha256']}")
            glyph_log("signal", f"hash:{hashes['sha256'][:8]}", glyph="Ψ")
            self.logger.info(
                f"Hashes Computed: md5={hashes['md5']} sha1={hashes['sha1']} sha256={hashes['sha256']}"
            )

            self._publish_behavior_frame(
                source="adaptive_behavior_engine.compute_hashes",
                entity_id=self.last_entity,
                trust=self.current_trust,
                delta=0.0,
                phi=0.0,
                psi=0.0,
                glyph="Ψ",
                metadata={"action": "compute_hashes", "sha256": hashes["sha256"]},
            )

            return hashes

    # --------------------------------------------------------------------------
    # SECURE LOGGING
    # --------------------------------------------------------------------------
    def _secure_log(self, message: str) -> None:
        try:
            sealed, ref = self.qmf.encrypt_in_use(message.encode("utf-8"))
            if sealed and ref:
                self._secure_refs.append(ref)

                if len(self._secure_refs) % 10 == 0:
                    self._verify_secure_ref(ref)
        except Exception as e:
            glyph_log("error", f"secure_log failure: {e}", glyph="☣")

    def get_secure_ref_count(self) -> int:
        with self._lock:
            return len(self._secure_refs)

    # --------------------------------------------------------------------------
    # PUBLIC DIAGNOSTIC UTILITIES
    # --------------------------------------------------------------------------
    def reset_runtime_state(self) -> None:
        with self._lock:
            self.memory_log.clear()
            self.entropy_log.clear()
            self.history.clear()
            self.glyph_history.clear()
            self.phi_history.clear()
            self.reseal_history.clear()
            self.signal_snapshots.clear()
            self._secure_refs.clear()
            self._total_signals = 0
            self._total_reseals = 0
            self._last_process_time = 0.0
            self._last_feedback_time = 0.0
            self.learning_rate = 0.05
            glyph_log("reset", "AdaptiveBehaviorEngine runtime state reset", glyph="♻")

    def close(self) -> None:
        try:
            trust_bus.unsubscribe(self._bus_name)
        except Exception:
            pass


# ════════════════════════════════════════════════════════════════════════════════
# BEHAVIORAL MONITOR
# ════════════════════════════════════════════════════════════════════════════════
class BehavioralMonitor:
    def __init__(self, log_dir: str, shared_qmf: Optional[QuantumMemoryFabric] = None):
        self.logger = setup_logger("behavioral", log_dir)
        self.action_log = defaultdict(deque)
        self.pattern_history = {}
        self.rhea = RHEAInterpreter(log_dir=log_dir)
        self.engine = AdaptiveBehaviorEngine(log_dir, shared_qmf=shared_qmf)
        self.window_size = 60
        self._lock = threading.RLock()

        glyph_log("recursive", "BehavioralMonitor initialized", glyph="⌬")
        self.logger.info(get_footer())

    def record_action(
        self,
        entity_id: str,
        action_type: str,
        src_ip: str | None = None,
        vpn_flag: bool = False,
        sig_match: bool = False,
    ) -> None:
        with self._lock:
            timestamp = time.time()
            self.action_log[entity_id].append((timestamp, action_type))

            log_msg = f"Action from {entity_id} | Action: {action_type}"
            if src_ip:
                log_msg += f" | IP: {src_ip} | VPN: {vpn_flag} | Signature: {sig_match}"
            glyph_log("signal", log_msg, glyph="Ψ")

    def prune_old(self, entity_id: str) -> None:
        with self._lock:
            now = time.time()
            self.action_log[entity_id] = deque(
                [(t, a) for (t, a) in self.action_log[entity_id] if now - t < self.window_size],
                maxlen=100,
            )

    def analyze_patterns(self, entity_id: str) -> float:
        self.prune_old(entity_id)
        with self._lock:
            actions = [a for _, a in self.action_log[entity_id]]
            if not actions:
                return 0.0

            pattern_score = len(set(actions)) / len(actions)
            score = 1.0 - pattern_score
            self.pattern_history[entity_id] = score
            glyph_log("adaptive", f"Pattern Score for {entity_id}: {score:.4f}", glyph="♻")
            return score

    def compute_behavioral_entropy(self, entity_id: str) -> float:
        self.prune_old(entity_id)
        with self._lock:
            counts = defaultdict(int)

            for _, a in self.action_log[entity_id]:
                counts[a] += 1

            total = sum(counts.values())
            if total == 0:
                return 0.0

            entropy = -sum((c / total) * math.log2(c / total) for c in counts.values())
            glyph_log("entropy", f"Entropy for {entity_id}: {entropy:.4f}", glyph="Δ")
            return entropy

    def behavioral_threat_index(self, entity_id: str) -> float:
        """
        Preserve original public behavior.
        """
        pattern_score = self.analyze_patterns(entity_id)
        entropy = self.compute_behavioral_entropy(entity_id)
        rhea_score = self.rhea.psi()
        combined = (pattern_score + entropy + rhea_score) / 3.0
        glyph_log("bayesian", f"Threat Index for {entity_id}: {combined:.4f}", glyph="⧊")
        return combined

    def log_behavioral_event(self, entity_id: str, action: str, meta: Dict[str, Any] = {}) -> None:
        self.record_action(
            entity_id,
            action,
            src_ip=meta.get("src"),
            vpn_flag=meta.get("vpn", False),
            sig_match=meta.get("match", False),
        )

    def get_recent_actions(self, entity_id: str, n: int = 12) -> List[Any]:
        with self._lock:
            return list(self.action_log[entity_id])[-n:]

    def get_pattern_score(self, entity_id: str) -> float:
        with self._lock:
            return float(self.pattern_history.get(entity_id, 0.0))

    def close(self) -> None:
        try:
            self.engine.close()
        except Exception:
            pass


# ════════════════════════════════════════════════════════════════════════════════
# HEURISTIC SCANNER
# ════════════════════════════════════════════════════════════════════════════════
class HeuristicScanner:
    def __init__(self):
        self.entity_scores = {}
        self._lock = threading.RLock()
        self.score_history = defaultdict(lambda: deque(maxlen=64))

    def scan_entity(self, entity_id: str, signal_entropy: float, delta: float, glyph: str) -> float:
        with self._lock:
            score = self.entity_scores.get(entity_id, 0.5)

            if glyph in GLYPH_WHITELIST:
                score += 0.05
            else:
                score -= TRUST_DECAY_RATE * float(delta)

            if signal_entropy is not None:
                try:
                    ent = float(signal_entropy)
                    if ent > 7.5:
                        score -= 0.05
                    elif ent < 1.0:
                        score -= 0.02
                except Exception:
                    pass

            score = min(max(score, 0.0), 1.0)
            self.entity_scores[entity_id] = score
            self.score_history[entity_id].append(score)

            glyph_log("trust", f"{entity_id}: {score:.4f}")
            return score

    def get_trust(self, entity_id: str) -> float:
        with self._lock:
            return self.entity_scores.get(entity_id, 0.0)

    def get_trust_history(self, entity_id: str, n: int = 16) -> List[float]:
        with self._lock:
            return list(self.score_history[entity_id])[-n:]

    def reset_entity(self, entity_id: str) -> None:
        with self._lock:
            self.entity_scores.pop(entity_id, None)
            self.score_history.pop(entity_id, None)