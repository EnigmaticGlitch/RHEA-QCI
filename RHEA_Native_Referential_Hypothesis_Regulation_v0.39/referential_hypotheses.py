"""Bounded contextual candidate generation and regulation, native PMR ingress."""
import re
from dataclasses import dataclass,asdict
import semantic_identity as prior
import temporal_causal_semantics as temporal
import semantic_context as old
from recursive_semantics import TERM, term, norm, MODAL

B=temporal.BASE+"|retire"
P=temporal.PAST+"|retired"
def exact(p,s):return re.fullmatch(p,s.strip().rstrip("."),re.I)
def n(s):return norm(s)
def verb(s):return temporal.VERBS.get(s.lower(),"retire")
def clean(s):return re.sub(r"^(?:dr\.?|professor|prof\.?)\s+","",n(s))
def surname(s):
    p=clean(s).split()
    return p[-1] if len(p)>=2 and re.fullmatch(r"[a-z][a-z'-]+",p[-1]) else None
def named(s):
    return bool(re.fullmatch(r"(?:(?:Dr\.?|Professor|Prof\.) )?[A-Z][a-z'-]+(?: [A-Z][a-z'-]+){1,3}",s))
def titled(s):return bool(re.match(r"^(?:Dr\.?|Professor|Prof\.) ",s,re.I)) and named(s)
def parse_frame(s,i):
    # An explicit dated frame. Retain exact source, never fabricate rewritten evidence.
    m=exact(rf"({TERM}) (did not )?({B}|{P})(?: ({TERM}))? in (\d{{4}})",s)
    if m and term(m[1]) and (not m[4] or term(m[4])) and (m[2] or m[3].lower() in set(temporal.PAST.split("|"))|{"retired"}) and not re.search(MODAL,s,re.I):
        return (m[1],verb(m[3]),m[4] or "",int(m[5]),not m[2],i)
    f=prior.raw_frame(s)
    if f:return (*f,i)
    return None
def parse_q(q):
    m=exact(rf"(?:when|in what year|what year) did ({TERM}) ({B})(?: ({TERM}))?",q)
    if m and term(m[1]) and (not m[3] or term(m[3])):return (m[1],verb(m[2]),m[3] or "")
    return None

@dataclass(frozen=True)
class Hypothesis:
    reference:str
    candidate:str
    evidence:tuple
    status:str

