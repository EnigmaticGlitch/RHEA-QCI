# -*- coding: utf-8 -*-
# ════════════════════════════════════════════════════════════════════════════════
# ⌬ ZADEIAN-RHEA Sentinel v5.2 · Quantum Memory Fabric (SOVEREIGN HARDENED++)
# ⌬ File: /rhea_ucm/utils/core/quantum_memory_fabric.py
# ⌬ AES + Lorenz Entropy · Versioned Keys · Replay Safe · Reseal-Enforced
# ⌬ Update:
# ⌬   • Restores public rotate_keys() compatibility expected by MemoryManager
# ⌬   • Preserves all existing security, hardening, reseal, and versioned-key behavior
# ⌬   • Adds safe lifecycle helpers without removing any prior functionality
# ════════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import os
import sys
import hashlib
import time
import secrets
import threading
from collections import deque
from typing import Any, Dict, Optional, Tuple

from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
import math

from rhea_ucm.utils.lorenz_sealer import LorenzSealer
from rhea_ucm.utils.core.moniker_signatures import glyph_log

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


class QuantumMemoryFabric:
    def __init__(self, emergency_wipe_callback=None):
        self._lock = threading.RLock()

        glyph_log("debug", f"QMF initialized from: {__file__}", glyph="🔍")

        self.sealer = LorenzSealer()
        self.wipe_callback = emergency_wipe_callback

        # ─────────────────────────────
        # SECURITY CONFIG
        # ─────────────────────────────
        self._security_params = {
            "key_rotation_interval": 300,
            "entropy_threshold": 0.85,
            "memory_max": 5000,
            "memory_ttl": 600,
            "max_key_versions": 8,
        }

        # ─────────────────────────────
        # KEY MANAGEMENT (VERSIONED)
        # ─────────────────────────────
        self.key_registry: Dict[int, RHEACryptoMethod] = {}
        self.key_order = deque()
        self.current_key_id: Optional[int] = None
        self.last_rotation: float = 0.0

        self._rotate_key(initial=True)

        # ─────────────────────────────
        # MEMORY
        # ─────────────────────────────
        self.memory: Dict[str, Dict[str, Any]] = {}

        # ─────────────────────────────
        # ENTROPY TRACKING
        # ─────────────────────────────
        self.entropy_window: list[float] = []

    # ╔════════════════════════════════════════════════════════════╗
    # KEY MANAGEMENT
    # ╚════════════════════════════════════════════════════════════╝

    def _rotate_key(self, initial: bool = False) -> int:
        with self._lock:
            key_id = max(time.time_ns(), (self.current_key_id or 0) + 1)
            key = RHEACryptoMethod()

            self.key_registry[key_id] = key
            self.key_order.append(key_id)
            self.current_key_id = key_id

            # Enforce max key history
            while len(self.key_order) > self._security_params["max_key_versions"]:
                old_id = self.key_order.popleft()
                self.key_registry.pop(old_id).close()

            self.last_rotation = time.time()

            if not initial:
                glyph_log("entropy", f"AES key rotated (id={key_id})", glyph="♻")

            return key_id

    def rotate_keys(self) -> int:
        """
        Public compatibility surface expected by MemoryManager and other runtime
        modules. Preserves existing versioned rotation semantics and logging.
        """
        return self._rotate_key(initial=False)

    def _check_rotation_needed(self) -> None:
        if (time.time() - self.last_rotation) > self._security_params["key_rotation_interval"]:
            self._rotate_key()

    def get_current_key_id(self) -> Optional[int]:
        with self._lock:
            return self.current_key_id

    def get_key_version_count(self) -> int:
        with self._lock:
            return len(self.key_order)

    # ╔════════════════════════════════════════════════════════════╗
    # AES CORE
    # ╚════════════════════════════════════════════════════════════╝

    def encrypt(self, data: bytes) -> bytes:
        with self._lock:
            self._check_rotation_needed()
            kid = self.current_key_id
            return kid.to_bytes(8, "big") + self.key_registry[kid].seal(data, context=str(kid), purpose="qmf/direct")

    def decrypt(self, payload: bytes) -> bytes:
        try:
            with self._lock:
                kid = int.from_bytes(payload[:8], "big")
                return self.key_registry[kid].open(payload[8:], context=str(kid), purpose="qmf/direct")
        except Exception:
            return b""

    def encrypt_in_use(self, data: bytes) -> Tuple[bytes, bytes]:
        if not isinstance(data, (bytes, bytearray)):
            raise TypeError("expected bytes")
        with self._lock:
            self._check_rotation_needed()
            kid = self.current_key_id
            ref = secrets.token_hex(32)
            record = self.key_registry[kid].seal(bytes(data), context=ref, purpose="qmf/in-use")
            self.memory[ref] = {"key_id": kid, "ciphertext": record, "timestamp": time.time()}
            self._prune_memory()
            return record, ref.encode()

    def decrypt_in_use(self, ref_key_bytes: bytes) -> bytes:
        try:
            with self._lock:
                ref = ref_key_bytes.decode()
                record = self.memory[ref]
                if time.time() - record["timestamp"] > self._security_params["memory_ttl"]:
                    del self.memory[ref]
                    return b""
                return self.key_registry[record["key_id"]].open(record["ciphertext"], context=ref, purpose="qmf/in-use")
        except Exception:
            return b""

    def clear_memory(self) -> None:
        with self._lock:
            self.memory.clear()
            glyph_log("memory", "QMF in-use memory cleared", glyph="♻")

    # ╔════════════════════════════════════════════════════════════╗
    # MEMORY CONTROL
    # ╚════════════════════════════════════════════════════════════╝

    def _prune_memory(self) -> None:
        if len(self.memory) <= self._security_params["memory_max"]:
            return

        oldest = sorted(self.memory.items(), key=lambda x: x[1]["timestamp"])[:100]
        for k, _ in oldest:
            self.memory.pop(k, None)

        glyph_log("memory", "Pruned memory cache", glyph="♻")

    # ╔════════════════════════════════════════════════════════════╗
    # ENTROPY DRIFT + RESEAL
    # ╚════════════════════════════════════════════════════════════╝

    def update_entropy(self, new_val: float) -> None:
        with self._lock:
            try:
                value = float(new_val)
            except Exception:
                return

            if not math.isfinite(value):
                raise ValueError("nonfinite entropy")
            self.entropy_window.append(value)
            if len(self.entropy_window) > 30:
                self.entropy_window.pop(0)

            self._check_entropy_drift()

    def _check_entropy_drift(self) -> None:
        if len(self.entropy_window) < 5:
            return

        drift = sum(abs(self.entropy_window[-1] - v) for v in self.entropy_window[-5:]) / 5.0

        if drift > 1.5:
            self._force_reseal(f"drift={drift:.3f}")

    def _force_reseal(self, reason: str) -> None:
        with self._lock:
            glyph_log("reseal", f"Reseal triggered: {reason}", glyph="☣")

            self.memory.clear()
            self._rotate_key(initial=False)
            self.sealer.boot()

            if self.wipe_callback:
                try:
                    self.wipe_callback(reason=reason)
                except Exception:
                    pass

    def force_reseal(self, reason: str = "manual") -> None:
        """
        Public compatibility hook for explicit reseal requests.
        """
        self._force_reseal(reason)

    # ╔════════════════════════════════════════════════════════════╗
    # SYMBOLIC HOOK
    # ╚════════════════════════════════════════════════════════════╝

    def store_symbolic_trigger(self, trigger_vector: dict) -> None:
        try:
            from rhea_ucm.utils.symbolic_memory_cache import symbolic_cache
            symbolic_cache.store(trigger_vector)
            glyph_log("symbolic", f"Stored trigger: {trigger_vector}", glyph="♇")
        except Exception as e:
            glyph_log("error", f"Symbolic trigger failed: {e}", glyph="⸸")

    # ╔════════════════════════════════════════════════════════════╗
    # STATE / DIAGNOSTICS
    # ╚════════════════════════════════════════════════════════════╝

    def get_state_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "current_key_id": self.current_key_id,
                "key_version_count": len(self.key_order),
                "memory_size": len(self.memory),
                "entropy_window": list(self.entropy_window),
                "last_rotation": self.last_rotation,
                "security_params": dict(self._security_params),
            }