"""RHEA-QCI Level 0 controller: observe, reconcile, decide, record.

Decision actions are *local software outputs*, not side effects on external
systems. RHEA-PMR (not the entropy baseline) licenses answers. This controller
never modifies an inherited PMR root; revocation is an output/ledger veto.
"""
from __future__ import annotations
from dataclasses import dataclass,asdict
from enum import Enum
import hashlib,json,math,statistics,collections

class Action(str,Enum):
    ANSWER='ANSWER'
    REQUEST_EVIDENCE='REQUEST_EVIDENCE'
    REQUEST_DISAMBIGUATION='REQUEST_DISAMBIGUATION'
    ABSTAIN='ABSTAIN'
    REVOKE='REVOKE'

@dataclass(frozen=True)
class State:
    turn:int
    action:str
    answer:str|None
    citation:int|None
    authority:bool
    hypothesis_count:int
    ambiguity_count:int
    entropy:float
    entropy_baseline:float|None
    entropy_delta:float|None
    anomalous:bool
    reason:str
    source_sha256:tuple[str,...]
    question_sha256:str
    previous_digest:str|None
    digest:str


def canonical(data):
    return json.dumps(data,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()

class LevelZeroController:
    """Bounded deterministic PMR-mediated policy with adaptive uncertainty baseline.

    Baseline is derived from observed candidate multiplicity, not used as a
    substitute for evidence or an authorization threshold. Detects both
    upward and downward entropy anomalies with robust absolute deviation.
    """
    def __init__(self,window:int=24):
        if window<3 or window>1000:raise ValueError('window out of bounds')
        self.history=[];self._baseline=collections.deque(maxlen=window)
        self.active={}    # question-digest -> (value, citation, digest)
        self.revoked=set() # question + evidence root-derived output identity
    def verify(self):
        prev=None
        for item in self.history:
            raw=asdict(item);sig=raw.pop('digest')
            if raw['previous_digest']!=prev:return False
            if hashlib.sha256(canonical(raw)).hexdigest()!=sig:return False
            prev=sig
        return True
    def step(self,ss:list[str],q:str,prior:dict,output:dict,trace:dict):
        if len(ss)>256 or sum(len(s) for s in ss)>24000:raise ValueError('context cap')
        qh=hashlib.sha256(q.encode()).hexdigest()
        proofs=trace.get('v61',{}).get('hypotheses') or []
        hazards=trace.get('v61',{}).get('ambiguities') or []
        n=len(proofs)+sum(len(h.get('labels',[])) for h in hazards)
        # H(t)=log(1+N_h) is an evidence-ambiguity surrogate, NOT Shannon
        # entropy of a learned posterior and NOT a truth probability.
        H=round(math.log1p(n),8)
        baseline=round(statistics.median(self._baseline),8) if self._baseline else None
        d=round(H-baseline,8) if baseline is not None else None
        deviations=[abs(x-baseline) for x in self._baseline] if baseline is not None else []
        mad=statistics.median(deviations) if deviations else 0.0
        anomaly=(d is not None and len(self._baseline)>=3 and abs(d)>max(0.5,3*1.4826*mad))
        root=output.get('trace') or []
        authorized=bool(output.get('answer') is not None and output.get('citation') is not None and
            root and root[-1].get('local_roots') and root[-1].get('local_roots')==root[-1].get('parent_roots'))
        sourcehash=tuple(hashlib.sha256(s.encode()).hexdigest() for s in ss)
        old=self.active.get(qh)
        answer,citation=output.get('answer'),output.get('citation')
        state=trace.get('v61',{}).get('state','UNKNOWN')
        if old and (not authorized or (answer,citation)!=(old[0],old[1])):
            act=Action.REVOKE;reason='previous-output-authority-withdrawn-or-conflicted';answer=citation=None
            self.revoked.add((qh,old[0],old[1],old[2]));self.active.pop(qh)
        elif authorized:
            # A previous withdrawn *identical source proof* cannot become
            # admissible again merely by repeating the original context.
            evidence_identity=hashlib.sha256(canonical([answer,citation,sourcehash])).hexdigest()
            if (qh,answer,citation,evidence_identity) in self.revoked:
                act=Action.REVOKE;reason='revoked-proof-replay';answer=citation=None
            else:
                act=Action.ANSWER;reason='native-pmr-root-matched';self.active[qh]=(answer,citation,evidence_identity)
        elif state in ('AMBIGUOUS_REFERENTS','COMPETING_EVENT_DATES','MULTIPLE_PROOFS_UNRESOLVED'):
            act=Action.REQUEST_DISAMBIGUATION;reason=state;answer=citation=None
        elif state in ('NO_REPRESENTATION','NO_ADMISSIBLE_QUERY_PLAN','INHERITED_OR_PROTECTED'):
            act=Action.REQUEST_EVIDENCE;reason=state;answer=citation=None
        else:
            act=Action.ABSTAIN;reason=state;answer=citation=None
        record=dict(turn=len(self.history),action=act.value,answer=answer,citation=citation,authority=authorized and act==Action.ANSWER,
            hypothesis_count=len(proofs),ambiguity_count=len(hazards),entropy=H,entropy_baseline=baseline,entropy_delta=d,
            anomalous=bool(anomaly),reason=reason,source_sha256=sourcehash,question_sha256=qh,
            previous_digest=self.history[-1].digest if self.history else None)
        digest=hashlib.sha256(canonical(record)).hexdigest()
        item=State(**record,digest=digest)
        self.history.append(item);self._baseline.append(H)
        return item
