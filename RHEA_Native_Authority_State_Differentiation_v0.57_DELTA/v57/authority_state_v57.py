"""RHEA v0.57 research delta: typed, fail-closed output authority states.

No change to v0.55/v0.56 parsing, PMR equations, fitting or gate.
The session ledger revokes *emitted output permission*, not the underlying
PMR root. Persistent native PMR revocation remains an unimplemented target.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib, json, re
from typing import Callable

class State(str, Enum):
    NO_REPRESENTATION = 'NO_REPRESENTATION'
    AMBIGUOUS_REPRESENTATION = 'AMBIGUOUS_REPRESENTATION'
    CONTRADICTORY_EVIDENCE = 'CONTRADICTORY_EVIDENCE'
    PROOF_READY = 'PROOF_READY'
    AUTHORITY_REVOKED = 'AUTHORITY_REVOKED'
    OUTPUT_TYPE_MISMATCH = 'OUTPUT_TYPE_MISMATCH'

class Cause(str, Enum):
    NO_SOURCE_BOUND_PROOF = 'no-source-bound-proof'
    COMPETING_VALUES = 'competing-values'
    UNRESOLVED_REFERENCE = 'unresolved-reference'
    EXPLICIT_POLARITY_CONFLICT = 'exact-scope-opposite-polarities'
    CITED_PMR_ROOT = 'cited-pmr-root'
    SESSION_OUTPUT_REVOKED = 'session-output-revoked'
    SINGULAR_YEAR_INTERVAL = 'singular-year-nonunique'
    UNVERIFIED_EMISSION = 'unverified-emission'

@dataclass(frozen=True)
class Decision:
    state: State
    cause: Cause
    answer: str|None
    citation: int|None
    source_sha256: str|None
    native_roots: tuple[str,...]
    parents_match: bool
    hazards: tuple[tuple[int,str],...]
    ledger_prev: str|None = None
    ledger_hash: str|None = None

    def payload(self):
        return asdict(self)

# The lexical detector below is deliberately narrow: it is used as a veto,
# never to create a candidate. Exact roles, date, owner, and a finite verb are
# required. Rewrites, implicit roles and distributed negation are unresolved.
STRICT_NEG = re.compile(
    r'^\s*(?P<actor>[A-Za-z][A-Za-z\s-]{1,95}?)\s+did\s+not\s+'
    r'(?P<predicate>[A-Za-z-]+)\s+(?P<patient>[A-Za-z][A-Za-z\s-]{1,95}?)'
    r'\s+in\s+(?P<date>\d{4})\s*\.?\s*$', re.I)
YEAR_REQ = re.compile(r'^(?:in (?:what|which) year|(?:what|which) year)\b',re.I)
INTERVAL = re.compile(r'(?<!\d)\d{4}\s*(?:[\u2013\u2014-]|to|and|or|/)\s*\d{2,4}(?!\d)',re.I)

def norm(s):
    return re.sub(r'\s+',' ',re.sub(r'[^a-z0-9 ]',' ',s.casefold())).strip()

def sha(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def roots(result):
    traces=result.get('trace') or []
    values=sorted(set(v for t in traces for v in t.get('values',[]) if isinstance(v,str)))
    local=tuple(sorted(set(r for t in traces for r in t.get('local_roots',[]) if isinstance(r,str))))
    parents=tuple(sorted(set(r for t in traces for r in t.get('parent_roots',[]) if isinstance(r,str))))
    return tuple(values),local,local==parents and bool(local)

def exact_polarity_conflicts(ss,q,base,bounds,graph,frames,morph,plans,align):
    """Exact role/predicate/date contradiction, and only in the same owner.

    An explicit positive source and later explicit 'did not' statement are
    both required. Query alignment prevents unrelated facts being vetoes.
    The proof value alone is never used to infer a new answer.
    """
    if not any('did not' in s.casefold() for s in ss):return ()
    bd=bounds(ss,q)
    if not bd:return ()
    scope,question,h=bd
    wanted=plans(question)
    if not wanted:return ()
    positives=[]
    for i in range(h):
        g=graph(ss[i],i)
        if g['malformed']:continue
        for claim in g['claims']:
            if claim['owner']!=scope or claim['kind']!='plain':continue
            for f in frames(ss[i],claim):
                if f.actor and f.patient and f.date and any(align(p,f) for p in wanted):
                    positives.append((i,f))
    if not positives:return ()
    hazards=[]
    for i in range(h):
        g=graph(ss[i],i)
        if g['malformed']:continue
        for claim in g['claims']:
            if claim['owner']!=scope or claim['kind']!='plain':continue
            x=ss[i][claim['start']:claim['end']]
            m=STRICT_NEG.fullmatch(x)
            if not m:continue
            for j,f in positives:
                if j>=i:continue
                if (norm(f.actor.text)==norm(m['actor']) and
                    norm(f.patient.text)==norm(m['patient']) and
                    norm(f.date.text)==norm(m['date']) and
                    morph(f.predicate.text,m['predicate'])):
                    hazards.append((i,'explicit-scope-opposite-polarity'))
                    break
    return tuple(sorted(set(hazards)))

def classify(ss,q,base,selected, *, bounds,graph,frames,morph,plans,align, strict_veto=True):
    """Typed state from evidence and PMR traces; never parse reason strings."""
    _,br,base_parents=roots(base)
    values,pr,parents=roots(selected)
    explicit=exact_polarity_conflicts(ss,q,base,bounds,graph,frames,morph,plans,align)
    withheld=selected.get('withheld') or {}
    hazards=tuple((int(h['source']),h.get('kind','unresolved')) for h in withheld.get('hazards',[]) if 'source' in h)
    target=selected.get('answer');citation=selected.get('citation')
    if explicit and strict_veto:
        state=State.CONTRADICTORY_EVIDENCE;cause=Cause.EXPLICIT_POLARITY_CONFLICT
        target=None;citation=None;hazards+=explicit
    elif withheld and hazards:
        state=State.AMBIGUOUS_REPRESENTATION;cause=Cause.UNRESOLVED_REFERENCE
    elif withheld and YEAR_REQ.match(q) and base.get('answer') is not None and INTERVAL.search(base['answer']):
        state=State.OUTPUT_TYPE_MISMATCH;cause=Cause.SINGULAR_YEAR_INTERVAL
    elif target is not None:
        # A citation and matched parent/local PMR root are mandatory to
        # classify as PROOF_READY. This does not mutate v56 inference.
        if citation is not None and 0<=citation<len(ss) and parents:
            state=State.PROOF_READY;cause=Cause.CITED_PMR_ROOT
        else:
            state=State.AMBIGUOUS_REPRESENTATION;cause=Cause.UNVERIFIED_EMISSION
            target=None;citation=None
    elif len(values)>1:
        state=State.AMBIGUOUS_REPRESENTATION;cause=Cause.COMPETING_VALUES
    else:
        state=State.NO_REPRESENTATION;cause=Cause.NO_SOURCE_BOUND_PROOF
    source_hash=hashlib.sha256(ss[citation].encode()).hexdigest() if citation is not None else None
    return Decision(state,cause,target,citation,source_hash,pr if pr else br,parents if pr else base_parents,hazards)

class OutputLedger:
    """Session-scoped append-only output decisions with hash chaining.

    A later contradiction, or unresolved deictic correction, invalidates an
    already emitted answer in this session. It is not an in-place PMR mutation.
    """
    def __init__(self):
        self.records=[]
        self.last_proof=None
        self.last_proof_roots=()
        self.revoked_roots=set()
    def append(self, decision:Decision):
        previous=self.records[-1]['digest'] if self.records else None
        # A once-revoked root must not be re-emitted by a later request if
        # v56's per-request gate reconstructs the same old source proof.
        if set(decision.native_roots)&self.revoked_roots:
            decision=Decision(State.AUTHORITY_REVOKED,Cause.SESSION_OUTPUT_REVOKED,
                None,None,None,decision.native_roots,decision.parents_match,
                decision.hazards)
        if self.last_proof is not None and decision.state in (
            State.CONTRADICTORY_EVIDENCE,State.AMBIGUOUS_REPRESENTATION,
            State.OUTPUT_TYPE_MISMATCH) and decision.cause in (
            Cause.EXPLICIT_POLARITY_CONFLICT,Cause.UNRESOLVED_REFERENCE,
            Cause.SINGULAR_YEAR_INTERVAL):
            decision=Decision(State.AUTHORITY_REVOKED,Cause.SESSION_OUTPUT_REVOKED,
                None,None,None,decision.native_roots,decision.parents_match,
                decision.hazards,previous,None)
            self.revoked_roots.update(self.last_proof_roots)
            self.last_proof=None
            self.last_proof_roots=()
        else:
            decision=Decision(decision.state,decision.cause,decision.answer,
                decision.citation,decision.source_sha256,decision.native_roots,
                decision.parents_match,decision.hazards,previous,None)
        digest=sha({'previous':previous,'decision':asdict(decision)})
        decision=Decision(decision.state,decision.cause,decision.answer,
            decision.citation,decision.source_sha256,decision.native_roots,
            decision.parents_match,decision.hazards,previous,digest)
        self.records.append({'decision':decision.payload(),'digest':digest})
        if decision.state==State.PROOF_READY:
            self.last_proof=digest
            self.last_proof_roots=decision.native_roots
        return decision
    def verify(self):
        previous=None
        for row in self.records:
            d=dict(row['decision']);assert d['ledger_prev']==previous
            d['ledger_hash']=None
            assert sha({'previous':previous,'decision':d})==row['digest']
            previous=row['digest']
        return len(self.records)