class Ledger:
    def __init__(self,scope,bodies):
        self.scope=scope;self.people={};self.possible={};self.roles={};self.aliases={};self.asserted={};self.denied={};self.frames=[];self.opaque=[];self.feature=False
        for i,s in bodies:
            a=exact(rf"({TERM}) is a person",s)
            d=exact(rf"({TERM}) was designed by an architect named ({TERM})",s)
            h=exact(rf"(?:The borough of |The city of |The town of )?({TERM}) was formerly called ({TERM})",s)
            z=exact(rf"({TERM}) (refers to|does not refer to) ({TERM})",s)
            if a and named(a[1]):
                self.people.setdefault(n(a[1]),set()).add(i);continue
            if not d:
                d=exact(rf"({TERM}) was designed by ({TERM})",s)
            if d and named(d[2]) and term(d[1]):
                self.people.setdefault(n(d[2]),set()).add(i);self.roles.setdefault(n("the designer"),[]).append((n(d[2]),i))
                self.roles.setdefault(n("the designer of "+n(d[1])),[]).append((n(d[2]),i));self.feature=True;continue
            if h and term(h[1]) and term(h[2]):
                self.aliases.setdefault(n(h[2]),[]).append((n(h[1]),i));self.feature=True;continue
            if z and term(z[1]) and term(z[3]):
                (self.asserted if z[2].lower()=="refers to" else self.denied).setdefault(n(z[1]),[]).append((n(z[3]),i));self.feature=True;continue
            f=parse_frame(s,i)
            if f:
                self.frames.append(f)
                if f[4]:
                    for a in (f[0],f[2]):
                        if titled(a):self.people.setdefault(n(a),set()).add(i)
                        elif named(a):self.possible.setdefault(n(a),set()).add(i)
            else:self.opaque.append((i,s))
        # Other recognized full-name surface mentions are blockers rather
        # than accepted identities. A non-event sentence must not make a
        # competing surname disappear.
        known={surname(p) for p in self.people}
        for i,s in self.opaque:
            for m in re.finditer(r"\b(?:Dr\. |Professor |Prof\. )?[A-Z][a-z'-]+ [A-Z][a-z'-]+\b",s):
                a=m[0]
                if surname(a) in known and n(a) not in self.people:
                    self.possible.setdefault(n(a),set()).add(i)
        # Titled names in explicit passive frames are parsed via v0.38; only
        # explicit person evidence creates an admissible surname candidate.
        for p,rows in self.people.items():
            self.possible.setdefault(p,set()).update(rows)
        self.surnames={}
        for p,rows in self.possible.items():
            ss=surname(p)
            if ss:self.surnames.setdefault(ss,[]).append((p,tuple(sorted(rows)),p in self.people))
        if self.people:self.feature=True
    def options(self,ref):
        r=n(ref);c={}
        if r in self.roles:
            for p,i in self.roles[r]:c.setdefault(p,[set(),True])[0].add(i)
        elif r in self.aliases:
            for p,i in self.aliases[r]:c.setdefault(p,[set(),True])[0].add(i)
        elif r in self.surnames:
            for p,rows,ok in self.surnames[r]:
                c[p]=[set(rows),ok]
        else:
            return r,(),[]
        # Explicit differentiation only selects an existing supported candidate.
        assertions=self.asserted.get(r,[])
        denied={p for p,i in self.denied.get(r,[])}
        if len({p for p,i in assertions})>1:
            return None,(),[Hypothesis(r,p,tuple(sorted(ds)),"conflicting resolution") for p,(ds,ok) in c.items()]
        if assertions:
            target=assertions[0][0]
            if target not in c or target in denied:
                return None,(),[Hypothesis(r,p,tuple(sorted(ds)),"invalid resolution") for p,(ds,ok) in c.items()]
            for p,(ds,ok) in c.items():
                if p==target:ds.update(i for _,i in assertions)
        else:target=None
        allowed=[p for p,(ds,ok) in c.items() if ok and p not in denied and (target is None or p==target)]
        # An untyped competing name is a blocker, not a reason to rank.
        surviving=[p for p in c if p not in denied and (target is None or p==target)]
        winner=allowed[0] if len(allowed)==len(surviving)==1 else None
        dependencies=set(c[winner][0]) if winner else set()
        if winner:dependencies.update(i for p,i in self.denied.get(r,[]))
        trace=[Hypothesis(r,p,tuple(sorted(ds)),"admitted" if p==winner else ("excluded" if p in denied or (target and p!=target) else "pending")) for p,(ds,ok) in c.items()]
        return winner,tuple(sorted(dependencies)),trace

