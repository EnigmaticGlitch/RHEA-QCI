"""RHEA native temporal authority adapter; logical ticks, not physical relativity."""
import fcntl, math
from federated_authority import Federation, FederationStore, seal, open_record
from segmented_substrate import canonical,digest
from memory_substrate import capture_runtime

def tick(x):
    if type(x) is not int or not 0<=x<2**63:raise ValueError("invalid logical tick")
    return x

def temporal_event(key,source,sequence,op,*,event_time,valid_from,**fields):
    return seal(key,dict(source=source),"temporal-source-v30",
                dict(sequence=sequence,op=op,event_time=event_time,valid_from=valid_from,**fields))

class TemporalStore(FederationStore):
    def commit_endpoint(self,f):
        with open(self.maintenance_lock,"a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_SH)
            if self.anchor.read()!=f.anchor:raise RuntimeError("stale endpoint")
            if f.anchor is not None:self.load(f.anchor)
            state=capture_runtime(f.pmr)
            state["federation"]=dict(policy=f.policy_digest,hop=f.hop,source=f.source,events=f.events,
                temporal=dict(horizon=f.horizon,history=f.history,applied=f.applied,step=f.step,apply_log=f.apply_log))
            candidate=self._stage(state,f.anchor)
            if not self.anchor.cas(f.anchor,candidate):raise RuntimeError("CAS conflict")
            return candidate

class TemporalFederation(Federation):
    def __init__(self,*args,restored=None,**kw):
        super().__init__(*args,restored=restored,**kw)
        self.horizon=0;self.history=[];self.applied={s:0 for s in self.sources};self.step=0;self.apply_log=[]
        if restored is not None:
            t=restored["temporal"]
            for k in ("horizon","history","applied","step","apply_log"):setattr(self,k,t[k])
            self._invariant()

    def view(self,valid_at,known_at=None):
        """As-known evidence projection, not historical interpreter-state reconstruction."""
        tick(valid_at)
        if known_at is None:known_at=self.step
        tick(known_at)
        if known_at>self.step:raise ValueError("future knowledge")
        active={}
        for row in sorted(self.history,key=lambda r:(r["source"],r["event"]["sequence"])):
            e=row["event"];s=row["source"]
            if row["received"]>known_at or e["valid_from"]>valid_at:continue
            k=self._id(s,e["original"],e["quantity"])
            if e["op"]!="observe":active.pop(k)
            if e["op"]!="withdraw":
                k=self._id(s,e.get("replacement",e["original"]),e["quantity"])
                active[k]=dict(source=s,quantity=e["quantity"],dependency=e["dependency"],value=e["value"],sigma=e["sigma"])
        return active

    def _invariant(self):
        if set(self.view(self.horizon))!=set(self.pmr.nodes["local"].roots):raise RuntimeError("temporal/native evidence mismatch")
        for s in self.sources:
            rows=[r for r in self.history if r["source"]==s]
            if len(rows)!=self.source[s] or sum(r["event"]["valid_from"]<=self.horizon for r in rows)!=self.applied[s]:
                raise RuntimeError("temporal cursor mismatch")

    def _validate(self,s,e):
        fields={"sequence","op","original","quantity","event_time","valid_from"}
        op=e["op"]
        if op=="observe":fields|={"dependency","value","sigma"}
        elif op=="correct":fields|={"replacement","dependency","value","sigma"}
        elif op!="withdraw":raise ValueError("operation")
        if set(e)!=fields:raise ValueError("schema")
        tick(e["event_time"]);tick(e["valid_from"])
        if e["quantity"]!=self.pmr.nodes["local"].quantity:raise PermissionError("quantity")
        for key in ("original","quantity","dependency","replacement"):
            if key in e and (type(e[key]) is not str or not 0<len(e[key].encode())<=256):raise ValueError("provenance")
        if op!="withdraw" and (any(type(e[x]) not in (int,float) or not math.isfinite(e[x]) for x in ("value","sigma")) or e["sigma"]<=0):raise ValueError("numeric")
        active={};used=set();last=-1
        for row in self.history:
            if row["source"]!=s:continue
            p=row["event"];last=p["valid_from"]
            if p["op"]!="observe":active.pop(p["original"])
            if p["op"]!="withdraw":
                original=p.get("replacement",p["original"]);used.add(original);active[original]=p["dependency"]
        if e["valid_from"]<last:raise ValueError("retrogression within source")
        if op!="observe" and e["original"] not in active:raise ValueError("not active source root")
        if op=="correct" and active[e["original"]]!=e["dependency"]:raise ValueError("dependency changed")
        if op!="withdraw" and e.get("replacement",e["original"]) in used:raise ValueError("root reuse")

    def _drain(self):
        due=[r for r in self.history if r["event"]["sequence"]>=self.applied[r["source"]] and r["event"]["valid_from"]<=self.horizon]
        for row in sorted(due,key=lambda r:(r["event"]["valid_from"],r["source"],r["event"]["sequence"])):
            s,e=row["source"],row["event"];op=e["op"]
            if e["sequence"]!=self.applied[s]:raise RuntimeError("application gap")
            k=self._id(s,e["original"],e["quantity"])
            if op=="observe":
                k=self.pmr.registry.admit(s,e["original"],e["quantity"],e["dependency"],e["value"],e["sigma"])
                self.pmr.accept_roots("local",[k])
            elif op=="withdraw":self.pmr.withdraw(k)
            else:
                new=self.pmr.registry.admit(s,e["replacement"],e["quantity"],e["dependency"],e["value"],e["sigma"])
                self.pmr.correct(k,new)
            self.applied[s]+=1
            self.apply_log.append(dict(source=s,sequence=e["sequence"],horizon=self.horizon,step=self.step))
        self._invariant()

    def advance(self,horizon,hook=lambda _:None):
        self.pmr._idle();tick(horizon)
        if self.poisoned or horizon<self.horizon:raise ValueError("horizon regression or poisoned")
        if horizon==self.horizon:return "unchanged"
        try:
            self.horizon=horizon;self.step+=1;self._drain()
            hook("before_commit");self.checkpoint();hook("after_commit");return "advanced"
        except Exception:self.poisoned=True;raise

    def accept(self,sender,packet,hook=lambda _:None):
        self.pmr._idle()
        if self.poisoned:raise RuntimeError("endpoint requires recovery")
        h=open_record(self.peers[sender],dict(sender=sender,receiver=self.identity),"federated-hop-v29",packet)
        if set(h)!={"sequence","source","event"} or type(h["sequence"]) is not int or h["sequence"]!=self.hop[sender]:raise ValueError("hop sequence")
        s=h["source"]
        if s not in self.routes[sender]:raise PermissionError("route")
        e=open_record(self.sources[s],dict(source=s),"temporal-source-v30",bytes.fromhex(h["event"]))
        q=e["sequence"]
        if type(q) is not int or q<0 or q>self.source[s]:raise ValueError("source gap")
        fp=digest(canonical(e));duplicate=q<self.source[s]
        if duplicate:
            if self.events[s].get(str(q))!=fp:raise ValueError("equivocation")
        else:
            if len(self.history)>=1024:raise ValueError("temporal quota")
            self._validate(s,e)
        try:
            self.step+=1;self.hop[sender]+=1
            if not duplicate:
                self.history.append(dict(source=s,event=e,received=self.step,received_horizon=self.horizon))
                self.events[s][str(q)]=fp;self.source[s]+=1;self._drain()
            hook("before_commit");self.checkpoint();hook("after_commit")
            return "duplicate" if duplicate else ("applied" if e["valid_from"]<=self.horizon else "scheduled")
        except Exception:self.poisoned=True;raise
