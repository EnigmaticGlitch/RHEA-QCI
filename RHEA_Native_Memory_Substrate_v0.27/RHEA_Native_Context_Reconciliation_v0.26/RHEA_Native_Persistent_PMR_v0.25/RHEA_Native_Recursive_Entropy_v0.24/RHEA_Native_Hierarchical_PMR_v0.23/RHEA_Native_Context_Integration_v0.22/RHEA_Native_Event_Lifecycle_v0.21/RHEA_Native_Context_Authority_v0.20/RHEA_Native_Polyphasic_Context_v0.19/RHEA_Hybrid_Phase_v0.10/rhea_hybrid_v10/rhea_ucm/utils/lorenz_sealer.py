# -*- coding: utf-8 -*-
# ══════════════════════════════════════════════════════════════════════════════════════
# ⌬ ZADEIAN-RHEA Sentinel v5.3 · Lorenz Sealer Chaos Engine (SOVEREIGN HARDENED)
# ⌬ File: /rhea_ucm/utils/lorenz_sealer.py
# ⌬ Tier: Sovereign · Glyphset: Δ♇🧬🌀
# ⌬ Description:
# ⌬   Lorenz Attractor-based Entropic Collapse Simulation & Vault Module
# ⌬   Deterministic fingerprinting + thread-safe stateful phase engine +
# ⌬   Lorenz-derived entropy bytes + replayable state snapshots
# ══════════════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import math
import os
import sys
import hashlib
import threading
from collections import deque
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.core.trust_propagation import publish_trust_frame

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


# ╔═════════════[ Deterministic Seed Mapping ]═════════════╗

def seed_to_xyz(seed: Any, lower: float = -8.0, upper: float = 8.0) -> List[float]:
    """
    Convert a seed into stable Lorenz initial values (x0, y0, z0).

    Supported seed types:
      • bytes
      • int / float
      • str
      • any object coercible to string
    """
    if isinstance(seed, bytes):
        digest = hashlib.sha256(seed).digest()
    else:
        digest = hashlib.sha256(str(seed).encode("utf-8")).digest()

    vals = [
        int.from_bytes(digest[0:8], "big") / 2**64,
        int.from_bytes(digest[8:16], "big") / 2**64,
        int.from_bytes(digest[16:24], "big") / 2**64,
    ]

    return [lower + (upper - lower) * v for v in vals]


# ╔═════════════[ Core Integrator ]═════════════╗

def _lorenz_integrate(
    x: float,
    y: float,
    z: float,
    *,
    steps: int,
    dt: float,
    sigma: float,
    rho: float,
    beta: float,
) -> Tuple[float, float, float]:
    for _ in range(steps):
        dx = sigma * (y - x)
        dy = x * (rho - z) - y
        dz = x * y - beta * z

        x += dx * dt
        y += dy * dt
        z += dz * dt

    return x, y, z


def _lorenz_trace(
    x: float,
    y: float,
    z: float,
    *,
    steps: int,
    dt: float,
    sigma: float,
    rho: float,
    beta: float,
) -> List[Tuple[float, float, float]]:
    out: List[Tuple[float, float, float]] = []
    for _ in range(steps):
        dx = sigma * (y - x)
        dy = x * (rho - z) - y
        dz = x * y - beta * z

        x += dx * dt
        y += dy * dt
        z += dz * dt
        out.append((x, y, z))
    return out


# ╔═════════════[ Canonical Fingerprint Functions ]═════════════╗

def lorenz_fingerprint(
    seed: Any,
    high_precision: bool = False,
    *,
    sigma: float = 10.0,
    rho: float = 28.0,
    beta: float = 8.0 / 3.0,
) -> Tuple[float, float, float]:
    """
    Canonical deterministic Lorenz fingerprint.
    ALL stateless callers should route through this function.
    """
    x, y, z = seed_to_xyz(seed)

    if high_precision:
        steps = 2000
        dt = 0.005
    else:
        steps = 200
        dt = 0.01

    return _lorenz_integrate(
        x, y, z,
        steps=steps,
        dt=dt,
        sigma=sigma,
        rho=rho,
        beta=beta,
    )


