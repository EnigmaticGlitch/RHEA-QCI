# -*- coding: utf-8 -*-
# ╔═══════════════════════════════════════════════════════════════════════════════════════════════╗
# ║ ⌬ ZADEIAN-RHEA Sentinel · RHEAInterpreter (Canonical Spine Compatibility Wrapper)            ║
# ║ ⌬ File: rhea_ucm/interpreter.py                                                               ║
# ║ ⌬ Tier: Sovereign · Stable-by-Default / Experimental-by-Policy                                ║
# ║ ⌬ Description: Sentinel-compatible wrapper over canonical rum_grammar / grammar / interpreter ║
# ║ ⌬ Notes:                                                                                      ║
# ║    • Preserves full live API expected by Sentinel / RTS / BehavioralMonitor callers           ║
# ║    • Preserves interpreter-owned secure storage by default                                    ║
# ║    • Adds explicit control so embedded RTS/scanner callers can disable duplicate              ║
# ║      interpreter-owned secure-store side effects without removing the feature globally        ║
# ║    • Backward compatible: default behavior remains unchanged                                  ║
# ╚═══════════════════════════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import math
import os
import sys
from collections import deque
from dataclasses import asdict
from typing import Any, Dict, Optional

import numpy as np

try:
    import torch
except ImportError:
    torch = None

# Canonical language spine
from rhea_ucm.language.rhea_interpreter import RHEAInterpreter as CanonicalRHEAInterpreter
from rhea_ucm.language.grammar import GrammarState

# Sentinel authorities / runtime integrations
from rhea_ucm.utils.memory_manager import MemoryManager
from rhea_ucm.utils.lorenz_sealer import LorenzSealer
from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.logging_setup import setup_logger


