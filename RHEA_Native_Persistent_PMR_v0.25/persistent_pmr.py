"""Process-resident native RUM state and opt-in PMR export authority.
No changes to PMR, native trust arithmetic, or native Bayes.
"""
import copy
import uuid
import tempfile
import math
from dataclasses import dataclass, field
from native_pmr import NativePMR, observe, snapshot
from native_context import NativeContextRuntime
from rhea_ucm.language.rhea_interpreter import RHEAInterpreter

@dataclass
class Local:
    quantity: str
    interpreter: object
    port: object
    roots: list = field(default_factory=list)
    revision: int = 0
    fresh: bool = False

class PersistentPMR:
    SOURCE="pmr.conclusion"
    def __init__(self, root, **options):
        self.root=root
        self.registry=NativePMR(root)
        self.runtime=NativeContextRuntime(**options)
        self.nodes={}
        self.edges=set()
        self.pending=None
        self.received=False
        self.listener="pmr.receiver."+uuid.uuid4().hex
        self.runtime.life.bus.subscribe(self.listener,self._receive)

    def create(self,name,quantity):
        self.runtime.check_owner()
        if not isinstance(name,str) or not name or name.startswith("pmr-wire:") or not isinstance(quantity,str) or not quantity:
            raise ValueError("invalid context")
        if name in self.nodes:raise ValueError("existing context")
        self.runtime.create(name)
        try:
            port=self.runtime.external("pmr-wire:"+uuid.uuid4().hex,self.SOURCE)
        except Exception:
            self.runtime.remove(name);raise
        self.nodes[name]=Local(quantity,RHEAInterpreter(log_dir=tempfile.mkdtemp(dir=self.root)),port)

    def link(self,child,parent):
        self.runtime.check_owner()
        if self.nodes[child].quantity!=self.nodes[parent].quantity:
            raise ValueError("quantity mismatch")
        edges=self.edges|{(child,parent)}
        # Native hierarchy traversal depth capped at canonical recursion cap.
        def depth(n,path):
            if n in path:raise ValueError("hierarchy cycle")
            d=1+max((depth(b,path|{n}) for a,b in edges if a==n),default=0)
            if d>16:raise ValueError("hierarchy depth")
            return d
        for n in self.nodes:depth(n,set())
        self.edges=edges

    def _plan(self,node,ids):
        known=set(node.roots)
        old=[self.registry._read(x) for x in node.roots]
        add=sorted((self.registry._read(x) for x in set(ids)-known),key=lambda o:o.order)
        seen={o.dependency:o.identity for o in old}
        for o in add:
            if o.quantity!=node.quantity:raise ValueError("quantity mismatch")
            if o.dependency in seen and seen[o.dependency]!=o.identity:
                raise ValueError("unresolved shared dependency")
            if old and o.order<=old[-1].order:
                raise ValueError("late root requires explicit reconstruction")
            seen[o.dependency]=o.identity
        return add

    def _apply(self,node,plan):
        if not plan:return 0
        g=node.interpreter
        saved=copy.deepcopy((g.state,g.grammar.state))
        try:
            for o in plan:
                result=observe(g,o.value,o.sigma,o.identity)
                if not all(math.isfinite(v) for v in (result,g.state.Ψ,g.state.Φ,g.state.Δ,g.state.τ,g.state.μ,g.state.σ)):
                    raise ValueError("nonfinite native state")
        except Exception:
            # In-memory rollback only; native log writes are not transactional.
            g.state,g.grammar.state=saved
            raise
        node.roots.extend(o.identity for o in plan)
        node.revision+=1
        node.fresh=True
        return len(plan)

    def accept_roots(self,name,ids):
        self.runtime.check_owner()
        n=self.nodes[name]
        return self._apply(n,self._plan(n,ids))

    def native_control(self,name,expr):
        """Narrow trusted local control surface; never arbitrary evidence injection."""
        self.runtime.check_owner()
        if expr not in ('⌘("locked")','⌘("open")','☣','⚖'):
            raise ValueError("unsupported control")
        n=self.nodes[name]
        value=n.interpreter.execute(expr)
        n.revision+=1
        n.fresh=False
        return value

    def calculate(self,name):
        self.runtime.check_owner()
        n=self.nodes[name]
        value=n.interpreter.execute("♻")
        n.revision+=1
        n.fresh=math.isfinite(value)
        return value

    def _receive(self,frame):
        if frame.source!=self.SOURCE or self.pending is None:return
        entity,producer,payload=self.pending
        metadata=dict(frame.metadata)
        event=metadata.pop("_rhea_event",{})
        if frame.entity_id==entity and event.get("producer")==producer and metadata==payload:
            self.received=True

    def propagate(self,child,parent):
        self.runtime.check_owner()
        if self.pending is not None:raise RuntimeError("active propagation")
        if (child,parent) not in self.edges:raise PermissionError("no authorized edge")
        n=self.nodes[child];target=self.nodes[parent];g=n.interpreter;s=g.state
        # Proposed export policy reuses existing native trust threshold and PMR label.
        if s.pmr!="open" or s.τ<.50 or not s.Ω or not n.roots or not n.fresh:
            raise PermissionError("PMR propagation authority")
        plan=self._plan(target,n.roots)
        payload=dict(child=child,parent=parent,quantity=n.quantity,revision=n.revision,
                     roots=list(n.roots),pmr=s.Ω[-1],mu=s.μ,sigma=s.σ)
        producer=n.port._keys[self.SOURCE][0]
        self.pending=(n.port.entity,producer,payload);self.received=False
        try:
            receipt=n.port.publish(source=self.SOURCE,entity_id=n.port.entity,
                                   trust=s.τ,entropy=s.ε,delta=s.Δ,phi=s.Φ,psi=s.Ψ,
                                   metadata=payload)
            if not receipt.committed or not self.received or receipt.callback_failures:
                raise RuntimeError("conclusion transport not acknowledged")
        finally:self.pending=None
        # No PMR scalar or posterior is accepted as a new observation.
        return receipt,self._apply(target,plan)

    def close(self):
        self.runtime.check_owner()
        self.runtime.life.bus.unsubscribe(self.listener)
        self.registry.close()
        self.runtime.close()
        self.nodes.clear()
        self.edges.clear()
