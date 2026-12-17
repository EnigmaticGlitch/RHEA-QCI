"""Native contextual reconciliation candidate; explicit source/support authority.
Historical interpreter generations sealed; no new numerical fusion operator.
"""
from dataclasses import asdict
import copy, json, math, tempfile
from persistent_pmr import PersistentPMR
from native_pmr import observe
from rhea_ucm.language.rhea_interpreter import RHEAInterpreter
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod

class ReconciledPMR(PersistentPMR):
    def __init__(self,root,*,max_archive_generations=128,**options):
        super().__init__(root,**options)
        self.direct={};self.delivered={};self.superseded={};self.rank={}
        self.journal={};self.generations={};self.archive={}
        self.held=set()
        self.crypto=RHEACryptoMethod()
        self.max_archive_generations=max_archive_generations

    def _idle(self):
        self.runtime.check_owner()
        if self.pending is not None:raise RuntimeError("active transport")

    def link(self,child,parent):
        self._idle()
        return super().link(child,parent)

    def create(self,name,quantity):
        self._idle()
        super().create(name,quantity)
        self.direct[name]=set();self.journal[name]=[]
        self.generations[name]=0

    def _resolve(self,k):
        while k in self.superseded:
            k=self.superseded[k]
            if k is None:return None
        return k

    def _order(self,k):
        return self.rank.get(k,self.registry._read(k).order)

    def _effective(self):
        memo={}
        def visit(n):
            if n in memo:return memo[n]
            roots={self._resolve(k) for k in self.direct[n]}-{None}
            for a,b in self.edges:
                if b==n:
                    delivered={self._resolve(k) for k in self.delivered.get((a,b),())}-{None}
                    roots|=delivered & visit(a)
            memo[n]=roots
            return roots
        for n in self.nodes:visit(n)
        return memo

    def _validate(self,n,ids):
        obs=sorted((self.registry._read(k) for k in ids),key=lambda o:self._order(o.identity))
        groups={}
        for o in obs:
            if o.quantity!=self.nodes[n].quantity:raise ValueError("quantity mismatch")
            if o.dependency in groups and groups[o.dependency]!=o.identity:raise ValueError("dependency collision")
            groups[o.dependency]=o.identity
        return obs

    def _seal_generation(self,n,reason):
        node=self.nodes[n];g=node.interpreter
        raw=json.dumps(dict(reason=reason,roots=node.roots,journal=self.journal[n],
                            state=asdict(g.state),grammar=asdict(g.grammar.state),
                            revision=node.revision,generation=self.generations[n]),
                       sort_keys=True,allow_nan=False,ensure_ascii=False).encode()
        # CryptoMethod caps record size; fail closed rather than silently truncate.
        key=f"{n}:{self.generations[n]}"
        return key,self.crypto.seal(raw,context=key,purpose="pmr-generation")

    def historical(self,n,generation):
        key=f"{n}:{generation}"
        return json.loads(self.crypto.open(self.archive[key],context=key,purpose="pmr-generation"))

    def _prepare(self,n,ids):
        node=self.nodes[n];obs=self._validate(n,ids)
        ordered=[o.identity for o in obs]
        if ordered==node.roots:return None
        # Append-only suffix remains same interpreter; administrative reconciliation
        # constructs a new native generation even when the change happens to append.
        g=RHEAInterpreter(log_dir=tempfile.mkdtemp(dir=self.root))
        newjournal=[];remaining=list(obs)
        def root(o):
            val=observe(g,o.value,o.sigma,o.identity)
            if not all(math.isfinite(x) for x in (val,g.state.Ψ,g.state.Φ,g.state.Δ,g.state.τ,g.state.μ,g.state.σ)):raise ValueError("nonfinite trajectory")
            newjournal.append(("root",o.identity))
        # Replay trusted controls at original boundaries; insert late roots before
        # the next historical root slot by original admission rank.
        for kind,value in self.journal[n]:
            if kind=="root":
                boundary=self._order(value)
                while remaining and self._order(remaining[0].identity)<=boundary:
                    root(remaining.pop(0))
            else:
                g.execute(value);newjournal.append((kind,value))
        for o in remaining:root(o)
        # Reconciliation is not authority recovery: use native loss operation
        # to prevent counterfactual replay from granting greater trust.
        old=node.interpreter.state.τ
        if g.state.τ>old:
            expr=f"⸸({g.state.τ-old!r})"
            g.execute(expr);newjournal.append(("control",expr))
        return g,ordered,newjournal

    def _transaction(self,mutate,reason):
        self._idle()
        old=copy.deepcopy((self.direct,self.delivered,self.superseded,self.rank,self.edges))
        try:
            mutate()
            effective=self._effective()
            # Invalidation is sticky: a previously exported root that loses
            # source support must not resurrect on an old delivery when the
            # source later re-acquires it. Require a fresh authorized delivery.
            for (a,b),roots in self.delivered.items():
                self.delivered[(a,b)]={k for k in roots if self._resolve(k) in effective[a]}
            staged={}
            for n,ids in effective.items():
                prep=self._prepare(n,ids)
                if prep is not None:
                    if len(self.archive)+len(staged)>=self.max_archive_generations:raise ValueError("generation archive quota")
                    staged[n]=(prep,self._seal_generation(n,reason))
        except Exception:
            self.direct,self.delivered,self.superseded,self.rank,self.edges=old
            raise
        for n,((g,ordered,journal),(key,record)) in staged.items():
            node=self.nodes[n]
            self.archive[key]=record;self.generations[n]+=1
            node.interpreter=g;node.roots=ordered;self.journal[n]=journal
            node.revision+=1;node.fresh=False;self.held.add(n)
        return tuple(sorted(staged))

    def accept_roots(self,name,ids):
        self._idle()
        ids=set(ids)
        if any(self._resolve(k)!=k for k in ids):raise ValueError("superseded root")
        n=self.nodes[name]
        # Existing v0.25 append-only path remains; use logical rank after correction.
        obs=self._validate(name,set(n.roots)|ids)
        ordered=[o.identity for o in obs]
        if ordered[:len(n.roots)]!=n.roots:raise ValueError("late root requires reconciliation")
        add=obs[len(n.roots):]
        count=self._apply(n,add)
        self.direct[name]|=ids
        self.journal[name].extend(("root",o.identity) for o in add)
        return count

    def native_control(self,name,expr):
        self._idle()
        out=super().native_control(name,expr)
        self.journal[name].append(("control",expr))
        return out

    def calculate(self,name):
        self._idle()
        out=super().calculate(name)
        self.journal[name].append(("calculate","♻"))
        return out

    def late(self,name,ids):
        ids=set(ids)
        if any(self._resolve(k)!=k for k in ids):raise ValueError("superseded root")
        return self._transaction(lambda:self.direct[name].update(ids),"late evidence")

    def correct(self,old,replacement):
        # Replacement must be a freshly provisioned immutable root, not an alias
        # already participating in any context or support edge.
        a,b=self.registry._read(old),self.registry._read(replacement)
        if self._resolve(old)!=old or self._resolve(replacement)!=replacement or old==replacement:
            raise ValueError("invalid replacement")
        if (a.source,a.quantity,a.dependency)!=(b.source,b.quantity,b.dependency) or b.order<=a.order:
            raise ValueError("correction provenance mismatch")
        if replacement in self.rank or any(replacement in n.roots for n in self.nodes.values()) or any(replacement in r for r in self.direct.values()) or any(replacement in r for r in self.delivered.values()):
            raise ValueError("replacement already used")
        def edit():
            self.rank[replacement]=self._order(old);self.superseded[old]=replacement
        return self._transaction(edit,"correction")

    def withdraw(self,root):
        self.registry._read(root)
        if self._resolve(root)!=root:raise ValueError("already retired")
        return self._transaction(lambda:self.superseded.__setitem__(root,None),"withdrawal")

    def unlink(self,child,parent):
        if (child,parent) not in self.edges:raise ValueError("unknown edge")
        def edit():
            self.edges.remove((child,parent));self.delivered.pop((child,parent),None)
        return self._transaction(edit,"relationship removed")

    def release(self,name):
        # Explicit trusted acknowledgement; does NOT itself grant trust or freshness.
        self._idle()
        if name not in self.held:raise ValueError("not held")
        self.held.remove(name)

    def propagate(self,child,parent,*,reconcile=False):
        self._idle()
        if child in self.held or parent in self.held:raise PermissionError("reconciliation hold")
        if (child,parent) not in self.edges:raise PermissionError("no authorized edge")
        n=self.nodes[child];target=self.nodes[parent]
        s=n.interpreter.state
        if s.pmr!="open" or s.τ<.50 or not s.Ω or not n.roots or not n.fresh:
            raise PermissionError("PMR propagation authority")
        # Delivered support is separate from direct support and only extends
        # after an acknowledged authenticated native event.
        edge=(child,parent);prior=self.delivered.get(edge,set())
        nextsupport=set(n.roots)
        self.delivered[edge]=nextsupport
        try:
            desired=self._effective()[parent]
            obs=self._validate(parent,desired)
            ordered=[o.identity for o in obs]
            suffix=ordered[:len(target.roots)]==target.roots
            if not suffix and not reconcile:raise ValueError("late delivery requires reconciliation")
        finally:
            if prior:self.delivered[edge]=prior
            else:self.delivered.pop(edge,None)
        # Authentication transport follows v0.25 exact payload and receiver contract.
        payload=dict(child=child,parent=parent,quantity=n.quantity,revision=n.revision,
                     roots=list(n.roots),pmr=s.Ω[-1],mu=s.μ,sigma=s.σ)
        producer=n.port._keys[self.SOURCE][0]
        self.pending=(n.port.entity,producer,payload);self.received=False
        try:
            receipt=n.port.publish(source=self.SOURCE,entity_id=n.port.entity,trust=s.τ,
                                   entropy=s.ε,delta=s.Δ,phi=s.Φ,psi=s.Ψ,metadata=payload)
            if not receipt.committed or not self.received or receipt.callback_failures:raise RuntimeError("not acknowledged")
        finally:self.pending=None
        if suffix:
            add=obs[len(target.roots):]
            count=self._apply(target,add)
            self.journal[parent].extend(("root",o.identity) for o in add)
            self.delivered[edge]=nextsupport
            return receipt,count
        changed=self._transaction(lambda:self.delivered.__setitem__(edge,nextsupport),"late hierarchical delivery")
        return receipt,changed

    def close(self):
        self._idle()
        self.crypto.close();self.archive.clear()
        super().close()
