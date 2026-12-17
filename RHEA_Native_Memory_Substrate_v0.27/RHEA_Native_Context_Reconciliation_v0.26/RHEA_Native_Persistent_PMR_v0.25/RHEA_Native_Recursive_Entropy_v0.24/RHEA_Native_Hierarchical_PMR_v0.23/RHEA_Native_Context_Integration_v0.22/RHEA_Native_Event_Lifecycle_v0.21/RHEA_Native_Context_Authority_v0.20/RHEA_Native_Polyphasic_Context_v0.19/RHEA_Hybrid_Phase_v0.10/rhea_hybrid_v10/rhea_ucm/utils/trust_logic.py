# -*- coding: utf-8 -*-
# ╔════════════════════════════════════════════════════════════════════════════════════╗
# ║ ⧈ ZADEIAN–RHEA Sentinel Sovereign Core                                           ║
# ║ ⧈ Module: Quantum Adversarial Bayesian Trust Engine                              ║
# ║ ⧈ File:   /rhea_ucm/utils/trust_logic.py                                         ║
# ║ ⧈ Tier:   Sovereign · Trust Authority · Glyphset: ♇ ⚡ ⧈ ⚖                       ║
# ║                                                                                    ║
# ║ Description:                                                                       ║
# ║   Unified trust authority for Sentinel.                                           ║
# ║   Lorenz-driven drift · PDE entropy gradients · Bayesian resonance logic          ║
# ║   Glyph-modulated priors · false-positive shielding · compatibility-preserving    ║
# ║   legacy method surface during system unification                                 ║
# ║                                                                                    ║
# ╚════════════════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import math
import random
from collections import defaultdict, deque
from typing import Any, Deque, Dict, List, Optional

from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.lorenz_sealer import LorenzSealer


