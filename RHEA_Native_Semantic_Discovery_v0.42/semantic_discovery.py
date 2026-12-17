"""Native open-predicate candidate discovery, exact role/provenance gating.
Finite structural grammar, dynamically generated inflections, no model/embedding.
"""
import re
from dataclasses import dataclass,asdict
import semantic_dependency as prior
import contextual_segmentation as seg
import temporal_causal_semantics as temporal
import recursive_semantics as grammar
import semantic_context as old
WORD=r"[A-Za-z][A-Za-z'-]*"
MONTH=r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
DATE=rf"(?:{MONTH} \d{{1,2}}, \d{{4}}|{MONTH} \d{{4}}|(?:the )?(?:spring|summer|autumn|fall|winter) of \d{{4}}|\d{{4}}(?:[–-]\d{{4}})?)"
FORBID=r"\b(?:said|reported|claimed|believed|thought|according|if|unless|whether|although|because|whereas|while|after|before|not|never|would|could|might|should|may|was|were|is|are|has|have|had|did|does|do|who|which|that|then|and|or|but)\b"
PREP=r"(?:to|with|for|from|on|against|about|into|of)"
@dataclass(frozen=True)
class Plan:
    slot:str
    forms:tuple
    actor:str
    patient:str
    prep:str
    year_only:bool=False
@dataclass(frozen=True)
class Candidate:
    value:str
    segment:int
    start:int
    end:int
    actor:str
    predicate:str
    patient:str
    positive:bool

def n(s):return grammar.norm(s)
def trim(s):return s.strip().rstrip(".")
def full(p,s):return re.fullmatch(p,trim(s),re.I)
def noun(s):
    s=s.strip()
    return bool(s and len(s)<=150 and len(s.split())<=18 and not re.search(FORBID,s,re.I) and not re.search(r"[,;:!?\[\]{}()]",s) and re.fullmatch(r"[\w][\w .&'’–\-]*",s,re.UNICODE))
def literal(s):return re.sub(r"^(?:the|a|an) ","",n(s))
def same(a,b):return literal(a)==literal(b)
def patient_match(a,b):
    # Explicit dependent of-phrase can refine the already named patient.
    x,y=literal(a),literal(b)
    return x==y or (y and x.startswith(y+" of "))
def forms(w):
    w=w.lower()
    if w in temporal.VERBS:
        k=temporal.VERBS[w]
        return tuple(sorted({x for x,v in temporal.VERBS.items() if v==k}|{w},key=lambda x:(-len(x),x)))
    if len(w)<4 or not re.fullmatch(r"[a-z]+",w):return ()
    roots={w}
    if w.endswith("ied"):roots.add(w[:-3]+"y")
    elif w.endswith("ed"):roots.update((w[:-2],w[:-1]))
    elif w.endswith("ing"):roots.update((w[:-3],w[:-3]+"e"))
    elif w.endswith("s") and not w.endswith("ss"):roots.add(w[:-1])
    out={w}
    for r in roots:
        if len(r)<3:continue
        out.add(r)
        if r.endswith("e"):out.update((r+"d",r[:-1]+"ing",r+"s"))
        elif r.endswith("y") and r[-2] not in "aeiou":out.update((r[:-1]+"ied",r[:-1]+"ies",r+"ing"))
        else:out.update((r+"ed",r+"s",r+"ing"))
    return tuple(sorted(out,key=lambda x:(-len(x),x)))
def split_prep(s):
    m=re.match(rf"^({PREP})\s+(.+)$",s,re.I)
    return (m[1].lower(),m[2]) if m else ("",s)
