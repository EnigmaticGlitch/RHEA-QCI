"""RHEA scoped abstention by independent provisioned quorum. No truth selection."""
import fcntl
from conflict_resolution import ConflictFederation
from federated_authority import FederationStore,seal,open_record
from segmented_substrate import canonical,digest
from memory_substrate import capture_runtime,recover_runtime
from temporal_reconciliation import tick

def vote(key,authority,proposal):
    return seal(key,dict(authority=authority),"contextual-adjudication-v32",proposal)

class AdjudicationStore(FederationStore):
    def commit_endpoint(self,f):
        with open(self.maintenance_lock,"a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_SH)
            if self.anchor.read()!=f.anchor:raise RuntimeError("stale endpoint")
            if f.anchor is not None:self.load(f.anchor)
            state=capture_runtime(f.pmr)
            state["federation"]=dict(policy=f.policy_digest,hop=f.hop,source=f.source,events=f.events,
                temporal=dict(horizon=f.horizon,history=f.history,applied=f.applied,step=f.step,apply_log=f.apply_log),
                conflict=dict(blocked=f.blocked,controls=f.controls,control_log=f.control_log,conflict_log=f.conflict_log),
                adjudication=dict(policy=f.adjudication_policy,excluded=f.excluded,log=f.adjudication_log))
            candidate=self._stage(state,f.anchor)
            if not self.anchor.cas(f.anchor,candidate):raise RuntimeError("CAS conflict")
            return candidate

class AdjudicatedFederation(ConflictFederation):
    def __init__(self,pmr,store,identity,peers,sources,routes,*,adjudicators,scopes,threshold=2,restored=None):
        if type(threshold) is not int or not 2<=threshold<=len(adjudicators)<=16:raise ValueError("quorum")
        keys=list(adjudicators.values())
        if any(type(k) is not bytes or len(k)!=32 for k in keys) or len(set(keys))!=len(keys):raise ValueError("distinct keys")
        if set(keys)&(set(peers.values())|set(sources.values())|{store.master}) or set(adjudicators)&(set(peers)|set(sources)):raise ValueError("independent adjudicator provision")
        if not all(type(d) is str and 0<len(d.encode())<=256 for d in scopes):raise ValueError("scope")
        self.adjudicators=dict(adjudicators);self.scopes=frozenset(scopes);self.threshold=threshold
        self.adjudication_policy=digest(canonical(dict(identity=identity,keys={k:digest(v) for k,v in adjudicators.items()},scopes=sorted(self.scopes),threshold=threshold)))
        a=restored["adjudication"] if restored is not None else {}
        if restored is not None and a["policy"]!=self.adjudication_policy:raise PermissionError("adjudication policy mismatch")
        self.excluded=a.get("excluded",{});self.adjudication_log=a.get("log",[])
        super().__init__(pmr,store,identity,peers,sources,routes,restored=restored)
        # Reauthenticate the committed decision on recovery, not just its voter labels.
        if len(self.excluded)!=len(self.adjudication_log):raise ValueError("adjudication log mismatch")
        for r in self.adjudication_log:
            proposal=r["proposal"]
            if self.excluded.get(proposal["dependency"])!=r or proposal["policy"]!=self.adjudication_policy or proposal["endpoint"]!=self.identity:
                raise ValueError("adjudication authority mismatch")
            voters=self._verify_votes(proposal,[[a,bytes.fromhex(v)] for a,v in r["votes"]])
            if sorted(voters)!=r["voters"]:raise ValueError("adjudicator labels")

    @classmethod
    def recover(cls,root,store,identity,peers,sources,routes,**policy):
        anchor=store.anchor.read();d=store.load(anchor);p=recover_runtime(root,d)
        try:
            f=cls(p,store,identity,peers,sources,routes,restored=d["federation"],**policy)
            if f.anchor!=anchor:raise RuntimeError("anchor moved")
            return f
        except Exception:p.close();raise

    def view(self,valid_at,known_at=None):
        known=self.step if known_at is None else known_at
        # Exclusion is a knowledge-time authority decision over the dependency,
        # not a rewrite of historical claims or an assertion of their falsity.
        active=super().view(valid_at,known)
        return {k:v for k,v in active.items() if v["dependency"] not in self.excluded or self.excluded[v["dependency"]]["step"]>known}

    def eligibility(self,dependency):
        """A dependency-scoped evidence gate, NOT a natural language truth verifier."""
        if dependency in self.excluded:return "abstain_excluded"
        if any(b["dependency"]==dependency for b in self.blocked.values()):return "abstain_conflict"
        if not any(v["dependency"]==dependency for v in self.view(self.horizon).values()):return "abstain_missing"
        n=self.pmr.nodes["local"]
        if "local" in self.pmr.held or not n.fresh or n.interpreter.state.τ<.50 or n.interpreter.state.pmr!="open":return "abstain_unvalidated"
        return "eligible_evidence"

    def proposal(self,dependency):
        if dependency not in self.scopes or dependency in self.excluded:raise PermissionError("scope")
        conflicts={s:b for s,b in self.blocked.items() if b["dependency"]==dependency}
        if not conflicts:raise ValueError("no current conflict")
        # Exact state binding: any new checkpoint requires fresh authorization.
        return dict(action="exclude_dependency",endpoint=self.identity,policy=self.adjudication_policy,
                    anchor=self.anchor,context="local",quantity=self.pmr.nodes["local"].quantity,dependency=dependency,
                    conflicts={s:b["digest"] for s,b in conflicts.items()},
                    roots=sorted(k for k in self.pmr.nodes["local"].roots if self.pmr.registry._read(k).dependency==dependency))

    def _verify_votes(self,proposal,votes):
        if type(votes) is not list or not self.threshold<=len(votes)<=len(self.adjudicators):raise ValueError("quorum size")
        voters=set()
        for who,packet in votes:
            if who in voters:raise ValueError("duplicate voter")
            if open_record(self.adjudicators[who],dict(authority=who),"contextual-adjudication-v32",packet)!=proposal:raise PermissionError("vote mismatch")
            voters.add(who)
        return voters

    def adjudicate(self,proposal,votes,hook=lambda _:None):
        self.pmr._idle()
        if self.poisoned:raise RuntimeError("endpoint requires recovery")
        if proposal!=self.proposal(proposal["dependency"]):raise ValueError("stale or altered proposal")
        voters=self._verify_votes(proposal,votes)
        dep=proposal["dependency"]
        # Only local-fed support may be excluded. Refuse ambiguous graph support.
        affected=self.affected()
        for n in affected-{"local"}:
            if any(self.pmr.registry._read(k).dependency==dep for k in self.pmr.direct[n]):raise ValueError("independent ancestor support outside scope")
        try:
            self.step+=1
            record=dict(proposal=proposal,voters=sorted(voters),votes=[[a,v.hex()] for a,v in votes],step=self.step,horizon=self.horizon)
            self.excluded[dep]=record;self.adjudication_log.append(record)
            # Remove support, not origin identity. Native generations are reconciled
            # and encrypted; corrections/withdrawals remain valid on the registry.
            self.pmr._transaction(lambda:self.pmr.direct["local"].difference_update(
                {k for k in self.pmr.direct["local"] if self.pmr.registry._read(k).dependency==dep}),"adjudicated abstention")
            for s in list(self.blocked):
                if self.blocked[s]["dependency"]==dep:del self.blocked[s]
            for n in affected:self.pmr.held.add(n);self.pmr.nodes[n].fresh=False
            self._drain()
            hook("before_commit");self.checkpoint();hook("after_commit")
            return "excluded"
        except Exception:self.poisoned=True;raise

    def _drain(self):
        # Native operators unchanged. An excluded observation is *registered*
        # as an immutable claim but never admitted to recursive support.
        due=[r for r in self.history if r["event"]["sequence"]>=self.applied[r["source"]] and r["event"]["valid_from"]<=self.horizon]
        for row in sorted(due,key=lambda r:(r["event"]["valid_from"],r["source"],r["event"]["sequence"])):
            s,e=row["source"],row["event"];op=e["op"]
            if s in self.blocked:continue
            if e["sequence"]!=self.applied[s]:raise RuntimeError("application gap")
            dep=e.get("dependency")
            withheld=dep in self.excluded
            collision=[] if withheld else self._collision(s,e)
            if collision:
                report=dict(source=s,sequence=e["sequence"],digest=digest(canonical(e)),dependency=dep,incumbents=collision,step=self.step,horizon=self.horizon)
                self.blocked[s]=report;self.conflict_log.append(report.copy());self._hold();continue
            k=self._id(s,e["original"],e["quantity"])
            if op=="observe":
                k=self.pmr.registry.admit(s,e["original"],e["quantity"],dep,e["value"],e["sigma"])
                if not withheld:self.pmr.accept_roots("local",[k])
            elif op=="withdraw":self.pmr.withdraw(k)
            else:
                new=self.pmr.registry.admit(s,e["replacement"],e["quantity"],dep,e["value"],e["sigma"])
                self.pmr.correct(k,new)
            self._record(s,e,"applied") # claim disposition; view filters excluded scope
        self._hold();self._invariant()
