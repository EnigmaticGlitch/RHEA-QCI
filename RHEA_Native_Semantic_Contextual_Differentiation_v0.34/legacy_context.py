"""Event-scoped QA for logs with explicit revisions, retractions, and source IDs."""
from collections import defaultdict,deque
from dataclasses import dataclass,asdict
import math

@dataclass(frozen=True)
class Event:
    id:str
    entity:str
    field:str
    time:int
    kind:str
    value:str|None
    refs:tuple=()
    def line(self):
        phrase={'assert':'reports','correct':'corrects','withdraw':'withdraws','tentative':'suggests'}.get(self.kind,self.kind)
        refs=' the record '+','.join(self.refs) if self.refs else ''
        return f'At time {self.time}, record {self.id} {phrase}{refs} for {self.entity} {self.field}: {self.value or "withdrawn"}.'

class Context:
    def __init__(self,events=()):
        self.events=list(events)
    def observe(self,event):
        self.events.append(event)
    def resolve(self,entity,field,asof):
        # Dataset time is the record's effective timestamp. Every read is an isolated as-of snapshot.
        active={};timeline=[]; seen={}
        trust=deque(maxlen=3);prev=None
        rows=sorted((e for e in self.events if (e.entity,e.field)==(entity,field) and e.time<=asof),key=lambda e:(e.time,e.id))
        def end(value,reason):
            return dict(answer=value,status=reason,citations=sorted(k for k,v in active.items() if value is not None and v==value),
                        live_claims=dict(active),history=timeline)
        for e in rows:
            if e.id in seen:
                if seen[e.id]==e:continue
                timeline.append(dict(id=e.id,event='id collision'));return end(None,'invalid evidence')
            seen[e.id]=e
            if e.kind=='tentative':
                timeline.append(dict(id=e.id,event='tentative'));continue
            if e.kind not in ('assert','correct','withdraw') or ((e.kind=='assert')==bool(e.refs)) or ((e.value is None)!=(e.kind=='withdraw')):
                timeline.append(dict(id=e.id,event='invalid record'));return end(None,'invalid evidence')
            if any(r not in seen or seen[r].time>=e.time or seen[r].kind not in ('assert','correct') for r in e.refs):
                timeline.append(dict(id=e.id,event='unresolved or invalid reference'));return end(None,'invalid evidence')
            before=set(active.values())
            # Multiple corrections of the same parent are competing leaves. Removing a
            # stale parent never removes another branch. A join explicitly names both leaves.
            for r in e.refs:active.pop(r,None)
            if e.kind!='withdraw':active[e.id]=e.value
            after=set(active.values())
            # Adaptation: binary observation of conflict and binary target of no conflict.
            # Trust is diagnostic; explicit source lineage governs factual output.
            psi=float(len(after)>1);phi=0.
            T=.55 if len(trust)<3 else max(0.,min(1.,(1-abs(psi-phi))*sum(trust)/3))
            drift=0. if prev is None else abs(psi-prev)
            timeline.append(dict(id=e.id,event=e.kind,refs=e.refs,surprise=bool(before and after!=before),
                                 conflict=bool(psi),trust=T,drift=drift,feedback=T*math.exp(-drift)))
            trust.append(T);prev=psi
        values=set(active.values())
        if len(values)==1:return end(next(iter(values)),'supported')
        return end(None,'conflict' if values else 'no active support')