def plan(q):
    q=q.strip().rstrip("?")
    m=full(r"(?:what is the name given to|what (?:is|was) the name for) (.+)",q)
    if m and noun(m[1]):return Plan("label",(),m[1],"","")
    m=full(r"(?:what|who) (?:is|was|are|were) (.+) (?:called|known as)",q)
    if m and noun(m[1]):return Plan("label",(),m[1],"","")
    m=full(rf"(when|in what year|what year) (?:was|were) (.+?) ({WORD})",q)
    if m and noun(m[2]) and (m[3].lower().endswith("ed") or m[3].lower() in grammar.PAST):
        f=forms(m[3]);return Plan("passive_time",f,"",m[2],"",m[1].lower()!="when") if f else None
    # Unknown verb is discovered at the subject/predicate boundary using
    # a candidate split; ambiguity in question structure is rejected.
    m=full(r"(when|in what year|what year|where|what|who) did (.+)",q)
    if m:
        rest=m[2].split();opts=[]
        for i in range(1,len(rest)):
            a=" ".join(rest[:i]);w=rest[i];b=" ".join(rest[i+1:]);p,b=split_prep(b)
            if not noun(a) or not re.fullmatch(WORD,w) or (b and not noun(b)):continue
            # Date/place asks require a complete argument (or intransitive
            # candidate). Object-slot asks must end at predicate/preposition.
            slot=m[1].lower()
            if slot in ("what","who") and b:continue
            if slot not in ("what","who") and not b and p:continue
            f=forms(w)
            if f:opts.append(Plan("object" if slot in ("what","who") else ("place" if slot=="where" else "time"),f,a,b,p,slot in ("in what year","what year")))
        return tuple(opts) if opts else None
    m=full(rf"Who ({WORD}) (.+)",q)
    if m and (m[1].lower().endswith(("ed","s")) or m[1].lower() in grammar.PAST):
        p,b=split_prep(m[2]);f=forms(m[1])
        if f and noun(b):return Plan("actor",f,"",b,p)
    return None

def extraction_body(s):
    # Only a paired comma-delimited relative appositive in the actor phrase
    # is removed for parsing. The actor and answer still map to original.
    m=re.match(r"^([^,]+),\s*(?:who|which)\s+[^,]+,\s*(.+)$",s,re.I)
    return m[1]+" "+m[2] if m and noun(m[1]) else s
def candidate(s,p,j):
    if re.search(grammar.MODAL,s,re.I):return None
    if p.slot=="label":
        m=full(r"(.+?) (?:is|was|are|were) (not )?(?:referred to as|called|known as|named) (.+)",s)
        if m and same(m[1],p.actor) and noun(m[3]):
            return cand(m[3],s,j,m[1],"label",m[3],not m[2])
        return None
    f="|".join(map(re.escape,p.forms));body=extraction_body(s)
    if re.search(r"\b(?:if|unless|although|because|whereas|said|reported|claimed|according|would|could|might|may|should)\b",body,re.I):return None
    # Passive role extraction: patient, predicate, optional explicit
    # temporal adjunct, and by-agent; agent never substituted for patient.
    m=full(rf"(.+?) (?:was|were|is|are) (not )?({f})(?: (?:in|on|during) ({DATE}))? by (.+)",body)
    if m and noun(m[1]) and noun(m[5]):
        a,b=m[5],m[1];positive=not m[2]
        if p.prep:return None
        if p.slot in ("actor","passive_time") and not patient_match(b,p.patient):return None
        if p.slot in ("time","place","object") and (not same(a,p.actor) or (p.patient and not patient_match(b,p.patient))):return None
        value=a if p.slot=="actor" else b if p.slot=="object" else m[4] if p.slot in ("time","passive_time") else None
        return cand(value,s,j,a,m[3],b,positive,p.year_only)
    if p.slot=="passive_time":
        m=full(rf"(.+?) (?:was|were|is|are) (not )?({f}) (?:in|on|during) ({DATE})",body)
        if m and noun(m[1]) and patient_match(m[1],p.patient):
            return cand(m[4],s,j,"",m[3],m[1],not m[2],p.year_only)
        return None
    # Active frame, exact predicate and role slots. The auxiliary and
    # negation are separate from the lexical predicate.
    m=full(rf"(.+?) (did not |has not |have not |had not |has |have |had )?({f})(?: (.+))?",body)
    if not m or not noun(m[1]):return None
    a,tail=m[1],m[4] or "";positive=not (m[2] and "not" in m[2].lower())
    if p.slot=="passive_time":return None
    prep,b=split_prep(tail) if p.prep else ("",tail)
    if prep!=p.prep:return None
    tm=full(rf"(.*?)(?:\s+|^)(?:in|on|during) ({DATE})",b)
    date=None;place=None
    if tm:b=tm[1].strip();date=tm[2]
    else:
        lm=full(rf"(.*?)(?:\s+|^)(?:in|at) (.+)",b)
        if lm and noun(lm[2]):b=lm[1].strip();place=lm[2]
    if b and not noun(b):return None
    if p.slot=="actor":
        if not patient_match(b,p.patient):return None
        v=a
    else:
        if not same(a,p.actor) or (p.patient and not patient_match(b,p.patient)) or (not p.patient and p.slot in ("time","place") and b):return None
        v=b if p.slot=="object" else date if p.slot=="time" else place
    return cand(v,s,j,a,m[3],b,positive,p.year_only)
