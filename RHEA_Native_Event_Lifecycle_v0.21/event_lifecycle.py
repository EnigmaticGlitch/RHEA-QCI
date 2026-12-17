"""Opt-in native RHEA event spine. Process-local trusted provisioner, not a sandbox."""
from copy import deepcopy
from dataclasses import dataclass, asdict, fields
import json
import math
import threading

from rhea_ucm.utils.core.trust_propagation import TrustPropagationBus, TrustStateFrame
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod

@dataclass(frozen=True)
class CommitReceipt:
    producer: str
    epoch: int
    sequence: int
    committed: bool
    callback_failures: int
    reason: str

class AuthenticatedTrustBus(TrustPropagationBus):
    """Native storage, aggregation and chain limits; isolated authenticated entry."""
    def __init__(self, *, capability, **kwargs):
        super().__init__(**kwargs)
        self.__capability = capability

    def publish(self, frame):
        raise PermissionError("authenticated ingress required")

    def _publish_authenticated(self, capability, frame):
        if capability is not self.__capability:
            raise PermissionError("invalid ingress capability")
        # No caller or callback receives the stored snapshot.
        frame = deepcopy(frame)
        with self._lock:
            depth = self._get_recursion_depth()
            if depth == 0:
                self._tls.chain_frames = 0
            if depth >= self.max_depth or self._tls.chain_frames >= self.max_chain_frames:
                self.dropped_bounds += 1
                return False, 0
            self._tls.chain_frames += 1
            # Authenticated event identity, not the rounded state signature,
            # distinguishes independent transport events. Native bounds remain.
            self._commit_frame(frame)
            subscribers = list(self._subscribers.items())
        failures = 0
        self._set_recursion_depth(depth + 1)
        try:
            for _, callback in subscribers:
                try:
                    callback(deepcopy(frame))
                except Exception:
                    failures += 1
                    with self._lock:
                        self._subscriber_failures += 1
        finally:
            self._set_recursion_depth(depth)
        return True, failures

    def get_latest_entity(self, entity_id="global"):
        return deepcopy(super().get_latest_entity(entity_id))
    def get_latest_source(self, source):
        return deepcopy(super().get_latest_source(source))
    def get_recent(self, n=32):
        return deepcopy(super().get_recent(n)) if n > 0 else []
    def get_recent_for_entity(self, entity_id, n=32):
        return deepcopy(super().get_recent_for_entity(entity_id,n)) if n > 0 else []
    def get_recent_for_source(self, source, n=32):
        return deepcopy(super().get_recent_for_source(source,n)) if n > 0 else []

def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result

def _validate_metadata(value):
    stack = [(value,0)]
    count = 0
    while stack:
        item, depth = stack.pop()
        count += 1
        if depth > 16 or count > 4096:
            raise ValueError("metadata bounds")
        if isinstance(item,dict):
            stack.extend((x,depth+1) for x in item.values())
        elif isinstance(item,list):
            stack.extend((x,depth+1) for x in item)
        elif isinstance(item,float) and not math.isfinite(item):
            raise ValueError("nonfinite metadata")

def _invalid_constant(value):
    raise ValueError("nonfinite JSON constant")

class EventLifecycle:
    """Sequence is transport provenance, not statistical independence."""
    def __init__(self, *, max_producers=64, **bus_options):
        self.__capability = object()
        self.bus = AuthenticatedTrustBus(capability=self.__capability, **bus_options)
        self._lock = threading.RLock()
        self._producers = {}
        self._max_producers = max_producers
        self._closed = False
        self._active = 0

    def register(self, producer, entity, source):
        with self._lock:
            if self._closed or self._active:
                raise RuntimeError("lifecycle busy or closed")
            if not all(type(x) is str and 0 < len(x.encode()) <= 256 for x in (producer,entity,source)):
                raise ValueError("invalid identity")
            if producer in self._producers or len(self._producers) >= self._max_producers:
                raise ValueError("producer duplicate or quota")
            crypto = RHEACryptoMethod()
            self._producers[producer] = dict(entity=entity,source=source,crypto=crypto,epoch=0,next=0)
            return crypto

    @staticmethod
    def encode(crypto, producer, epoch, sequence, frame):
        raw = json.dumps(dict(epoch=epoch,sequence=sequence,frame=frame.to_dict()),
                         allow_nan=False,sort_keys=True,separators=(",",":")).encode()
        return crypto.seal(raw,context=producer,purpose="trust-event-v21")

    def accept(self, producer, record):
        with self._lock:
            if self._closed:
                raise RuntimeError("closed")
            p = self._producers[producer]
            payload = p["crypto"].open(record,context=producer,purpose="trust-event-v21")
            data = json.loads(payload, object_pairs_hook=_unique, parse_constant=_invalid_constant)
            if type(data) is not dict or set(data) != {"epoch","sequence","frame"}:
                raise ValueError("envelope")
            epoch, seq = data["epoch"], data["sequence"]
            if type(epoch) is not int or type(seq) is not int or epoch != p["epoch"] or seq != p["next"]:
                raise ValueError("epoch/sequence")
            raw = data["frame"]
            if type(raw) is not dict or set(raw) != {f.name for f in fields(TrustStateFrame)}:
                raise ValueError("frame schema")
            if raw["source"] != p["source"] or raw["entity_id"] != p["entity"]:
                raise ValueError("source/entity")
            for k in ("trust","entropy","delta","phi","psi","fingerprint","timestamp"):
                if type(raw[k]) not in (int,float) or not math.isfinite(raw[k]):
                    raise ValueError("invalid numeric")
            if not 0 <= raw["trust"] <= 1 or type(raw["glyph"]) is not str or type(raw["metadata"]) is not dict:
                raise ValueError("frame domain")
            if "_rhea_event" in raw["metadata"]:
                raise ValueError("reserved metadata")
            # Bound nested structure before native copying and signature processing.
            _validate_metadata(raw["metadata"])
            json.dumps(raw,allow_nan=False)
            raw["metadata"]["_rhea_event"] = dict(producer=producer,epoch=epoch,sequence=seq)
            frame = TrustStateFrame(**raw)
            # Reserve before synchronous dispatch so same-thread re-entry cannot replay.
            # A bounds refusal has no callbacks and consumes no sequence.
            p["next"] += 1
            self._active += 1
            try:
                committed, failures = self.bus._publish_authenticated(self.__capability,frame)
                if not committed:
                    p["next"] -= 1
                return CommitReceipt(producer,epoch,seq,committed,failures,
                                     "committed" if committed else "chain-bound")
            finally:
                self._active -= 1

    def reseal(self, producer):
        with self._lock:
            if self._closed or self._active:
                raise RuntimeError("lifecycle busy or closed")
            p = self._producers[producer]
            p["crypto"].reseal()
            p["epoch"] += 1
            p["next"] = 0
            return p["epoch"]

    def close(self):
        with self._lock:
            if self._active:
                raise RuntimeError("lifecycle busy")
            for p in self._producers.values():
                p["crypto"].close()
            self._producers.clear()
            self._closed = True