def proof(scope,bodies,q):
    qq=parse_q(q)
    if not qq:return None
    l=Ledger(scope,bodies)
    if not l.feature:return None
    # Only engage for an actual implicit reference or a hypothesized name
    # within an explicitly marked context; retain native prior behavior elsewhere.
    a,r,b=qq;qa,ad,ah=l.options(a);qb,bd,bh=l.options(b)
    trace=ah+bh;hits=[];ambiguous=False;related=False
    if qa is None or qb is None:return [],"referential query unresolved",trace
    for sa,sr,sb,y,positive,i in l.frames:
        if sr!=r:continue
        ca,sd,sh=l.options(sa);cb,td,th=l.options(sb);trace+=sh+th
        if ca is None or cb is None:
            possible_a=ca==qa or any(h.candidate==qa for h in sh)
            possible_b=cb==qb or any(h.candidate==qb for h in th)
            if possible_a and possible_b:ambiguous=True
            continue
        if (ca,cb)!=(qa,qb):continue
        related=True
        if not positive:return [],"referential negative evidence",trace
        deps=sorted(set((*ad,*bd,*sd,*td))-{i})
        hits.append(dict(value=str(y),citation=i,anchors=deps,key=old.digest(dict(scope=scope,actor=ca,relation=r,patient=cb,year=y,reference_trace=[asdict(x) for x in (*ah,*bh,*sh,*th)]))))
    if ambiguous:return [],"referential competing hypotheses",trace
    # Do not substitute a direct exact-name path unless the extension
    # actually used candidate resolution. Preserve all v0.38 semantics.
    if not trace and not (r=="retire" and titled(a) and related):return None
    if hits and len({h["value"] for h in hits})>1:return [],"referential event conflict",trace
    if hits:
        vv=[v for v,rel in temporal.VERBS.items() if rel==r] or ["retire","retired"]
        refs={qa,qb}|{h.reference for h in trace if h.candidate in (qa,qb)}
        refs.discard("")
        for i,s in l.opaque:
            z=n(s)
            if any(re.search(r"\b"+re.escape(ref)+r"\b",z) for ref in refs) and any(re.search(r"\b"+re.escape(v)+r"\b",z) for v in vv):
                return [],"referential opaque evidence",trace
    return hits,"referential proof" if hits else "referential unknown",trace

def _answer(root,sentences,question):
    if len(sentences)>256 or len(question)>2048 or any(len(s)>8192 for s in sentences):return prior.answer(root,sentences,question)
    scope,q=temporal.scoped_query(question)
    if q is None:return prior.answer(root,sentences,question)
    m=re.match(r"As of sentence (\d+),\s*",q,re.I)
    horizon=int(m[1]) if m else len(sentences)
    if m:q=q[m.end():]
    if not 1<=horizon<=len(sentences):return prior.answer(root,sentences,question)
    try:bodies=temporal.scoped_bodies(sentences[:horizon],scope)
    except ValueError:return prior.answer(root,sentences,question)
    # Explicit v0.38 alias and revision records remain authoritative.
    if any(re.match(r"^(?:Event |Correction )",s,re.I) or re.search(r"\bis (?:not )?also known as\b",s,re.I) for _,s in bodies):
        return prior.answer(root,sentences,question)
    p=proof(scope,bodies,q)
    if p is None:return prior.answer(root,sentences,question)
    hits,reason,trace=p
    timeline=[];hypotheses=[]
    for j in range(1,len(bodies)+1):
        x=proof(scope,bodies[:j],q)
        timeline.append(x[0] if x else [])
        hypotheses.append(dict(evidence_step=bodies[j-1][0]+1,candidates=[asdict(h) for h in x[2]] if x else [],status=x[1] if x else "pending"))
    result=old.gate(root,timeline or [[]],reason,sentences,question)
    result["referential_hypotheses"]=hypotheses
    result["evidence_horizon"]=horizon
    return result

def answer(root,sentences,question):
    result=_answer(root,sentences,question)
    value=result.get("answer")
    # A candidate noun phrase cannot contain an internal sentence boundary.
    # Exempt ordinary name abbreviations and single-letter initials.
    scope,q=temporal.scoped_query(question)
    if value and q and re.match(r"^(?:who|what)\b",q,re.I):
        v=re.sub(r"\b(?:Dr|Prof|Mr|Mrs|Ms|St)\.\s+","",value,flags=re.I)
        v=re.sub(r"\b[A-Z]\.\s+","",v)
        if re.search(r"[.!?]\s+[A-Z]",v):
            return old.gate(root,[[]],"invalid cross-sentence answer span",sentences,question)
    return result

def answer_prompt(root,prompt):
    try:s,q=old.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,s,q)