def lorenz_fingerprint_scalar(seed: Any, high_precision: bool = False) -> float:
    """
    Map the Lorenz fingerprint to a scalar norm.
    Useful for trust, anomaly, or overlay scoring.
    """
    x, y, z = lorenz_fingerprint(seed, high_precision=high_precision)
    return float(math.sqrt(x * x + y * y + z * z))


def lorenz_fp_fast(seed: Any, steps: int = 200, dt: float = 0.01, sigma: float = 10.0, rho: float = 28.0, beta: float = 8 / 3):
    """
    Fast deterministic compatibility wrapper.
    Preserves old public name while routing through the same canonical path.
    """
    x, y, z = seed_to_xyz(seed)
    return _lorenz_integrate(
        x, y, z,
        steps=steps,
        dt=dt,
        sigma=sigma,
        rho=rho,
        beta=beta,
    )


def lorenz_fp_slow(seed: Any, steps: int = 2000, dt: float = 0.005, sigma: float = 10.0, rho: float = 28.0, beta: float = 8 / 3):
    """
    High-fidelity deterministic compatibility wrapper.
    """
    x, y, z = seed_to_xyz(seed)
    return _lorenz_integrate(
        x, y, z,
        steps=steps,
        dt=dt,
        sigma=sigma,
        rho=rho,
        beta=beta,
    )


def lorenz_trace(
    seed: Any,
    *,
    high_precision: bool = False,
    sigma: float = 10.0,
    rho: float = 28.0,
    beta: float = 8.0 / 3.0,
) -> List[Tuple[float, float, float]]:
    """
    Export full trajectory for diagnostics / plotting / forensic validation.
    """
    x, y, z = seed_to_xyz(seed)

    if high_precision:
        steps = 2000
        dt = 0.005
    else:
        steps = 200
        dt = 0.01

    return _lorenz_trace(
        x, y, z,
        steps=steps,
        dt=dt,
        sigma=sigma,
        rho=rho,
        beta=beta,
    )


def compare_fast_slow(seed: Any) -> Dict[str, Any]:
    """
    Diagnostic helper for quick consistency comparison.
    """
    fast = lorenz_fingerprint(seed, high_precision=False)
    slow = lorenz_fingerprint(seed, high_precision=True)

    fast_norm = float(math.sqrt(sum(v * v for v in fast)))
    slow_norm = float(math.sqrt(sum(v * v for v in slow)))

    return {
        "seed": str(seed),
        "fast": fast,
        "slow": slow,
        "fast_norm": fast_norm,
        "slow_norm": slow_norm,
        "norm_delta": abs(fast_norm - slow_norm),
    }


# ╔═════════════[ Legacy Convenience Export ]═════════════╗

def simulate_lorenz_collapse(entropy: Any):
    """Stateless quick fingerprint for analytics/GUI."""
    return lorenz_fingerprint(entropy)


# ╔═════════════[ Stateful Sealer ]═════════════╗

