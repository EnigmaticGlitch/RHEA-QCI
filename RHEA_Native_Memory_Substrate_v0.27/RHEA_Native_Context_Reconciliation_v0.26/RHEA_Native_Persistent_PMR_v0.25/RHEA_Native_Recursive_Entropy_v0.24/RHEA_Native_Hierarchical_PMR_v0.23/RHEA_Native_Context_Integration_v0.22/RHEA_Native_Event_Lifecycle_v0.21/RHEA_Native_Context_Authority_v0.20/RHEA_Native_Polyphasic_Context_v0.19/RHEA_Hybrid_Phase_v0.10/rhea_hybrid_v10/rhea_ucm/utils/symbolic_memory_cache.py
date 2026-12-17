# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║ ⧈ ZADEIAN–RHEA Sentinel Λ-Core · Symbolic Memory Cache (Λ-Class Rewrite)    ║
# ║ ⧈ File: /rhea_ucm/utils/symbolic_memory_cache.py                             ║
# ║ ⧈ Tier: Sovereign Λ-Class · Glyphset: ♇ΨΔΦ⧈                                 ║
# ║ ⧈ Description: Lorenz-Stabilized Symbolic Working Memory for Trust & Entropy ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import os
import sys
import time
import math
import hashlib
import threading
import random
from typing import Union, Optional, Dict, List
from collections import deque

from rhea_ucm.utils.core.moniker_signatures import glyph_log
from rhea_ucm.utils.lorenz_sealer import LorenzSealer


if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


class SymbolicMemoryCache:
    MAX_GLYPH_BIAS = 0.25

    def __init__(self, maxlen=512):
        self.cache = deque(maxlen=maxlen)
        self.symbolic_map: Dict[str, dict] = {}

        self._lock = threading.RLock()

        # Lorenz (aligned to system sealer)
        self.sealer = LorenzSealer()
        self._lorenz_state = [1.0, 1.0, 1.0]

        # Dynamics
        self.smoothing_factor = 0.12
        self.false_positive_shield = 1.0
        self.decay_rate = 0.002  # NEW: memory decay

        glyph_log("memory_init", "Λ-Symbolic Memory Core Online", glyph="⧈")

    # ======================================================================
    # INTERNAL
    # ======================================================================

    def _lorenz_step(self, dt=0.01):
        """
        Hybrid Lorenz:
        - local continuity
        - seeded by system sealer
        """
        x, y, z = self._lorenz_state

        σ, ρ, β = 10.0, 28.0, 8/3

        dx = σ * (y - x)
        dy = x * (ρ - z) - y
        dz = x * y - β * z

        x += dx * dt
        y += dy * dt
        z += dz * dt

        # inject system entropy phase
        try:
            phase = self.sealer.peek_entropy()  # non-invasive read
            x += phase * 0.01
        except Exception:
            pass

        self._lorenz_state = [x, y, z]

        return math.tanh(abs(x)*0.1 + abs(y)*0.05 + abs(z)*0.03)

    def _cross_hash(self, entry_str: str):
        sha = hashlib.sha256(entry_str.encode()).hexdigest()
        blake = hashlib.blake2s(entry_str.encode()).hexdigest()

        # add runtime salt
        salt = hex(id(self))[-6:]
        return sha + blake + salt

    def _glyph_resonance(self, glyph: str):
        table = {
            "Ψ": 1.00,
            "Δ": 1.15,
            "Φ": 0.90,
            "♇": 1.25,
            "⧈": 1.35,
            "⚡": 1.10,
            "⚖": 0.85,
            "⸸": 0.70,
        }
        return table.get(glyph, 1.0)

    def _apply_decay(self):
        """
        Soft decay across memory — keeps system adaptive.
        """
        now = time.time()

        for entry in self.cache:
            age = now - entry["timestamp"]
            decay = math.exp(-self.decay_rate * age)

            entry["score"] *= decay
            entry["scf"] *= decay

    # ======================================================================
    # PUBLIC
    # ======================================================================

    def store(self, score: Union[float, str], glyph: str = "Ψ"):
        with self._lock:
            timestamp = time.time()

            try:
                score = float(score)
            except Exception:
                score = 0.0

            lorenz_tension = self._lorenz_step()
            glyph_bias = self._glyph_resonance(glyph)

            scf = max(0.0, min(1.0, glyph_bias * (1 - lorenz_tension)))

            smooth_score = (1 - self.smoothing_factor) * score + self.smoothing_factor * scf

            entry_str = f"{smooth_score}-{glyph}-{timestamp}-{lorenz_tension}"
            tag = self._cross_hash(entry_str)

            entry = {
                "timestamp": timestamp,
                "glyph": glyph,
                "score": round(smooth_score, 5),
                "scf": round(scf, 5),
                "lorenz": round(lorenz_tension, 5),
                "tag": tag,
            }

            self.cache.append(entry)
            self.symbolic_map[tag] = entry

            # apply decay lazily
            if len(self.cache) % 16 == 0:
                self._apply_decay()

            glyph_log(
                "symbolic",
                f"Λ Store [{glyph}] score={entry['score']} scf={entry['scf']} lz={entry['lorenz']}",
                glyph=glyph,
            )

            return tag

    def recall_recent(self, n=10):
        with self._lock:
            return list(self.cache)[-n:]

    def recall_by_glyph(self, glyph):
        with self._lock:
            return [e for e in self.cache if e["glyph"] == glyph]

    def retrieve(self, glyph=None, tag=None):
        with self._lock:
            if tag is not None:
                return self.symbolic_map.get(tag)

            if glyph is not None:
                entries = self.recall_by_glyph(glyph)
                return entries[-1] if entries else None

            return None

    # ======================================================================
    # METRICS
    # ======================================================================

    def trust_weight(self):
        with self._lock:
            if not self.cache:
                return 0.0

            weights = [e["score"] * e["scf"] for e in self.cache]
            return round(sum(weights) / len(weights), 5)

    def entropy_variance(self):
        with self._lock:
            if len(self.cache) < 2:
                return 0.0

            scores = [e["score"] for e in self.cache]
            μ = sum(scores) / len(scores)
            var = sum((s - μ) ** 2 for s in scores) / len(scores)

            return round(var, 6)

    # ======================================================================
    # RESET
    # ======================================================================

    def clear(self):
        with self._lock:
            self.cache.clear()
            self.symbolic_map.clear()
            self._lorenz_state = [1.0, 1.0, 1.0]

            glyph_log("reset", "Λ-Symbolic Memory Cache Reset", glyph="Δ")


# ============================================================================
# SELF TEST
# ============================================================================
if __name__ == "__main__":
    sm = SymbolicMemoryCache()

    for _ in range(12):
        sm.store(random.uniform(0.4, 1.0), glyph=random.choice(["Ψ", "Δ", "Φ", "⧈"]))
        time.sleep(0.05)

    print("Recent:", sm.recall_recent())
    print("Trust Weight:", sm.trust_weight())
    print("Entropy Variance:", sm.entropy_variance())