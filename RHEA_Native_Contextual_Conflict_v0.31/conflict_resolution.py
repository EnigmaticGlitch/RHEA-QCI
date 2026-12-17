"""Native RHEA PMR conflict isolation. Policy layer; native numerical operators unchanged."""
import fcntl
from temporal_reconciliation import TemporalFederation,tick
from federated_authority import FederationStore,seal,open_record
from segmented_substrate import canonical,digest
from memory_substrate import capture_runtime
from reconcile_pmr import ReconciledPMR

def resolution(key,source,sequence,action,targets):
    """Bind action to exact pending event digests, never to mutable indices alone."""
    return seal(key,dict(source=source),"conflict-resolution-v31",
                dict(sequence=sequence,action=action,targets=targets))

class GuardedPMR(ReconciledPMR):
    def release(self,name):
        if name in self.conflict_guard():raise PermissionError("unresolved contextual conflict")
        result=super().release(name)
        self.nodes[name].fresh=False
        return result
    def calculate(self,name):
        if name in self.conflict_guard() or name in self.held:raise PermissionError("context requires explicit release")
        return super().calculate(name)
    def propagate(self,child,parent,**kw):
        if {child,parent}&self.conflict_guard():raise PermissionError("unresolved contextual conflict")
        return super().propagate(child,parent,**kw)

