# -*- coding: utf-8 -*-
# ╔══════════════════════════════════════════════════════════════════════════════╗
# ⌬ ZADEIAN-RHEA Sentinel v5.3 · Trust Propagation Spine                        ⌬
# ⌬ File: /rhea_ucm/utils/core/trust_propagation.py                             ⌬
# ⌬ Desc: Canonical end-to-end trust / entropy / glyph propagation bus          ⌬
# ╚══════════════════════════════════════════════════════════════════════════════╝

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Deque, Dict, List, Optional, Tuple

from rhea_ucm.utils.core.moniker_signatures import glyph_log


# ════════════════════════════════════════════════════════════════════════════════
# FRAME
# ════════════════════════════════════════════════════════════════════════════════
@dataclass
class TrustStateFrame:
    source: str
    entity_id: str = "global"
    trust: float = 0.5
    entropy: float = 0.0
    delta: float = 0.0
    phi: float = 0.0
    psi: float = 0.0
    fingerprint: float = 0.0
    glyph: str = "✫"
    timestamp: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def signature(self) -> Tuple[Any, ...]:
        """
        Compact signature for duplicate suppression / storm control.
        """
        return (
            self.source,
            self.entity_id,
            round(float(self.trust), 6),
            round(float(self.entropy), 6),
            round(float(self.delta), 6),
            round(float(self.phi), 6),
            round(float(self.psi), 6),
            round(float(self.fingerprint), 6),
            self.glyph,
        )


