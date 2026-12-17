# -*- coding: utf-8 -*-
# ╔══════════════════════════════════════════════════════════════════════════════╗
# ⌬ RHEA-UCM Canonical Grammar / Operator Substrate
# ⌬ File: rhea_ucm/language/grammar.py
# ⌬ Tier: Sovereign · Canonical Math Layer
# ⌬ Description: Bounded trust, asymmetric entropy, PMR, recursion, and optional Λ
# ╚══════════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, float(value)))


def _safe_logit(p: float) -> float:
    p = _clamp(p, 1e-12, 1.0 - 1e-12)
    return math.log(p / (1.0 - p))


def _safe_sigmoid(x: float) -> float:
    x = float(x)
    if x >= 0:
        z = math.exp(-min(x, 60.0))
        return 1.0 / (1.0 + z)
    z = math.exp(min(x, 60.0))
    return z / (1.0 + z)


@dataclass
class GrammarState:
    last_psi: float = 0.0
    last_delta: float = 0.0

    trust_floor: float = 0.5238818643275749
    trust_anchor: float = 0.643333
    entropy_anchor: float = 0.226667
    phase_anchor: float = 0.5

    recursion_depth_cap: int = 16
    trace: List[Dict[str, float]] = field(default_factory=list)


class Grammar:
    """
    Canonical RHEA operator substrate.

    Stable default core:
        Psi
        Delta
        Equilibrium
        Recursion
        TrustBounded / TrustLatent
        TrustGain / TrustLoss
        EntropyClass
        Health
        Bayes
        PMR

    Experimental / non-default:
        Lambda
        any future clocking / ternary / IC-linked extensions
    """

    def __init__(self, state: GrammarState | None = None, experimental_mode: bool = False) -> None:
        self.state = state or GrammarState()
        self.experimental_mode = bool(experimental_mode)

    # ------------------------------------------------------------------
    # Primary stable symbolic operators
    # ------------------------------------------------------------------

    def Psi(self, x: Any, gain: float = 1.0) -> float:
        raw = float(x) if isinstance(x, (int, float)) else 1.0

        # Deterministic binary-runtime-safe pulse:
        # no clocking, no ternary branch, no Gallois dependence.
        psi = (float(gain) * raw) * 0.85 + (self.state.last_psi * 0.15)

        self.state.last_psi = psi
        self._trace("Psi", psi=psi)
        return psi

    def Delta(self, x: Any, prev: float | None = None, curvature: bool = True) -> float:
        val = float(x) if isinstance(x, (int, float)) else 0.0

        if prev is None:
            delta = abs(val - self.state.last_psi)
        elif curvature:
            delta = abs(val - 2.0 * float(prev) + self.state.last_delta)
        else:
            delta = abs(val - float(prev))

        delta = max(0.0, delta)
        self.state.last_delta = delta
        self._trace("Delta", delta=delta)
        return delta

    def Equilibrium(self, x: Any, y: Any = None, balance: float = 0.5) -> Any:
        if y is None:
            y = x

        try:
            x_f = float(x)
            y_f = float(y)
        except Exception:
            return (x, y)

        w1 = _clamp(balance, 0.0, 1.0)
        w2 = 1.0 - w1
        phi = (x_f * w1) + (y_f * w2)

        self._trace("Equilibrium", phi=phi)
        return phi

    def Recursion(self, x: Any, depth: int = 1) -> Any:
        depth = max(0, min(int(depth), self.state.recursion_depth_cap))
        if depth <= 0:
            return x

        if isinstance(x, (int, float)):
            return self.Recursion(self.Psi(x), depth - 1)

        if isinstance(x, Mapping):
            return {k: self.Recursion(v, depth - 1) for k, v in x.items()}

        if isinstance(x, (list, tuple)):
            return type(x)(self.Recursion(v, depth - 1) for v in x)

        return x

    # ------------------------------------------------------------------
    # Experimental / non-default operator surface
    # ------------------------------------------------------------------

    def Lambda(self, x: Any, balance: float = 0.65) -> float:
        """
        Optional symbolic composite operator.

        Present, but intentionally not part of the stable default execution path.
        Meant for further testing prior to any broader binary-runtime integration.
        """
        if not self.experimental_mode:
            raise PermissionError("Lambda is disabled in stable binary mode.")

        psi = self.Psi(x)
        delta = self.Delta(psi)
        phi = self.Equilibrium(psi, delta, balance=balance)
        out = 0.5 * psi + 0.5 * float(phi)

        self._trace("Lambda", lambda_out=out)
        return out

    # ------------------------------------------------------------------
    # Trust and entropy helpers
    # ------------------------------------------------------------------

    def TrustBounded(self, latent_u: float) -> float:
        return _safe_sigmoid(float(latent_u))

    def TrustLatent(self, trust_t: float) -> float:
        return _safe_logit(float(trust_t))

    def TrustGain(self, trust_t: float, amount: float = 0.01) -> float:
        return _clamp(float(trust_t) + float(amount), self.state.trust_floor, 1.0)

    def TrustLoss(self, trust_t: float, amount: float = 0.02) -> float:
        return _clamp(float(trust_t) - float(amount), 0.0, 1.0)

    def EntropyClass(self, delta: float) -> str:
        d = float(delta)
        if d < 0.15:
            return "stable"
        if d < 0.40:
            return "drift"
        if d < 0.65:
            return "disturbance"
        return "spike"

    def Health(self, trust_t: float, delta: float) -> float:
        # Entropy asymmetrically degrades health.
        return _clamp((1.0 - _clamp(delta, 0.0, 1.0)) * _clamp(trust_t, 0.0, 1.0), 0.0, 1.0)

    # ------------------------------------------------------------------
    # Bayesian + PMR
    # ------------------------------------------------------------------

    def Bayes(self, mu0: float, sigma0: float, x_bar: float, sigma: float) -> float:
        sigma_sq = max(float(sigma) ** 2, 1e-12)
        sigma0_sq = max(float(sigma0) ** 2, 1e-12)
        return (sigma_sq * float(mu0) + sigma0_sq * float(x_bar)) / (sigma_sq + sigma0_sq)

    def PMR(
        self,
        psi: float,
        phi: float,
        delta: float,
        trust_t: float,
        mu: float,
        sigma: float,
    ) -> float:
        """
        Canonical PMR operator.

        Stable binary path:
        - bounded trust
        - asymmetric entropy pressure
        - no ternary/clocking dependency
        """
        tau = _clamp(trust_t, 0.0, 1.0)
        delta = max(0.0, float(delta))

        new_val = (float(psi) * (1.0 - min(delta, 1.0)) + float(phi) * min(delta, 1.0)) * (tau + 0.01)
        new_val += self.Bayes(mu, sigma, psi, sigma)

        self._trace("PMR", pmr=new_val)
        return new_val

    # ------------------------------------------------------------------
    # Trace
    # ------------------------------------------------------------------

    def _trace(self, op: str, **values: float) -> None:
        item = {"op": op}
        item.update({k: float(v) for k, v in values.items()})
        self.state.trace.append(item)
        if len(self.state.trace) > 4096:
            del self.state.trace[:-4096]


if __name__ == "__main__":
    g = Grammar()
    x = g.Psi(1.0)
    d = g.Delta(x)
    phi = g.Equilibrium(x, d)
    print(
        {
            "Psi": x,
            "Delta": d,
            "Phi": phi,
            "PMR": g.PMR(x, phi, d, 0.87, 0.30, 0.05),
        }
    )