class QuantumAdversarialBayesianTrust:
    """
    Sovereign trust authority.

    Canonical entry point:
        update(entity_id, psi, delta, phi, meta=None)

    Compatibility-preserved legacy entry points:
        update_entity_trust(entity_id, ψ, δ, φ)
        compute_entropy_score(t_counter, t_osc)

    Added canonical accessors:
        get_trust(entity_id)
        get_trust_vector(entity_id)
        get_entity_state(entity_id)
        evaluate_global_state()
        get_velocity(entity_id)
        get_acceleration(entity_id)

    Notes:
      • update(...) is the real trust computation path
      • update_entity_trust(...) is kept as an alias for live callers
      • compute_entropy_score(...) is retained as a lightweight compatibility
        signal only, for old callers that have not yet been migrated
    """

    # Lorenz parameters
    SIGMA = 10.0
    RHO = 28.0
    BETA = 8.0 / 3.0

    # History sizing
    ENTITY_HISTORY_MAXLEN = 256
    GLOBAL_HISTORY_MAXLEN = 512

    def __init__(self) -> None:
        # Per-entity trust state
        self.trust_state = defaultdict(self._new_entity_state)

        # Global clock
        self.global_time = 0.0

        # Chaotic source
        self.sealer = LorenzSealer()

        # Per-system trust field history
        self.global_trust_history: Deque[float] = deque(maxlen=self.GLOBAL_HISTORY_MAXLEN)

        # Diagnostics
        self.last_posterior = 0.5
        self.last_lorenz = 0.0
        self.last_components = {
            "bayes": 0.5,
            "resonance": 0.0,
            "attenuation": 1.0,
        }

        glyph_log(
            "trust_init",
            "Trust authority online",
            glyph="⧈"
        )

    # ==========================================================================
    # INTERNAL STATE TEMPLATE
    # ==========================================================================
    def _new_entity_state(self) -> Dict[str, Any]:
        return {
            "T": 0.50,
            "Ψ": 0.0,
            "Δ": 0.0,
            "Φ": 0.0,
            "λ_entropy": 0.0,
            "lorenz": [1.0, 1.0, 1.0],
            "glyph_bias": 0.0,
            "posterior_var": 0.15,
            "false_positive_shield": 1.0,

            # Added without breaking the existing state contract
            "trust_history": deque(maxlen=self.ENTITY_HISTORY_MAXLEN),
            "psi_history": deque(maxlen=self.ENTITY_HISTORY_MAXLEN),
            "delta_history": deque(maxlen=self.ENTITY_HISTORY_MAXLEN),
            "phi_history": deque(maxlen=self.ENTITY_HISTORY_MAXLEN),
            "lambda_history": deque(maxlen=self.ENTITY_HISTORY_MAXLEN),
            "lorenz_history": deque(maxlen=self.ENTITY_HISTORY_MAXLEN),
        }

    # ==========================================================================
    # LORENZ STEP
    # ==========================================================================
    def _lorenz_step(self, state: Dict[str, Any], dt: float = 0.01) -> float:
        x, y, z = state["lorenz"]

        dx = self.SIGMA * (y - x)
        dy = x * (self.RHO - z) - y
        dz = x * y - self.BETA * z

        x += dx * dt
        y += dy * dt
        z += dz * dt

        state["lorenz"] = [x, y, z]

        # Chaotic magnitude → trust tension proxy
        return math.tanh(abs(x) + abs(y) * 0.1)

    # ==========================================================================
    # PDE-LIKE λ ENTROPY GRADIENT
    # ==========================================================================
    def _lambda_entropy(self, psi: float, delta: float, phi: float, last: float) -> tuple[float, float]:
        current = psi - delta + phi
        gradient = current - last
        return gradient, current

    # ==========================================================================
    # GLYPH RESONANCE
    # ==========================================================================
    def apply_glyph_memory(self, entity_id: str, glyph: str) -> None:
        state = self.trust_state[entity_id]

        influence = {
            "♇": 0.03,
            "⚡": 0.05,
            "⚖": -0.04,
            "⸸": -0.08,
            "⌬": 0.02,
            "Ψ": 0.01,
            "Δ": 0.01,
            "Φ": 0.01,
            "✫": 0.03,
            "☣": -0.10,
        }.get(glyph, 0.0)

        state["glyph_bias"] += influence
        state["glyph_bias"] = max(-0.25, min(0.25, state["glyph_bias"]))

        glyph_log(
            "glyph_res",
            f"[{entity_id}] glyph bias → {state['glyph_bias']:+.3f}",
            glyph=glyph
        )

    # ==========================================================================
    # BAYESIAN UPDATE
    # ==========================================================================
    def _bayesian_update(self, state: Dict[str, Any], observed: float) -> float:
        prior = state["T"]
        var = state["posterior_var"]

        likelihood = math.exp(-((observed - prior) ** 2) / (2 * var))
        posterior = (prior + observed * likelihood) / (1 + likelihood)

        state["posterior_var"] = max(
            0.05,
            min(0.40, var + abs(observed - prior) * 0.02)
        )

        return posterior

    # ==========================================================================
    # CANONICAL TRUST ENTRY POINT
    # ==========================================================================
    def update(
        self,
        entity_id: str,
        psi: float,
        delta: float,
        phi: float,
        meta: Optional[Dict[str, Any]] = None,
    ) -> float:
        state = self.trust_state[entity_id]
        self.global_time += 0.01

        # Persist latest input state
        state["Ψ"] = float(psi)
        state["Δ"] = float(delta)
        state["Φ"] = float(phi)

        # Track raw signal histories
        state["psi_history"].append(float(psi))
        state["delta_history"].append(float(delta))
        state["phi_history"].append(float(phi))

        # PDE entropy gradient
        lambda_grad, lambda_current = self._lambda_entropy(
            float(psi), float(delta), float(phi), float(state["λ_entropy"])
        )
        state["λ_entropy"] = lambda_current
        state["lambda_history"].append(float(lambda_grad))

        # Lorenz tension
        lorenz_tension = self._lorenz_step(state)
        state["lorenz_history"].append(float(lorenz_tension))

        # Optional meta hooks
        meta_bayes_bias = 0.0
        if meta and "bayes" in meta:
            try:
                meta_bayes_bias = 0.02 * (float(meta["bayes"]) - 0.5)
            except Exception:
                meta_bayes_bias = 0.0

        # Optional glyph hook
        if meta and "glyph" in meta:
            try:
                self.apply_glyph_memory(entity_id, str(meta["glyph"]))
            except Exception:
                pass

        # Observed trust-driving signal
        observed = float(psi) - float(delta) + float(phi) + meta_bayes_bias + random.uniform(-0.02, 0.02)

        posterior = self._bayesian_update(state, observed)

        # Unified trust combine equation
        T = (
            0.45 * posterior +
            0.25 * (1 - abs(lambda_grad)) +
            0.20 * (1 - lorenz_tension) +
            0.10 * (1 + float(state["glyph_bias"]))
        )

        # False-positive shielding
        if T > state["T"]:
            state["false_positive_shield"] = 0.90
        else:
            state["false_positive_shield"] = 1.05

        T *= state["false_positive_shield"]
        state["T"] = max(0.0, min(1.0, T))
        state["trust_history"].append(float(state["T"]))
        self.global_trust_history.append(float(state["T"]))

        glyph_log(
            "trust",
            f"{entity_id}: T={state['T']:.4f} | λ={lambda_grad:+.3f} | LZ={lorenz_tension:.3f}",
            glyph="⚖"
        )

        # Diagnostics
        self.last_posterior = posterior
        self.last_lorenz = lorenz_tension
        self.last_components = {
            "bayes": posterior,
            "resonance": abs(float(psi) - float(phi)),
            "attenuation": math.exp(-lorenz_tension),
        }

        return state["T"]

    # ==========================================================================
    # LEGACY COMPATIBILITY METHODS
    # ==========================================================================
    def update_entity_trust(self, entity_id: str, ψ: float, δ: float, φ: float) -> float:
        """
        Legacy compatibility alias.

        Existing packet-processing and manager code may still call this method.
        Route directly into the canonical update(...) path.
        """
        return self.update(entity_id=entity_id, psi=ψ, delta=δ, phi=φ, meta=None)

    def compute_entropy_score(self, t_counter: float, t_osc: float) -> float:
        """
        Legacy compatibility surface for older callers.

        This remains as a lightweight bounded oscillatory score so legacy modules
        do not crash during transition. It is NOT the canonical trust path.
        """
        score = 0.5 + 0.5 * math.sin(float(t_osc) + float(t_counter) * 0.01)
        return max(0.0, min(1.0, score))

    # ==========================================================================
    # ACCESSORS
    # ==========================================================================
    def get_trust(self, entity_id: str) -> float:
        return float(self.trust_state[entity_id]["T"])

    def get_trust_vector(self, entity_id: str) -> List[float]:
        """
        Canonical per-entity trust trajectory.
        """
        return list(self.trust_state[entity_id]["trust_history"])

    def get_velocity(self, entity_id: str) -> float:
        """
        First-order trust trajectory estimate.
        """
        hist = self.trust_state[entity_id]["trust_history"]
        if len(hist) < 2:
            return 0.0
        return float(hist[-1] - hist[-2])

    def get_acceleration(self, entity_id: str) -> float:
        """
        Second-order trust trajectory estimate.
        """
        hist = self.trust_state[entity_id]["trust_history"]
        if len(hist) < 3:
            return 0.0
        v1 = hist[-1] - hist[-2]
        v0 = hist[-2] - hist[-3]
        return float(v1 - v0)

    def get_entity_state(self, entity_id: str) -> Dict[str, Any]:
        """
        Full safe snapshot of one entity's trust state for BRM / diagnostics.
        """
        state = self.trust_state[entity_id]
        return {
            "T": float(state["T"]),
            "Ψ": float(state["Ψ"]),
            "Δ": float(state["Δ"]),
            "Φ": float(state["Φ"]),
            "λ_entropy": float(state["λ_entropy"]),
            "glyph_bias": float(state["glyph_bias"]),
            "posterior_var": float(state["posterior_var"]),
            "false_positive_shield": float(state["false_positive_shield"]),
            "lorenz": list(state["lorenz"]),
            "trust_history": list(state["trust_history"]),
            "psi_history": list(state["psi_history"]),
            "delta_history": list(state["delta_history"]),
            "phi_history": list(state["phi_history"]),
            "lambda_history": list(state["lambda_history"]),
            "lorenz_history": list(state["lorenz_history"]),
            "velocity": self.get_velocity(entity_id),
            "acceleration": self.get_acceleration(entity_id),
        }

    def evaluate_global_state(self) -> Dict[str, float]:
        """
        System-level trust field summary.
        """
        if not self.global_trust_history:
            return {
                "mean": 0.5,
                "variance": 0.0,
                "latest": 0.5,
                "count": 0.0,
            }

        data = list(self.global_trust_history)
        mean = sum(data) / len(data)
        variance = sum((x - mean) ** 2 for x in data) / len(data)

        return {
            "mean": float(mean),
            "variance": float(variance),
            "latest": float(data[-1]),
            "count": float(len(data)),
        }

    def decay_all(self) -> None:
        for entity_id, state in self.trust_state.items():
            state["T"] *= 0.995
            state["trust_history"].append(float(state["T"]))
            self.global_trust_history.append(float(state["T"]))

    def get_factors(self) -> Dict[str, float]:
        """
        Returns full diagnostic factor dictionary for plotting/inspection.
        """
        bayes = self.last_components.get("bayes", 0.5)
        resonance = self.last_components.get("resonance", 0.0)
        attenuation = self.last_components.get("attenuation", 1.0)

        entropy = self.last_lorenz
        curvature = abs(resonance - bayes) * 0.5
        drift = abs(1 - attenuation)
        shield = 0.9 if attenuation > 0.5 else 0.8
        variance = 0.05 + abs(bayes * 0.02)

        return {
            "bayes": float(bayes),
            "resonance": float(resonance),
            "attenuation": float(attenuation),
            "entropy": float(entropy),
            "curvature": float(curvature),
            "drift": float(drift),
            "shield": float(shield),
            "variance": float(variance),
        }