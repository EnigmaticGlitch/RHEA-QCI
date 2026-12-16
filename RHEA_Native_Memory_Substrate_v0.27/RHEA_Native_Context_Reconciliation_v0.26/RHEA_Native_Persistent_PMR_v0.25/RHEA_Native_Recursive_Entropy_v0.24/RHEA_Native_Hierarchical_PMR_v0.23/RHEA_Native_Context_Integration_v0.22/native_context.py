"""Single-owner native context runtime; explicit producer authority, no global routing."""
import threading
import uuid
from event_lifecycle import EventLifecycle
from rhea_ucm.utils.core.trust_propagation import TrustStateFrame

SOURCES = {
 "memory_manager": ("emergency_wipe","secure_store","retrieve_last","retrieve_by_ref","self_oscillate","symbolic_reseal_feedback"),
 "adaptive_behavior_engine": ("process_signal","reseal","delta","estimate_trust","evaluate_trust","predict_phi","adaptive_learning","symbolic_feedback","bayes","emergent","compute_hashes"),
 "recursive_memory": ("store","recursive_update"),
 "lorenz_sealer": ("step",),
}
class ScopedLifecycle(EventLifecycle):
    def __init__(self, *, max_total_producers=128, **options):
        super().__init__(**options)
        self._total=0
        self._limit=max_total_producers

    def register(self, producer, entity, source):
        with self._lock:
            if self._total >= self._limit:
                raise ValueError("lifetime producer quota")
            key=super().register(producer,entity,source)
            self._total+=1
            return key

    def revoke(self, producer):
        with self._lock:
            if self._active:
                raise RuntimeError("active dispatch")
            self._producers.pop(producer)["crypto"].close()

class NativePort:
    def __init__(self, runtime, entity, role, sources):
        self._runtime=runtime
        self.entity=entity
        self.role=role
        self._keys={}
        self.closed=False
        self.refusals=0
        self.failures=0
        self.poisoned=False
        self.bus=runtime.life.bus
        try:
            for source in sources:
                p=uuid.uuid4().hex
                c=runtime.life.register(p,entity,source)
                self._keys[source]=[p,c,0,0]
        except Exception:
            self.close()
            raise

    def publish(self, **kwargs):
        self._runtime.check_owner()
        if self.closed or self.poisoned or self.entity in self._runtime._retired or kwargs.get("entity_id")!=self.entity or kwargs.get("source") not in self._keys:
            raise PermissionError("unprovisioned native publication")
        state=self._keys[kwargs["source"]]
        producer, crypto, epoch, seq=state
        frame=TrustStateFrame(**kwargs)
        wrapped=self._runtime.life.encode(crypto,producer,epoch,seq,frame)
        state[3]+=1
        try:
            receipt=self._runtime.life.accept(producer,wrapped)
        except Exception:
            # Native publishers may swallow exceptions. Expose explicit diagnostics.
            self.failures+=1
            self.poisoned=True
            raise
        if not receipt.committed:
            state[3]-=1
            self.refusals+=1
        self.failures+=receipt.callback_failures
        return receipt

    def close(self):
        self._runtime.check_owner()
        if not self.closed:
            for p,_,_,_ in self._keys.values():
                self._runtime.life.revoke(p)
            self._keys.clear()
            self.closed=True
            self._runtime._external_ports.discard(self)

class NativeContextRuntime:
    def __init__(self, **options):
        self.owner=threading.get_ident()
        self.life=ScopedLifecycle(**options)
        self.contexts={}
        self._retired=set()
        self._external_ports=set()
        self.closed=False

    def check_owner(self):
        if threading.get_ident()!=self.owner:
            raise RuntimeError("single-owner native runtime")
        if self.closed:
            raise RuntimeError("runtime closed")

    def port(self, entity, role):
        self.check_owner()
        return NativePort(self,entity,role,[role+"."+n for n in SOURCES[role]])

    def external(self, entity, source):
        self.check_owner()
        if entity in self._retired or source.startswith(tuple(SOURCES)):
            raise PermissionError("reserved native source")
        port=NativePort(self,entity,"external",[source])
        self._external_ports.add(port)
        return port

    def create(self, entity, parents=()):
        self.check_owner()
        parents=tuple(parents)
        if not all(type(x) is str and x for x in (entity,*parents)) or entity in parents:
            raise ValueError("invalid context/coupling identity")
        if entity in self.contexts or entity in self._retired or self.life.bus.get_latest_entity(entity) is not None:
            raise ValueError("context identity already used; explicit new generation required")
        if self.life._active:
            raise RuntimeError("active dispatch")
        from rhea_ucm.utils.memory_manager import MemoryManager
        from rhea_ucm.utils.adaptive_behavior_engine import AdaptiveBehaviorEngine
        from rhea_ucm.utils.core.recursive_memory import RecursiveMemory
        from rhea_ucm.utils.lorenz_sealer import LorenzSealer
        ports=[]; components=[]
        try:
            for role in SOURCES:
                ports.append(self.port(entity,role))
            m=MemoryManager(entity_id=entity,coupled_entities=parents,native_port=ports[0]);components.append(m)
            a=AdaptiveBehaviorEngine(shared_qmf=m.enclave,entity_id=entity,coupled_entities=parents,native_port=ports[1]);components.append(a)
            r=RecursiveMemory(entity_id=entity,coupled_entities=parents,native_port=ports[2]);components.append(r)
            l=LorenzSealer(publish_to_trust_bus=True,native_port=ports[3]);components.append(l)
        except Exception:
            for c in reversed(components):
                if hasattr(c,"close"):c.close()
            for p in ports:p.close()
            raise
        self.contexts[entity]=(m,a,r,l,ports)
        return self.contexts[entity]

    def remove(self, entity):
        self.check_owner()
        if self.life._active:
            raise RuntimeError("active dispatch")
        m,a,r,l,ports=self.contexts.pop(entity)
        self._retired.add(entity)
        for component in (a,m,r):component.close()
        for p in ports:p.close()
        for p in list(self._external_ports):
            if p.entity==entity:p.close()
        m.enclave.clear_memory()

    def close(self):
        self.check_owner()
        if self.life._active:
            raise RuntimeError("active dispatch")
        for entity in list(self.contexts):self.remove(entity)
        for p in list(self._external_ports):p.close()
        self.life.close()
        self.closed=True