# ────────────────────────────── BASE PATH HANDLING ──────────────────────────────
if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class RHEAInterpreter:
    """
    Sentinel-compatible interpreter wrapper.

    Preserves the live API expected by:
      • SentinelManager
      • BehavioralMonitor
      • Benchmark / RTS / Evolution / real_time_loop callers

    Canonical core:
      • rhea_ucm.language.rum_grammar
      • rhea_ucm.language.grammar
      • rhea_ucm.language.rhea_interpreter

    Stable mode is default.
    Experimental glyphs / Lambda-path remain opt-in only.

    Security / storage notes:
      • Interpreter-owned secure storage is preserved by default.
      • Embedded callers may explicitly disable interpreter-owned secure storage
        to avoid duplicate substrate activation when an outer authority (e.g. RTS)
        already owns the live memory path.
      • This does NOT remove secure storage capability; it only makes ownership
        explicit and caller-controlled.
    """

    def __init__(
        self,
        log_dir: str = "logs",
        experimental_mode: bool = False,
        secure_store_enabled: bool = True,
        memory_manager: Optional[MemoryManager] = None,
    ):
        self.log_dir = log_dir
        self.logger = setup_logger("RHEAInterpreter", log_dir)

        self.experimental_mode = bool(experimental_mode)
        self.secure_store_enabled = bool(secure_store_enabled)

        # Production authorities remain external:
        # - MemoryManager / QuantumMemoryFabric for secure storage
        # - LorenzSealer for live entropy phase contribution
        #
        # Backward compatibility:
        #   If no memory manager is supplied, preserve legacy behavior by
        #   instantiating an interpreter-local MemoryManager.
        # Hardening:
        #   Embedded callers may provide their own authority or disable
        #   interpreter-owned secure storage while retaining all other features.
        self.memory_manager = memory_manager if memory_manager is not None else MemoryManager()
        self.lorenz = LorenzSealer()

        # Canonical execution core
        self.core = CanonicalRHEAInterpreter(
            log_dir=self.log_dir,
            experimental_mode=self.experimental_mode,
        )

        # Seed grammar state from canonical interpreter state so wrapper behavior
        # stays synchronized with canonical state.
        self.core.grammar.state = GrammarState(
            last_psi=self.core.state.Ψ,
            last_delta=self.core.state.Δ,
            trust_floor=self.core.grammar.state.trust_floor,
            trust_anchor=self.core.grammar.state.trust_anchor,
            entropy_anchor=self.core.grammar.state.entropy_anchor,
            phase_anchor=self.core.grammar.state.phase_anchor,
            recursion_depth_cap=self.core.grammar.state.recursion_depth_cap,
            trace=self.core.grammar.state.trace,
        )

        # Compatibility tracking
        self.signal_log: deque[float] = deque(maxlen=4096)
        self.entropy_log: deque[float] = deque(maxlen=4096)
        self.learning_log: deque[float] = deque(maxlen=4096)

        self.phase: float = 0.0
        self.curvature: float = 0.0
        self.drift: float = 0.5
        self.cycles: int = 0
        self.learning_rate: float = 0.05

        glyph_log(
            "init",
            (
                "🧠 RHEAInterpreter wrapper online | "
                f"mode={'EXPERIMENTAL' if self.experimental_mode else 'STABLE'} | "
                f"secure_store={'ON' if self.secure_store_enabled else 'OFF'}"
            ),
            glyph="Ψ",
        )
        self.logger.info(
            "RHEAInterpreter compatibility wrapper initialized. "
            f"secure_store_enabled={self.secure_store_enabled}"
        )

    # ─────────────────────────────────────────────────────────────────────────────
    # DEVICE / STORAGE
    # ─────────────────────────────────────────────────────────────────────────────
    @property
    def device(self) -> str:
        return "cuda" if (torch is not None and torch.cuda.is_available()) else "cpu"

    def _secure_store_float(self, value: float) -> None:
        """
        Interpreter-owned secure storage path.

        Preserved by default for backward compatibility.
        Embedded callers may disable this path explicitly when an outer runtime
        already owns secure live storage and duplicate writes would be wasteful.
        """
        if not self.secure_store_enabled:
            return

        if self.memory_manager is None:
            self.logger.warning("[Memory] secure_store skipped: no memory manager available.")
            return

        try:
            self.memory_manager.secure_store(float(value))
        except Exception as e:
            self.logger.error(f"[Memory] secure_store failed: {e}")

    def set_secure_store_enabled(self, enabled: bool) -> None:
        """
        Runtime control for interpreter-owned secure storage.

        This preserves full feature capability while allowing outer orchestration
        layers to make ownership explicit.
        """
        self.secure_store_enabled = bool(enabled)
        glyph_log(
            "adaptive",
            f"Interpreter secure_store {'enabled' if self.secure_store_enabled else 'disabled'}",
            glyph="♻",
        )

    def attach_memory_manager(self, memory_manager: MemoryManager) -> None:
        """
        Attach or replace the interpreter-owned memory authority.

        Useful for embedded environments that want shared storage authority
        without changing interpreter behavior surfaces.
        """
        self.memory_manager = memory_manager
        glyph_log("signal", "Interpreter memory manager attached", glyph="Ψ")

    # ─────────────────────────────────────────────────────────────────────────────
    # CANONICAL EXPRESSION BRIDGE
    # ─────────────────────────────────────────────────────────────────────────────
    def execute(self, expr: str) -> Any:
        """
        Pass-through for canonical RUM execution.
        """
        return self.core.execute(expr)

    def parse(self, expr: str) -> Any:
        return self.core.parse(expr)

    def inspect_state(self) -> Dict[str, Any]:
        return self.core.inspect_state()

    def save_state(self) -> None:
        self.core.save_state()

    # ─────────────────────────────────────────────────────────────────────────────
    # COMPATIBILITY METHODS EXPECTED BY SENTINEL
    # ─────────────────────────────────────────────────────────────────────────────
    def psi(self) -> float:
        """
        Stable default signal generator.

        Uses:
          • bounded stochastic input
          • optional Lorenz phase influence
          • canonical Ψ execution path

        Security / storage:
          • interpreter-owned secure storage remains available and ON by default
          • callers may explicitly disable it if outer orchestration already owns
            live secure storage
        """
        raw = (
            float(torch.rand(1, device="cuda").item())
            if self.device == "cuda"
            else float(np.random.rand())
        )

        try:
            lorenz_term = float(self.lorenz.next_phase_value())
        except Exception:
            lorenz_term = raw

        # Stable binary-safe mix:
        # Lorenz allowed as live entropy contribution, but no Gallois / ternary dependence.
        seed_signal = 0.72 * raw + 0.28 * lorenz_term
        psi_val = float(self.core.execute(f"Ψ({seed_signal:.12f})"))

        self.core.state.signal = psi_val
        self.signal_log.append(psi_val)
        self.cycles += 1

        self._secure_store_float(psi_val)
        glyph_log("psi", f"Ψ={psi_val:.6f}", glyph="Ψ")
        return psi_val

    def delta(self, new_val: float) -> float:
        """
        Compatibility Δ call.
        Uses canonical Δ and maintains wrapper curvature bookkeeping.
        """
        if self.signal_log:
            prev = self.signal_log[-1]
            delta_val = float(self.core.execute(f"Δ({float(new_val):.12f}, {float(prev):.12f})"))
        else:
            delta_val = float(self.core.execute(f"Δ({float(new_val):.12f})"))

        self.core.state.Δ = delta_val
        self.curvature = delta_val
        self.entropy_log.append(delta_val)

        glyph_log("delta", f"Δ={delta_val:.6f}", glyph="Δ")
        return delta_val

    def reg(self, x: float) -> float:
        """
        Compatibility Φ regulation call.
        Uses canonical equilibrium rather than bespoke divergent regulation.
        """
        phi_val = float(self.core.execute(f"Φ({float(x):.12f}, {float(self.core.state.Φ):.12f})"))
        self.core.state.Φ = phi_val
        glyph_log("phi", f"Φ={phi_val:.6f}", glyph="Φ")
        return phi_val

    def bayes(self, value: float) -> float:
        """
        Compatibility Bayesian channel.
        Returns a likelihood-like score while also updating canonical μ.
        """
        x = float(value)
        mu = float(self.core.state.μ)
        sigma = max(float(self.core.state.σ), 1e-6)

        z = (x - mu) / sigma
        likelihood = math.exp(-0.5 * z * z)

        # Update canonical μ using canonical Bayesian helper path.
        updated_mu = float(self.core.execute(f"⧊({x:.12f}, {sigma:.12f})"))

        # Maintain wrapper drift as a soft resonance/bayes mixture for compatibility.
        self.drift = max(0.0, min(1.0, 0.88 * self.drift + 0.12 * likelihood))

        glyph_log(
            "bayesian",
            f"Bayes: x={x:.6f} | L={likelihood:.6f} | μ→{updated_mu:.6f}",
            glyph="⧊",
        )
        return likelihood

    def adaptive_learning(self, score: float) -> float:
        """
        Compatibility adaptive learning channel.
        Kept external to canonical grammar because this is caller-facing behavior control,
        not core symbolic semantics.
        """
        err = 0.8 - float(score)
        self.learning_rate += 0.015 * err
        self.learning_rate = float(max(0.01, min(1.0, self.learning_rate)))
        self.learning_log.append(self.learning_rate)

        glyph_log(
            "adaptive",
            f"learning_rate={self.learning_rate:.6f} | error={err:.6f}",
            glyph="♻",
        )
        return self.learning_rate

    def emergent_behavior(self) -> float:
        """
        Compatibility helper for SentinelManager.
        Computes a lightweight emergent value from recent canonical Ψ history.
        """
        if not self.signal_log:
            return 0.0

        window = list(self.signal_log)[-8:]
        emergent_val = float(sum(window) / len(window))

        glyph_log("emergent", f"Emergent={emergent_val:.6f}", glyph="✫")
        return emergent_val

    def step(self) -> Dict[str, float]:
        """
        Compatibility step API.
        Returns the same style of dict expected by live visual / loop callers.
        """
        psi_val = self.psi()
        delta_val = self.delta(psi_val)
        phi_val = self.reg(psi_val)
        bayes_val = self.bayes(psi_val)
        learn_val = self.adaptive_learning(phi_val)

        # Soft wrapper phase bookkeeping for legacy visual consumers.
        self.phase = 0.92 * self.phase + 0.08 * psi_val

        out = {
            "psi": float(psi_val),
            "delta": float(delta_val),
            "phi": float(phi_val),
            "bayes": float(bayes_val),
            "learning": float(learn_val),
            "phase": float(self.phase),
            "curvature": float(self.curvature),
            "drift": float(self.drift),
            "cycles": int(self.cycles),
        }

        glyph_log(
            "step",
            f"step Ψ={out['psi']:.5f} Δ={out['delta']:.5f} Φ={out['phi']:.5f}",
            glyph="⌬",
        )
        return out

    # ─────────────────────────────────────────────────────────────────────────────
    # CONVENIENCE / DEBUG
    # ─────────────────────────────────────────────────────────────────────────────
    def get_state_snapshot(self) -> Dict[str, Any]:
        """
        Combined wrapper + canonical state snapshot for diagnostics.
        """
        return {
            "wrapper": {
                "phase": self.phase,
                "curvature": self.curvature,
                "drift": self.drift,
                "cycles": self.cycles,
                "learning_rate": self.learning_rate,
                "experimental_mode": self.experimental_mode,
                "secure_store_enabled": self.secure_store_enabled,
                "has_memory_manager": self.memory_manager is not None,
            },
            "canonical": asdict(self.core.state),
        }

    def repl(self) -> None:
        """
        Delegate to canonical REPL.
        """
        self.core.repl()