class ConflictStore(FederationStore):
    def commit_endpoint(self,f):
        with open(self.maintenance_lock,"a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_SH)
            if self.anchor.read()!=f.anchor:raise RuntimeError("stale endpoint")
            if f.anchor is not None:self.load(f.anchor)
            state=capture_runtime(f.pmr)
            state["federation"]=dict(policy=f.policy_digest,hop=f.hop,source=f.source,events=f.events,
                temporal=dict(horizon=f.horizon,history=f.history,applied=f.applied,step=f.step,apply_log=f.apply_log),
                conflict=dict(blocked=f.blocked,controls=f.controls,control_log=f.control_log,conflict_log=f.conflict_log))
            candidate=self._stage(state,f.anchor)
            if not self.anchor.cas(f.anchor,candidate):raise RuntimeError("CAS conflict")
            return candidate

class ConflictFederation(TemporalFederation):
    def __init__(self,pmr,store,identity,peers,sources,routes,*,restored=None):
        c=restored["conflict"] if restored is not None else {}
        self.blocked=c.get("blocked",{});self.controls=c.get("controls",{s:0 for s in sources})
        self.control_log=c.get("control_log",[]);self.conflict_log=c.get("conflict_log",[])
        super().__init__(pmr,store,identity,peers,sources,routes,restored=restored)
        # Recovery constructs the inherited native PMR; only its release surface is specialized.
        pmr.__class__=GuardedPMR;pmr.conflict_guard=self.affected
        self._hold()

    def affected(self):
        if not self.blocked:return set()
        names={"local"}
        while True:
            more=names|{b for a,b in self.pmr.edges if a in names}
            if more==names:return names
            names=more

    def _hold(self):
        for n in self.affected():
            self.pmr.held.add(n);self.pmr.nodes[n].fresh=False

    def pending(self,s):
        return [r["event"] for r in self.history if r["source"]==s and r["event"]["sequence"]>=self.applied[s]]

    def _done(self):
        return {(r["source"],r["sequence"]):r for r in self.apply_log}

    def view(self,valid_at,known_at=None):
        """Committed admitted evidence, not a forecast. Pending/conflicting claims stay in history."""
        tick(valid_at);known_at=self.step if known_at is None else tick(known_at)
        if known_at>self.step:raise ValueError("future knowledge")
        done=self._done();active={}
        for row in sorted(self.history,key=lambda r:(r["source"],r["event"]["sequence"])):
            s,e=row["source"],row["event"];a=done.get((s,e["sequence"]))
            if not a or a["status"]!="applied" or a["step"]>known_at or e["valid_from"]>valid_at:continue
            k=self._id(s,e["original"],e["quantity"])
            if e["op"]!="observe":active.pop(k)
            if e["op"]!="withdraw":
                k=self._id(s,e.get("replacement",e["original"]),e["quantity"])
                active[k]=dict(source=s,quantity=e["quantity"],dependency=e["dependency"],value=e["value"],sigma=e["sigma"])
        return active

    def _invariant(self):
        if set(self.view(self.horizon))!=set(self.pmr.nodes["local"].roots):raise RuntimeError("native evidence mismatch")
        done=self._done()
        if len(done)!=len(self.apply_log):raise RuntimeError("duplicate disposition")
        for s in self.sources:
            rows=[r["event"] for r in self.history if r["source"]==s]
            if [e["sequence"] for e in rows]!=list(range(self.source[s])):raise RuntimeError("source history gap")
            if sorted(q for t,q in done if t==s)!=list(range(self.applied[s])):raise RuntimeError("disposition gap")
            if s in self.blocked:
                p=self.pending(s)
                if not p or self.blocked[s]["digest"]!=digest(canonical(p[0])):raise RuntimeError("blocked cursor")
        if self.blocked and not self.affected()<=self.pmr.held:raise RuntimeError("missing conflict hold")

    def _validate(self,s,e):
        # Inherited provenance and numeric contract, excluding canceled events from active history.
        old=self.history;done=self._done()
        rows=[r["event"] for r in old if r["source"]==s]
        if rows and e["valid_from"]<rows[-1]["valid_from"]:raise ValueError("source validity regression")
        if e["op"]!="withdraw":
            used={p.get("replacement",p["original"]) for p in rows if p["op"]!="withdraw"}
            if e.get("replacement",e["original"]) in used:raise ValueError("root reuse including canceled claims")
        try:
            self.history=[r for r in old if done.get((r["source"],r["event"]["sequence"]),{}).get("status")!="canceled"]
            super()._validate(s,e)
        finally:self.history=old

    def _collision(self,s,e):
        if e["op"]!="observe":return []
        return sorted(k for k in self.pmr.nodes["local"].roots if self.pmr.registry._read(k).dependency==e["dependency"])

    def _record(self,s,e,status):
        self.applied[s]+=1
        self.apply_log.append(dict(source=s,sequence=e["sequence"],horizon=self.horizon,step=self.step,status=status))

    def _drain(self):
        # Only the known dependency collision is isolated; all other errors stay fail-closed.
        due=[r for r in self.history if r["event"]["sequence"]>=self.applied[r["source"]] and r["event"]["valid_from"]<=self.horizon]
        for row in sorted(due,key=lambda r:(r["event"]["valid_from"],r["source"],r["event"]["sequence"])):
            s,e=row["source"],row["event"];op=e["op"]
            if s in self.blocked:continue
            if e["sequence"]!=self.applied[s]:raise RuntimeError("application gap")
            collision=self._collision(s,e)
            if collision:
                report=dict(source=s,sequence=e["sequence"],digest=digest(canonical(e)),dependency=e["dependency"],incumbents=collision,step=self.step,horizon=self.horizon)
                self.blocked[s]=report;self.conflict_log.append(report.copy());self._hold();continue
            k=self._id(s,e["original"],e["quantity"])
            if op=="observe":
                k=self.pmr.registry.admit(s,e["original"],e["quantity"],e["dependency"],e["value"],e["sigma"])
                self.pmr.accept_roots("local",[k])
            elif op=="withdraw":self.pmr.withdraw(k)
            else:
                new=self.pmr.registry.admit(s,e["replacement"],e["quantity"],e["dependency"],e["value"],e["sigma"])
                self.pmr.correct(k,new)
            self._record(s,e,"applied")
        self._hold();self._invariant()

    def accept(self,sender,packet,hook=lambda _:None):
        # Superclass labels a received due event applied even when quarantined.
        # Inspect authenticated origin after successful commit to report exact disposition.
        r=super().accept(sender,packet,hook)
        if r=="applied":
            h=open_record(self.peers[sender],dict(sender=sender,receiver=self.identity),"federated-hop-v29",packet)
            s=h["source"]
            e=open_record(self.sources[s],dict(source=s),"temporal-source-v30",bytes.fromhex(h["event"]))
            if e["sequence"]>=self.applied[s]:return "quarantined" if e["sequence"]==self.applied[s] else "blocked"
        return r

    def resolve(self,source,packet,hook=lambda _:None):
        self.pmr._idle()
        if self.poisoned:raise RuntimeError("endpoint requires recovery")
        c=open_record(self.sources[source],dict(source=source),"conflict-resolution-v31",packet)
        if set(c)!={"sequence","action","targets"} or type(c["sequence"]) is not int or c["sequence"]!=self.controls[source]:raise ValueError("control sequence")
        if len(self.control_log)>=1024:raise ValueError("control quota")
        if source not in self.blocked:raise ValueError("no unresolved source conflict")
        pending=self.pending(source);targets=[digest(canonical(e)) for e in pending]
        action=c["action"]
        if action=="cancel_suffix":
            if c["targets"]!=targets:raise ValueError("exact pending suffix required")
        elif action=="retry":
            if c["targets"]!=targets[:1] or self._collision(source,pending[0]):raise ValueError("conflict remains or wrong target")
        else:raise ValueError("unknown resolution")
        try:
            self.step+=1;self.controls[source]+=1
            self.control_log.append(dict(source=source,control=c,step=self.step,horizon=self.horizon))
            del self.blocked[source]
            if action=="cancel_suffix":
                for e in pending:self._record(source,e,"canceled")
            self._drain()
            hook("before_commit");self.checkpoint();hook("after_commit");return action
        except Exception:self.poisoned=True;raise