def cand(v,s,j,a,verb,b,positive,year_only=False):
    if not v:return None
    if year_only:
        years=re.findall(r"\b\d{4}\b",v)
        if len(years)!=1:return None
        v=years[0]
    i=s.find(v)
    if i<0:return None
    return Candidate(v,j,i,i+len(v),a,verb,b,positive)

def solve(parts,sources,scope,q):
    pp=plan(q)
    if not pp:return None
    plans=pp if isinstance(pp,tuple) else (pp,)
    all_hits=[];trace=[];valid_plans=[]
    for p in plans:
        found=[];unknown=[]
        for j,x in enumerate(parts):
            s=seg.selected_body(x,sources,scope)
            if s is None:continue
            c=candidate(s,p,j)
            if c:found.append(c)
            elif re.search(grammar.MODAL,s,re.I):continue
            else:
                # Opaque related clause can veto only when all explicit
                # arguments and a predicate form are present.
                args=[v for v in (p.actor,p.patient) if v]
                if args and all(re.search(r"\b"+re.escape(literal(v))+r"\b",literal(s)) for v in args) and any(re.search(r"\b"+re.escape(f)+r"\b",s,re.I) for f in p.forms):unknown.append(j)
        trace.append(dict(plan=asdict(p),candidates=[asdict(x) for x in found],opaque_related=unknown))
        if not found:continue
        if any(not x.positive for x in found) or unknown:return None,"discovery contradictory or unresolved evidence",[],trace
        if len({n(x.value) for x in found})!=1:return None,"discovery competing values",[],trace
        valid_plans.append(p);all_hits.append(found[0])
    if not all_hits:return None,"discovery no proof",[],trace
    # An elliptical alternative account is not independent evidence of
    # the same event. Defer to reconciliation rather than selecting a date.
    for x in parts:
        b=seg.selected_body(x,sources,scope)
        if b and re.search(r"\b(?:alternative|conflicting|contrary|different) (?:account|report|version|record)\b|\b(?:rather than|instead|corrected|correction|revised)\b",b,re.I):
            return None,"discovery unresolved alternative account",[],trace
    # Do not rank competing parse/answer hypotheses by lexical overlap.
    if len(valid_plans)!=1:return None,"discovery competing question plans",[],trace
    return all_hits[0].value,"native discovery proof",[all_hits[0].segment],trace

def answer(root,sentences,question):
    base=prior.answer(root,sentences,question)
    if base["answer"] is not None:return base
    # A governed prior hypothesis or previously supported claim must not be resurrected.
    if base.get("referential_hypotheses") or any(t.get("roots",0) for t in base.get("trace",[])):return base
    reason=base.get("reason","").lower()
    if any(w in reason for w in ("conflict","contradiction","ambig","negative","unresolved","invalid","malformed","bound","equivocation","revok")):return base
    if len(sentences)>256 or len(question)>2048 or any(len(s)>8192 for s in sentences):return base
    scope,q=temporal.scoped_query(question)
    if q is None:return base
    m=re.match(r"As of sentence (\d+),\s*",q,re.I);h=int(m[1]) if m else len(sentences)
    if m:q=q[m.end():]
    if not 1<=h<=len(sentences):return base
    try:parts=seg.spans(sentences[:h])
    except ValueError:return base
    if len(parts)>128:return base
    # Retain v0.38/v0.40 authority for explicit correction and identity records.
    if any(re.search(r"\b(?:supersedes|was corrected from|also known as|refers to)\b",p.text,re.I) for p in parts):return base
    final=solve(parts,sentences,scope,q)
    if final is None:return base
    value,why,ids,tr=final
    timeline=[];history=[]
    for k in range(h):
        active=[p for p in parts if p.source<=k]
        z=solve(active,sentences,scope,q)
        if z is None:timeline.append([]);continue
        v,r,ds,tt=z;support=[active[i] for i in ds]
        if v is not None and support:
            p=support[-1];timeline.append([dict(value=v,citation=p.source,anchors=sorted({x.source for x in support}-{p.source}),key=old.digest(dict(scope=scope,span=asdict(p),value=v,query=q)))])
        else:timeline.append([])
        history.append(dict(source_step=k+1,answer=v,reason=r,candidate_plans=tt,support_spans=[asdict(p) for p in support]))
    r=old.gate(root,timeline or [[]],why,sentences,question)
    r["discovery_trace"]=history;r["evidence_horizon"]=h
    return r

def answer_prompt(root,prompt):
    try:s,q=old.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,s,q)
