"""Native PMR bounded rehabilitation: fresh claims, quorum, revocable one-root support."""
import fcntl
from contextual_adjudication import AdjudicatedFederation
from conflict_resolution import ConflictFederation
from federated_authority import FederationStore,seal,open_record
from segmented_substrate import canonical,digest
from memory_substrate import capture_runtime

def rehab_vote(key,authority,proposal):
    return seal(key,dict(authority=authority),"contextual-rehabilitation-v33",proposal)

class RehabilitationStore(FederationStore):
    def commit_endpoint(self,f):
        with open(self.maintenance_lock,"a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_SH)
            if self.anchor.read()!=f.anchor:raise RuntimeError("stale endpoint")
            if f.anchor is not None:self.load(f.anchor)
            state=capture_runtime(f.pmr)
            state["federation"]=dict(policy=f.policy_digest,hop=f.hop,source=f.source,events=f.events,
                temporal=dict(horizon=f.horizon,history=f.history,applied=f.applied,step=f.step,apply_log=f.apply_log),
                conflict=dict(blocked=f.blocked,controls=f.controls,control_log=f.control_log,conflict_log=f.conflict_log),
                adjudication=dict(policy=f.adjudication_policy,excluded=f.excluded,log=f.adjudication_log),
                rehabilitation=dict(policy=f.rehab_policy,log=f.rehab_log))
            candidate=self._stage(state,f.anchor)
            if not self.anchor.cas(f.anchor,candidate):raise RuntimeError("CAS conflict")
            return candidate

class RehabilitatedFederation(AdjudicatedFederation):
    def __init__(self,pmr,store,identity,peers,sources,routes,*,recovery_sources,restored=None,**policy):
        self.recovery_sources={d:frozenset(s) for d,s in recovery_sources.items()}
        if not set(self.recovery_sources)<=set(policy["scopes"]):raise ValueError("rehabilitation scope")
        for ids in self.recovery_sources.values():
            if len(ids)<2 or not ids<=set(sources):raise ValueError("recovery source policy")
            if any(sum(k==sources[s] for k in sources.values())!=1 or sources[s] in peers.values() or sources[s]==store.master for s in ids):
                raise ValueError("distinct recovery authority keys")
        self.rehab_policy=digest(canonical(dict(identity=identity,sources={d:sorted(s) for d,s in self.recovery_sources.items()})))
        r=restored["rehabilitation"] if restored is not None else {}
        if restored is not None and r["policy"]!=self.rehab_policy:raise PermissionError("rehabilitation policy mismatch")
        self.rehab_log=r.get("log",[])
        super().__init__(pmr,store,identity,peers,sources,routes,restored=restored,**policy)
        # Reauthenticate persisted approvals. Revocations are recorded by the
        # authenticated event disposition and covered by the encrypted CAS state.
        for row in self.rehab_log:
            p=row["proposal"]
            if p["endpoint"]!=identity or p["policy"]!=self.rehab_policy or p["adjudication_policy"]!=self.adjudication_policy:
                raise ValueError("rehabilitation authority")
            if sorted(self._verify_rehab_votes(p,[[a,bytes.fromhex(v)] for a,v in row["votes"]]))!=row["voters"]:raise ValueError("voter labels")

    def _lease(self,dep,known=None):
        known=self.step if known is None else known
        for r in reversed(self.rehab_log):
            if r["proposal"]["dependency"]==dep and r["step"]<=known:
                return r if r["revoked"] is None or r["revoked"]["step"]>known else None
        return None

    def view(self,valid_at,known_at=None):
        known=self.step if known_at is None else known_at
        raw=ConflictFederation.view(self,valid_at,known)
        out={}
        for k,v in raw.items():
            dep=v["dependency"];excluded=self.excluded.get(dep)
            lease=self._lease(dep,known)
            if excluded is None or excluded["step"]>known or (lease and lease["proposal"]["candidate"]==k):out[k]=v
        return out

    def eligibility(self,dependency):
        if dependency in self.excluded and not self._lease(dependency):return "abstain_excluded"
        if any(b["dependency"]==dependency for b in self.blocked.values()):return "abstain_conflict"
        if not any(v["dependency"]==dependency for v in self.view(self.horizon).values()):return "abstain_missing"
        n=self.pmr.nodes["local"]
        if "local" in self.pmr.held or not n.fresh or n.interpreter.state.τ<.50 or n.interpreter.state.pmr!="open":return "abstain_unvalidated"
        return "eligible_evidence"

    def rehabilitation_proposal(self,dep):
        if dep not in self.recovery_sources or dep not in self.excluded or self._lease(dep):raise PermissionError("rehabilitation scope or already active")
        if self.blocked:raise PermissionError("unresolved conflict")
        exclusion=self.excluded[dep]
        cutoff_step,cutoff_horizon=exclusion["step"],exclusion["horizon"]
        for r in self.rehab_log:
            if r["proposal"]["dependency"]==dep and r["revoked"]:
                cutoff_step=max(cutoff_step,r["revoked"]["step"]);cutoff_horizon=max(cutoff_horizon,r["revoked"]["horizon"])
        # Sources involved in the original dispute cannot qualify as fresh independent witnesses.
        disputed=set(exclusion["proposal"]["conflicts"])
        disputed.update(self.pmr.registry._read(k).source for k in exclusion["proposal"]["roots"])
        qualified=self.recovery_sources[dep]-disputed
        raw=ConflictFederation.view(self,self.horizon)
        done=self._done();claims={};current_values=set()
        for row in self.history:
            s,e=row["source"],row["event"]
            if s not in qualified or e["op"] not in ("observe","correct") or e.get("dependency")!=dep:continue
            a=done.get((s,e["sequence"]),{})
            k=self._id(s,e.get("replacement",e["original"]),e["quantity"])
            if (k in raw and a.get("status")=="applied" and row["received"]>cutoff_step and a["step"]>cutoff_step
                and e["event_time"]>=cutoff_horizon and e["valid_from"]>=cutoff_horizon):
                current_values.add((e["value"],e["sigma"]))
                # A correction can veto agreement but does not count as a fresh original.
                if e["op"]=="observe":claims[k]=dict(source=s,digest=digest(canonical(e)),value=e["value"],sigma=e["sigma"])
        if len({v["source"] for v in claims.values()})<2:raise ValueError("insufficient fresh qualified claims")
        if len(current_values)!=1:raise ValueError("fresh qualified claims disagree")
        # Same dependency is never counted twice, even with multiple qualified sources.
        return dict(action="rehabilitate_one_root",endpoint=self.identity,policy=self.rehab_policy,
                    adjudication_policy=self.adjudication_policy,anchor=self.anchor,context="local",
                    quantity=self.pmr.nodes["local"].quantity,dependency=dep,
                    exclusion=digest(canonical(exclusion)),cutoff_step=cutoff_step,cutoff_horizon=cutoff_horizon,
                    claims=claims,candidate=sorted(claims)[0])

    def _verify_rehab_votes(self,proposal,votes):
        if type(votes) is not list or not self.threshold<=len(votes)<=len(self.adjudicators):raise ValueError("quorum size")
        voters=set()
        for who,packet in votes:
            if who in voters:raise ValueError("duplicate voter")
            if open_record(self.adjudicators[who],dict(authority=who),"contextual-rehabilitation-v33",packet)!=proposal:raise PermissionError("vote mismatch")
            voters.add(who)
        return voters

    def rehabilitate(self,proposal,votes,hook=lambda _:None):
        self.pmr._idle()
        if self.poisoned:raise RuntimeError("endpoint requires recovery")
        if proposal!=self.rehabilitation_proposal(proposal["dependency"]):raise ValueError("stale or altered proposal")
        if len(self.rehab_log)>=128:raise ValueError("rehabilitation quota")
        voters=self._verify_rehab_votes(proposal,votes)
        try:
            self.step+=1
            self.rehab_log.append(dict(proposal=proposal,step=self.step,horizon=self.horizon,revoked=None,
                voters=sorted(voters),votes=[[a,v.hex()] for a,v in votes]))
            # Use native late-evidence replay rather than inventing a new recurrence.
            self.pmr.late("local",[proposal["candidate"]])
            self._invariant()
            hook("before_commit");self.checkpoint();hook("after_commit");return "rehabilitated"
        except Exception:self.poisoned=True;raise

    def _revoke(self,dep,s,e):
        lease=self._lease(dep)
        if not lease:return
        lease["revoked"]=dict(step=self.step,horizon=self.horizon,source=s,sequence=e["sequence"],digest=digest(canonical(e)))
        k=lease["proposal"]["candidate"]
        self.pmr._transaction(lambda:self.pmr.direct["local"].discard(k),"rehabilitation revoked")

    def _drain(self):
        # Revoke before mutating an affected claim. All subsequent claims remain
        # outside support until a new post-revocation quorum/claim cycle.
        due=[r for r in self.history if r["event"]["sequence"]>=self.applied[r["source"]] and r["event"]["valid_from"]<=self.horizon]
        for row in sorted(due,key=lambda r:(r["event"]["valid_from"],r["source"],r["event"]["sequence"])):
            s,e=row["source"],row["event"];op=e["op"]
            if s in self.blocked:continue
            if e["sequence"]!=self.applied[s]:raise RuntimeError("application gap")
            k=self._id(s,e["original"],e["quantity"])
            dep=e.get("dependency") if op!="withdraw" else self.pmr.registry._read(k).dependency
            self._revoke(dep,s,e)
            withheld=dep in self.excluded
            collision=[] if withheld else self._collision(s,e)
            if collision:
                report=dict(source=s,sequence=e["sequence"],digest=digest(canonical(e)),dependency=dep,incumbents=collision,step=self.step,horizon=self.horizon)
                self.blocked[s]=report;self.conflict_log.append(report.copy());self._hold();continue
            if op=="observe":
                k=self.pmr.registry.admit(s,e["original"],e["quantity"],dep,e["value"],e["sigma"])
                if not withheld:self.pmr.accept_roots("local",[k])
            elif op=="withdraw":self.pmr.withdraw(k)
            else:
                new=self.pmr.registry.admit(s,e["replacement"],e["quantity"],dep,e["value"],e["sigma"])
                self.pmr.correct(k,new)
            self._record(s,e,"applied")
        self._hold();self._invariant()