class LorenzSealer:
    """
    Simulates a chaotic entropy sealer using Lorenz attractor dynamics.
    Provides deterministic fingerprinting, stateful phase stepping,
    entropy-byte derivation, and replayable snapshots.

    Features:
      • Thread-safe state
      • Canonical deterministic seed mapping
      • Bounded trust / entropy logs
      • Lorenz-derived byte stream
      • Snapshot / restore
      • Optional trust bus publication
    """

    def __init__(
        self,
        sigma: float = 10.0,
        rho: float = 28.0,
        beta: float = 8.0 / 3.0,
        *,
        history_maxlen: int = 512,
        publish_to_trust_bus: bool = False,
    ):
        self.params = (sigma, rho, beta)
        self._lock = threading.RLock()

        self.trust_vector = deque(maxlen=history_maxlen)
        self.entropy_log = deque(maxlen=history_maxlen)
        self.phase_log = deque(maxlen=history_maxlen)
        self._publish_to_trust_bus = publish_to_trust_bus

        # deterministic bootstrap
        self._lorenz_state = [0.5, -0.5, 0.75]
        self._last_seed: Optional[Any] = None

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _publish_phase_frame(self, source: str, value: float, glyph: str = "🌀", metadata: Optional[Dict[str, Any]] = None) -> None:
        if not self._publish_to_trust_bus:
            return

        try:
            publish_trust_frame(
                source=source,
                entity_id="lorenz_sealer",
                trust=self.get_entropy_stability(),
                entropy=value,
                delta=0.0,
                phi=value,
                psi=value,
                fingerprint=value,
                glyph=glyph,
                metadata=dict(metadata or {}),
            )
        except Exception as e:
            glyph_log("error", f"LorenzSealer publish failure: {e}", glyph="☣")

    # ------------------------------------------------------------------
    # Stateful core
    # ------------------------------------------------------------------
    def _lorenz_step(self, dt: float = 0.01) -> float:
        """
        Internal Lorenz attractor step.
        Required for RTS loop, fingerprint generation,
        next_phase_value(), and glyphic resonance systems.
        """
        with self._lock:
            x, y, z = self._lorenz_state
            sigma, rho, beta = self.params

            dx = sigma * (y - x)
            dy = x * (rho - z) - y
            dz = x * y - beta * z

            x += dx * dt
            y += dy * dt
            z += dz * dt

            self._lorenz_state = [x, y, z]

            scalar = float(
                math.tanh(abs(x) * 0.1 + abs(y) * 0.05 + abs(z) * 0.03)
            )

            self.phase_log.append(
                {
                    "x": x,
                    "y": y,
                    "z": z,
                    "scalar": scalar,
                    "dt": dt,
                }
            )

            self._publish_phase_frame(
                "lorenz_sealer.step",
                scalar,
                glyph="🌀",
                metadata={"dt": dt, "state": [x, y, z]},
            )

            return scalar

    def reseed(self, seed: Any) -> List[float]:
        """
        Deterministically reseed the internal Lorenz state.
        """
        with self._lock:
            self._last_seed = seed
            self._lorenz_state = seed_to_xyz(seed)
            glyph_log("signal", f"LorenzSealer reseeded from {type(seed).__name__}", glyph="Ψ")
            return list(self._lorenz_state)

    def reset(self, seed: Optional[Any] = None) -> None:
        """
        Reset state and logs. If seed is provided, reseed deterministically.
        """
        with self._lock:
            self.trust_vector.clear()
            self.entropy_log.clear()
            self.phase_log.clear()

            if seed is None:
                self._lorenz_state = [0.5, -0.5, 0.75]
                self._last_seed = None
            else:
                self._last_seed = seed
                self._lorenz_state = seed_to_xyz(seed)

    # ------------------------------------------------------------------
    # Stateless fingerprint interfaces
    # ------------------------------------------------------------------
    def fingerprint_from_entropy(self, entropy: Any, high_precision: bool = False):
        with self._lock:
            fp = lorenz_fingerprint(entropy, high_precision=high_precision)
            self.trust_vector.append(lorenz_fingerprint_scalar(entropy, high_precision=high_precision))
            self.entropy_log.append(float(entropy) if isinstance(entropy, (int, float)) else 0.0)
            return fp

    def fingerprint_from_bytes(self, data: bytes, high_precision: bool = False):
        with self._lock:
            fp = lorenz_fingerprint(data, high_precision=high_precision)
            self.trust_vector.append(lorenz_fingerprint_scalar(data, high_precision=high_precision))

            try:
                mean_b = float(np.mean([b for b in data])) if data else 0.0
            except Exception:
                mean_b = 0.0
            self.entropy_log.append(mean_b)
            return fp

    # ------------------------------------------------------------------
    # Entropy generation
    # ------------------------------------------------------------------
    def generate_entropy_bytes(self, size: int = 32, deterministic: bool = False, seed: Any = None) -> bytes:
        """
        Generate entropy bytes.

        deterministic=False:
            Returns OS randomness (production-safe fallback).

        deterministic=True:
            Derives bytes from Lorenz state evolution. If seed is provided,
            reseeds deterministically first.
        """
        if not deterministic:
            return os.urandom(size)

        with self._lock:
            if seed is not None:
                self._lorenz_state = seed_to_xyz(seed)
                self._last_seed = seed

            out = bytearray()
            while len(out) < size:
                scalar = self._lorenz_step()
                state_blob = (
                    f"{self._lorenz_state[0]:.16f}|"
                    f"{self._lorenz_state[1]:.16f}|"
                    f"{self._lorenz_state[2]:.16f}|"
                    f"{scalar:.16f}"
                ).encode("utf-8")
                digest = hashlib.sha256(state_blob).digest()
                out.extend(digest)

            return bytes(out[:size])

    # ------------------------------------------------------------------
    # Stability / lifecycle
    # ------------------------------------------------------------------
    def get_entropy_stability(self) -> float:
        """
        Returns rolling mean of fingerprint norm.
        """
        with self._lock:
            if not self.trust_vector:
                return 0.95
            return float(np.mean(list(self.trust_vector)[-25:]))

    def boot(self):
        """
        Randomizes with an entropy seed for test/demo.
        """
        entropy = np.random.uniform(2.0, 7.0)
        return self.fingerprint_from_entropy(entropy)

    def next_phase_value(self, seed: Any = None):
        """
        Legacy compatibility bridge.
        Provides a deterministic Lorenz step seeded if needed.
        """
        if seed is not None:
            self.reseed(seed)
        return self._lorenz_step()

    # ------------------------------------------------------------------
    # Snapshot / restore
    # ------------------------------------------------------------------
    def get_state_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "params": {
                    "sigma": self.params[0],
                    "rho": self.params[1],
                    "beta": self.params[2],
                },
                "lorenz_state": list(self._lorenz_state),
                "last_seed": self._last_seed,
                "trust_vector": list(self.trust_vector)[-64:],
                "entropy_log": list(self.entropy_log)[-64:],
                "phase_log": list(self.phase_log)[-64:],
                "entropy_stability": self.get_entropy_stability(),
            }

    def set_state_snapshot(self, snapshot: Dict[str, Any]) -> None:
        with self._lock:
            params = snapshot.get("params", {})
            sigma = float(params.get("sigma", self.params[0]))
            rho = float(params.get("rho", self.params[1]))
            beta = float(params.get("beta", self.params[2]))
            self.params = (sigma, rho, beta)

            state = snapshot.get("lorenz_state", [0.5, -0.5, 0.75])
            if isinstance(state, (list, tuple)) and len(state) == 3:
                self._lorenz_state = [float(state[0]), float(state[1]), float(state[2])]
            else:
                self._lorenz_state = [0.5, -0.5, 0.75]

            self._last_seed = snapshot.get("last_seed", None)

            self.trust_vector.clear()
            self.entropy_log.clear()
            self.phase_log.clear()

            for v in snapshot.get("trust_vector", []):
                try:
                    self.trust_vector.append(float(v))
                except Exception:
                    pass

            for v in snapshot.get("entropy_log", []):
                try:
                    self.entropy_log.append(float(v))
                except Exception:
                    pass

            for row in snapshot.get("phase_log", []):
                if isinstance(row, dict):
                    self.phase_log.append(dict(row))

    # ------------------------------------------------------------------
    # Diagnostics
    # ------------------------------------------------------------------
    def get_recent_phase_vector(self, n: int = 16) -> List[float]:
        with self._lock:
            return [float(x["scalar"]) for x in list(self.phase_log)[-n:] if isinstance(x, dict) and "scalar" in x]

    def get_recent_state_vector(self, n: int = 16) -> List[Tuple[float, float, float]]:
        with self._lock:
            out = []
            for row in list(self.phase_log)[-n:]:
                if isinstance(row, dict):
                    out.append(
                        (
                            float(row.get("x", 0.0)),
                            float(row.get("y", 0.0)),
                            float(row.get("z", 0.0)),
                        )
                    )
            return out


# ╔═════════════[ Metadata Declaration for Module ID ]═════════════╗

LorenzSealer.__module__ = "rhea_ucm.utils.lorenz_sealer"