# ════════════════════════════════════════════════════════════════════════════════
# BUS
# ════════════════════════════════════════════════════════════════════════════════
class TrustPropagationBus:
    """
    Canonical trust / entropy / glyph propagation spine.

    Design goals:
      • Keep public API simple
      • Preserve synchronous semantics for determinism
      • Add storm protection and diagnostics
      • Avoid holding core lock while invoking subscribers
      • Remain safe under re-entrant publish chains
    """

    def __init__(
        self,
        max_history: int = 2048,
        max_source_history: int = 128,
        max_entity_history: int = 128,
        duplicate_window_s: float = 0.020,
        max_depth: int = 16,
        max_chain_frames: int = 128,
    ):
        self._lock = threading.RLock()

        self._subscribers: Dict[str, Callable[[TrustStateFrame], None]] = {}
        self._history: Deque[TrustStateFrame] = deque(maxlen=max_history)

        self._latest_by_entity: Dict[str, TrustStateFrame] = {}
        self._latest_by_source: Dict[str, TrustStateFrame] = {}

        self._history_by_entity: Dict[str, Deque[TrustStateFrame]] = defaultdict(
            lambda: deque(maxlen=max_entity_history)
        )
        self._history_by_source: Dict[str, Deque[TrustStateFrame]] = defaultdict(
            lambda: deque(maxlen=max_source_history)
        )

        self._publish_count = 0
        self._subscriber_failures = 0
        self._dropped_duplicates = 0
        self._last_publish_ts = 0.0
        self._last_signature: Optional[Tuple[Any, ...]] = None
        self._duplicate_window_s = duplicate_window_s

        # Thread-local recursion tracking
        self._tls = threading.local()
        self.max_depth = max_depth
        self.max_chain_frames = max_chain_frames
        self.dropped_bounds = 0

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _get_recursion_depth(self) -> int:
        return int(getattr(self._tls, "depth", 0))

    def _set_recursion_depth(self, depth: int) -> None:
        setattr(self._tls, "depth", int(depth))

    def _is_duplicate_burst(self, frame: TrustStateFrame) -> bool:
        now = time.time()
        sig = frame.signature()

        if (
            self._last_signature is not None
            and sig == self._last_signature
            and (now - self._last_publish_ts) <= self._duplicate_window_s
        ):
            return True
        return False

    def _commit_frame(self, frame: TrustStateFrame) -> None:
        self._history.append(frame)
        self._latest_by_entity[frame.entity_id] = frame
        self._latest_by_source[frame.source] = frame
        self._history_by_entity[frame.entity_id].append(frame)
        self._history_by_source[frame.source].append(frame)
        self._publish_count += 1
        self._last_publish_ts = time.time()
        self._last_signature = frame.signature()

    # ------------------------------------------------------------------
    # Publish / Subscribe
    # ------------------------------------------------------------------
    def publish(self, frame: TrustStateFrame) -> None:
        with self._lock:
            depth = self._get_recursion_depth()
            if depth == 0:
                self._tls.chain_frames = 0
            if depth >= self.max_depth or self._tls.chain_frames >= self.max_chain_frames:
                self.dropped_bounds += 1
                return
            self._tls.chain_frames += 1

            # Storm protection against ultra-fast exact duplicate cascades
            if self._is_duplicate_burst(frame):
                self._dropped_duplicates += 1
                return

            self._commit_frame(frame)
            subscribers = list(self._subscribers.items())

        # Do NOT hold the core lock while invoking callbacks
        self._set_recursion_depth(depth + 1)
        try:
            for name, callback in subscribers:
                try:
                    callback(frame)
                except Exception as e:
                    with self._lock:
                        self._subscriber_failures += 1
                    glyph_log("error", f"Trust bus subscriber '{name}' failed: {e}", glyph="☣")
        finally:
            self._set_recursion_depth(depth)

    def subscribe(self, name: str, callback: Callable[[TrustStateFrame], None]) -> None:
        with self._lock:
            self._subscribers[name] = callback

    def unsubscribe(self, name: str) -> None:
        with self._lock:
            self._subscribers.pop(name, None)

    def has_subscriber(self, name: str) -> bool:
        with self._lock:
            return name in self._subscribers

    def list_subscribers(self) -> List[str]:
        with self._lock:
            return list(self._subscribers.keys())

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------
    def get_latest_entity(self, entity_id: str = "global") -> Optional[TrustStateFrame]:
        with self._lock:
            return self._latest_by_entity.get(entity_id)

    def get_latest_source(self, source: str) -> Optional[TrustStateFrame]:
        with self._lock:
            return self._latest_by_source.get(source)

    def get_recent(self, n: int = 32) -> List[TrustStateFrame]:
        with self._lock:
            return list(self._history)[-n:]

    def get_recent_for_entity(self, entity_id: str, n: int = 32) -> List[TrustStateFrame]:
        with self._lock:
            return list(self._history_by_entity.get(entity_id, []))[-n:]

    def get_recent_for_source(self, source: str, n: int = 32) -> List[TrustStateFrame]:
        with self._lock:
            return list(self._history_by_source.get(source, []))[-n:]

    def export_recent_dicts(self, n: int = 32) -> List[Dict[str, Any]]:
        with self._lock:
            return [x.to_dict() for x in list(self._history)[-n:]]

    # ------------------------------------------------------------------
    # Aggregation
    # ------------------------------------------------------------------
    def aggregate(self, n: int = 32) -> Dict[str, Any]:
        with self._lock:
            items = list(self._history)[-n:]

        if not items:
            return {
                "trust": 0.5,
                "entropy": 0.0,
                "delta": 0.0,
                "phi": 0.0,
                "psi": 0.0,
                "fingerprint": 0.0,
                "glyph": "✫",
                "count": 0,
            }

        count = len(items)
        trust = sum(x.trust for x in items) / count
        entropy = sum(x.entropy for x in items) / count
        delta = sum(x.delta for x in items) / count
        phi = sum(x.phi for x in items) / count
        psi = sum(x.psi for x in items) / count
        fingerprint = sum(x.fingerprint for x in items) / count

        glyph_counts = defaultdict(int)
        for x in items:
            glyph_counts[x.glyph] += 1
        glyph = max(glyph_counts, key=glyph_counts.get)

        return {
            "trust": trust,
            "entropy": entropy,
            "delta": delta,
            "phi": phi,
            "psi": psi,
            "fingerprint": fingerprint,
            "glyph": glyph,
            "count": count,
        }

    def aggregate_for_entity(self, entity_id: str, n: int = 32) -> Dict[str, Any]:
        with self._lock:
            items = list(self._history_by_entity.get(entity_id, []))[-n:]

        if not items:
            return {
                "entity_id": entity_id,
                "trust": 0.5,
                "entropy": 0.0,
                "delta": 0.0,
                "phi": 0.0,
                "psi": 0.0,
                "fingerprint": 0.0,
                "glyph": "✫",
                "count": 0,
            }

        count = len(items)
        trust = sum(x.trust for x in items) / count
        entropy = sum(x.entropy for x in items) / count
        delta = sum(x.delta for x in items) / count
        phi = sum(x.phi for x in items) / count
        psi = sum(x.psi for x in items) / count
        fingerprint = sum(x.fingerprint for x in items) / count

        glyph_counts = defaultdict(int)
        for x in items:
            glyph_counts[x.glyph] += 1
        glyph = max(glyph_counts, key=glyph_counts.get)

        return {
            "entity_id": entity_id,
            "trust": trust,
            "entropy": entropy,
            "delta": delta,
            "phi": phi,
            "psi": psi,
            "fingerprint": fingerprint,
            "glyph": glyph,
            "count": count,
        }

    # ------------------------------------------------------------------
    # Diagnostics / lifecycle
    # ------------------------------------------------------------------
    def get_diagnostics(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "publish_count": self._publish_count,
                "subscriber_failures": self._subscriber_failures,
                "dropped_duplicates": self._dropped_duplicates,
                "subscriber_count": len(self._subscribers),
                "history_size": len(self._history),
                "entity_count": len(self._history_by_entity),
                "source_count": len(self._history_by_source),
                "last_publish_ts": self._last_publish_ts,
                "subscribers": list(self._subscribers.keys()),
            }

    def reset_history(self) -> None:
        with self._lock:
            self._history.clear()
            self._latest_by_entity.clear()
            self._latest_by_source.clear()
            self._history_by_entity.clear()
            self._history_by_source.clear()
            self._last_publish_ts = 0.0
            self._last_signature = None
            self._dropped_duplicates = 0

    def reset_all(self) -> None:
        with self._lock:
            self._subscribers.clear()
            self._history.clear()
            self._latest_by_entity.clear()
            self._latest_by_source.clear()
            self._history_by_entity.clear()
            self._history_by_source.clear()
            self._publish_count = 0
            self._subscriber_failures = 0
            self._dropped_duplicates = 0
            self._last_publish_ts = 0.0
            self._last_signature = None


