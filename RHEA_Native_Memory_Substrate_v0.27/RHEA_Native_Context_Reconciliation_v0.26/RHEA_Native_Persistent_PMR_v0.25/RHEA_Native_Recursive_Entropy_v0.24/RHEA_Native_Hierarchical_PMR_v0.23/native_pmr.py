"""Native RUM/PMR hierarchy: explicit evidence routing, not a new fusion equation."""
from dataclasses import dataclass, asdict
import math, hashlib, json, tempfile
from pathlib import Path
from rhea_ucm.language.rhea_interpreter import RHEAInterpreter
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod

@dataclass(frozen=True)
class Observation:
    identity: str
    source: str
    original_id: str
    quantity: str
    dependency: str
    value: float
    sigma: float
    order: int

@dataclass(frozen=True)
class Branch:
    quantity: str
    roots: tuple
    children: tuple
    depth: int

class NativePMR:
    """Trusted in-process provisioner; identities are declared, not inferred."""
    def __init__(self, log_root, *, max_roots=1024, max_nodes=256, max_depth=16):
        self.log_root=Path(log_root)
        self._observations={}
        self._crypto=RHEACryptoMethod()
        self._nodes={}
        self.max_roots=max_roots
        self.max_nodes=max_nodes
        self.max_depth=min(max_depth,16) # native recursion cap
        self.closed=False
    def admit(self, source, original_id, quantity, dependency, value, sigma):
        if self.closed:raise RuntimeError("closed")
        if not all(type(x) is str and 0<len(x.encode())<=256 for x in (source,original_id,quantity,dependency)):
            raise ValueError("invalid provenance")
        if type(value) not in (float,int) or type(sigma) not in (float,int):
            raise ValueError("invalid numeric")
        value,sigma=float(value),float(sigma)
        if not math.isfinite(value) or not math.isfinite(sigma) or sigma<=0:
            raise ValueError("invalid observation")
        key=hashlib.sha256(json.dumps([source,original_id,quantity],separators=(",",":")).encode()).hexdigest()
        previous=self._read(key) if key in self._observations else None
        if previous:
            if (previous.dependency,previous.value,previous.sigma)!=(dependency,value,sigma):
                raise ValueError("conflicting root payload")
            return key
        if len(self._observations)>=self.max_roots:
            raise ValueError("root quota")
        o=Observation(key,source,original_id,quantity,dependency,value,sigma,len(self._observations))
        raw=json.dumps(asdict(o),allow_nan=False,sort_keys=True).encode()
        self._observations[key]=self._crypto.seal(raw,context=key,purpose="pmr-root")
        return key
    def _read(self,key):
        raw=self._crypto.open(self._observations[key],context=key,purpose="pmr-root")
        o=Observation(**json.loads(raw))
        if o.identity!=key:raise ValueError("root identity")
        return o
    def close(self):
        self._crypto.close()
        self._observations.clear()
        self._nodes.clear()
        self.closed=True
    def branch(self,name,quantity,*,roots=(),children=()):
        if self.closed:raise RuntimeError("closed")
        if type(name) is not str or not name or name in self._nodes or len(self._nodes)>=self.max_nodes:
            raise ValueError("branch identity/quota")
        roots,children=tuple(roots),tuple(children)
        if not roots and not children:raise ValueError("empty branch")
        if len(roots)>self.max_roots or len(children)>self.max_nodes:raise ValueError("branch edge quota")
        if any(self._read(k).quantity!=quantity for k in roots) or any(self._nodes[k].quantity!=quantity for k in children):
            raise ValueError("quantity mismatch")
        depth=1+max((self._nodes[k].depth for k in children),default=0)
        if depth>self.max_depth:raise ValueError("native depth cap")
        # Existing immutable nodes only: forward edges and cycles cannot be introduced.
        self._nodes[name]=Branch(quantity,roots,children,depth)
    def roots(self,name):
        if self.closed:raise RuntimeError("closed")
        visited=set();roots=set();stack=[name]
        while stack:
            n=stack.pop()
            if n in visited:continue
            visited.add(n);node=self._nodes[n]
            roots.update(node.roots);stack.extend(node.children)
        observations=sorted((self._read(k) for k in roots),key=lambda o:o.order)
        dependencies={}
        for o in observations:
            if o.dependency in dependencies and dependencies[o.dependency]!=o.identity:
                raise ValueError("unresolved shared-source dependency")
            dependencies[o.dependency]=o.identity
        return tuple(observations)
    def evaluate(self,name):
        # Batch replay against fresh native state; no derived PMR value becomes a measurement.
        roots=self.roots(name)
        g=RHEAInterpreter(log_dir=tempfile.mkdtemp(dir=self.log_root))
        for o in roots:
            observe(g,o.value,o.sigma,o.identity)
            if not all(math.isfinite(v) for v in (g.state.Ψ,g.state.Φ,g.state.Δ,g.state.τ,g.state.μ,g.state.σ,g.state.Ω[-1])):
                raise ValueError("nonfinite native trajectory")
        return g, roots

def observe(g,value,sigma,identity):
    g.execute(f"Ψ({value!r})");g.execute("Δ");g.execute("Φ")
    g.execute(f'⧊({value!r},{sigma!r},"{identity}")')
    return g.execute("♻")

def snapshot(g):
    s=g.state
    return dict(psi=s.Ψ,phi=s.Φ,delta=s.Δ,trust=s.τ,entropy=s.ε,mu=s.μ,sigma=s.σ,
                pmr=s.Ω[-1] if s.Ω else None,pmr_count=len(s.Ω),evidence_count=len(s.evidence_digest),
                mode=s.pmr,seal=s.γ)