# Global singleton
trust_bus = TrustPropagationBus()


# ════════════════════════════════════════════════════════════════════════════════
# PUBLISH HELPER
# ════════════════════════════════════════════════════════════════════════════════
def publish_trust_frame(
    *,
    source: str,
    entity_id: str = "global",
    trust: float = 0.5,
    entropy: float = 0.0,
    delta: float = 0.0,
    phi: float = 0.0,
    psi: float = 0.0,
    fingerprint: float = 0.0,
    glyph: str = "✫",
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    frame = TrustStateFrame(
        source=source,
        entity_id=entity_id,
        trust=float(trust),
        entropy=float(entropy),
        delta=float(delta),
        phi=float(phi),
        psi=float(psi),
        fingerprint=float(fingerprint),
        glyph=str(glyph),
        metadata=dict(metadata or {}),
    )
    trust_bus.publish(frame)


# ════════════════════════════════════════════════════════════════════════════════
# SELF TEST
# ════════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    def _demo_subscriber(frame: TrustStateFrame) -> None:
        print("SUB:", frame.source, frame.entity_id, frame.trust, frame.glyph)

    trust_bus.subscribe("demo", _demo_subscriber)

    publish_trust_frame(
        source="trust_propagation.selftest",
        entity_id="demo_entity",
        trust=0.72,
        entropy=0.18,
        delta=0.04,
        phi=0.63,
        psi=0.61,
        fingerprint=0.22,
        glyph="Δ",
        metadata={"mode": "selftest"},
    )

    print(trust_bus.aggregate())
    print(trust_bus.get_diagnostics())