"""Native scoped source segmentation and evidence reconstruction.
The original source record is immutable; segmented text is only a proof view.
"""
import re
from dataclasses import dataclass,asdict
import referential_hypotheses as prior
import temporal_causal_semantics as temporal
import semantic_context as old
from recursive_semantics import TERM,term,norm,MODAL

@dataclass(frozen=True)
class Span:
    source:int
    start:int
    end:int
    scope:tuple
    text:str

ABBR={"dr","prof","mr","mrs","ms","st","jr","sr","vs","etc","e.g","i.e","no","fig"}
def split_body(s):
    start=0;out=[]
    for m in re.finditer(r"[.!?]\s+(?=[A-Z])",s):
        p=m.start()
        # Exception for honorifics, initials, and ellipses. Decimal periods
        # do not match the whitespace boundary in the first place.
        prefix=s[:p]
        tok=re.search(r"([A-Za-z.]+)$",prefix)
        if s[p]=="." and (prefix.endswith(".") or (tok and (tok[1].lower() in ABBR or len(tok[1])==1 or re.fullmatch(r"(?:[A-Za-z]\.)+[A-Za-z]",tok[1])))):continue
        if s[start:p+1].strip():
            a=start+len(s[start:p+1])-len(s[start:p+1].lstrip());out.append((a,p+1))
        start=m.end()
    if s[start:].strip():
        a=start+len(s[start:])-len(s[start:].lstrip());out.append((a,len(s.rstrip())))
    return out

def spans(sources):
    out=[]
    for i,s in enumerate(sources):
        tag=old.tag_scope(s)
        if tag is None:
            out.append(Span(i,0,len(s),(),s));continue
        scope,body=tag
        # Use exact body offsets, not a synthesized source string.
        offset=s.rfind(body)
        if offset<0:raise ValueError("scope body not located")
        parts=split_body(body)
        if len(parts)<=1:out.append(Span(i,0,len(s),scope,s));continue
        for a,b in parts:out.append(Span(i,offset+a,offset+b,scope,s[offset+a:offset+b]))
    return out

def scoped_view(span,sources):
    if span.start==0 and span.end==len(sources[span.source]):return span.text
    t=span.text
    for speaker in reversed(span.scope):t=f'{speaker} said “{t}”'
    return t

def selected_body(span,sources,scope):
    v=scoped_view(span,sources);tag=old.tag_scope(v)
    return tag[1].strip().rstrip(".") if tag and tag[0]==scope else None

CORR={"opening":"open","founding":"found","construction":"build","closure":"close","purchase":"buy"}
def correction_proof(parts,sources,scope,q):
    tq=temporal.time_query(q)
    if not tq:return None
    year,actor,rel,patient,passive=tq
    target=patient if passive or patient else actor
    records=[];found=False;bad=False;primary=None;deps=[];active=None;original=None;seen=set();identities=set();related=[]
    for j,p in enumerate(parts):
        s=selected_body(p,sources,scope)
        if s is None:continue
        c=re.fullmatch(rf"The ({'|'.join(CORR)}) year of ({TERM}) was corrected from (\d{{4}}) to (\d{{4}})",s,re.I)
        if c and term(c[2]) and CORR[c[1].lower()]==rel and norm(c[2])==target:
            found=True;from_y,to_y=int(c[3]),int(c[4]);key=(from_y,to_y)
            if key in seen:continue
            seen.add(key)
            if active is None or active!=from_y:bad=True;continue
            active=to_y;primary=j;deps.append(j);records.append(dict(from_year=from_y,to_year=to_y,segment=j))
            continue
        e=temporal.event_from_clause(scope,s,j,None)
        if e and e.year is not None and e.relation==rel and (e.patient==target or (not e.patient and e.actor==target)):
            identities.add((e.actor,e.relation,e.patient,e.passive))
            related.append(j)
        if e and e.year is not None and e.relation==rel and ((passive and e.patient==patient) or (not passive and not e.passive and e.actor==actor and e.patient==patient)):
            if original is None:original=e.year;active=e.year;primary=j;deps.append(j)
            elif e.year!=active:bad=True
        # Explicit negative/opaque related statement prevents correction admission.
        elif target and re.search(r"\b"+re.escape(target)+r"\b",norm(s)) and re.search(r"\b(?:not|never)\b",s,re.I):bad=True
    if not found:return None
    if bad or active is None or len(identities)!=1:return None,"reconstruction correction unresolved",[],records
    return str(active),"reconstruction correction",deps,records

def relative_proof(parts,sources,scope,q):
    tq=temporal.time_query(q)
    # retire is outside earlier temporal lexicon; handle explicit decade only.
    m=re.fullmatch(rf"(?:when|in what year|what year) did ({TERM}) retire",q.strip().rstrip("?"),re.I)
    pred=re.fullmatch(r"(?:when|in what year|what year) was (?:the )?predecessor demolished",q.strip().rstrip("?"),re.I)
    if not (m or pred):return None
    found=[];last=None;ev=[];blocked=False;opaque=[]
    for j,p in enumerate(parts):
        s=selected_body(p,sources,scope)
        if s is None:last=None;continue
        if pred:
            g=re.fullmatch(rf"({TERM}) was rebuilt in (\d{{4}}), and its predecessor had been demolished (one|two|three|four|five|six|seven|eight|nine|ten|\d{{1,2}}) years? earlier",s,re.I)
            if g and term(g[1]) and not re.search(MODAL,s,re.I):
                d=int(g[3]) if g[3].isdigit() else temporal.NUMBERS[g[3].lower()]
                y=int(g[2])-d
                if 1<=y<=9999:found.append((y,[j],norm(g[1])))
            elif re.search(r"\bpredecessor\b",s,re.I) and re.search(r"\bdemolish(?:ed)?\b",s,re.I):blocked=True
            continue
        r=re.fullmatch(rf"({TERM}) retired a decade (later|earlier)",s,re.I)
        if r and norm(r[1])==norm(m[1]):
            if last and last[0].actor==norm(r[1]) and last[0].year is not None:
                year=last[0].year+(10 if r[2].lower()=="later" else -10)
                if 1<=year<=9999:found.append((year,[last[1],j],(last[0].actor,last[0].relation,last[0].patient,last[0].year)))
            else:blocked=True
        e=temporal.event_from_clause(scope,s,j,None)
        if e and e.year is not None:ev.append(e);last=(e,j)
        else:
            last=None
            if not r:opaque.append((j,s))
    if not found:return (None,"relative dependency unresolved",[],[]) if blocked else None
    if len(found)!=1 or blocked:return None,"relative dependency ambiguous",[],[]
    y,ds,k=found[0]
    if m:
        if any((e.actor,e.relation,e.patient)==k[:3] and e.year!=k[3] for e in ev):return None,"relative anchor conflict",[],[]
        verbs=[v for v,vr in temporal.VERBS.items() if vr==k[1]]
        for j,s in opaque:
            z=norm(s)
            if all(re.search(r"\b"+re.escape(x)+r"\b",z) for x in (k[0],k[2]) if x) and any(re.search(r"\b"+re.escape(v)+r"\b",z) for v in verbs):return None,"relative anchor opaque evidence",[],[]
            if re.search(r"\b"+re.escape(norm(m[1]))+r"\b",z) and re.search(r"\bretir(?:e|ed)\b",z):return None,"relative outcome conflict",[],[]
    return str(y),"relative reconstruction",ds,[dict(derived_year=y,dependency=k)]

def ordered_reference_proof(parts,sources,scope,q):
    m=re.fullmatch(rf"Who ({temporal.PAST}) ({TERM})",q.strip().rstrip("?"),re.I)
    if not m or not term(m[2]):return None
    rel=temporal.VERBS[m[1].lower()];target=norm(m[2])
    last=None;hits=[];seen=False;blocked=False;opaque=[]
    for j,p in enumerate(parts):
        s=selected_body(p,sources,scope)
        if s is None:last=None;continue
        a=re.fullmatch(rf"({TERM}) introduced ({TERM}) and ({TERM})",s,re.I)
        if a and all(term(x) for x in a.groups()) and norm(a[2])!=norm(a[3]):
            last=(j,a[2],a[3]);continue
        b=re.fullmatch(rf"The (former|latter) ({temporal.PAST}) ({TERM})",s,re.I)
        if b and temporal.VERBS[b[2].lower()]==rel and norm(b[3])==target:
            seen=True
            if last is None:blocked=True
            else:hits.append((last[1 if b[1].lower()=="former" else 2],[last[0],j]))
        else:opaque.append(s)
        last=None
    if not seen:return None
    if blocked or len(hits)!=1:return None,"ordered reference unresolved",[],[]
    value,ds=hits[0]
    forms=[v for v,r in temporal.VERBS.items() if r==rel]
    if any(re.search(r"\b"+re.escape(target)+r"\b",norm(s)) and any(re.search(r"\b"+re.escape(v)+r"\b",s,re.I) for v in forms) for s in opaque):return None,"ordered reference competing evidence",[],[]
    return value,"ordered reference reconstruction",ds,[dict(referent=value,order="explicit two-member list")]

def infer(root,parts,sources,scope,q):
    for fn in (correction_proof,relative_proof,ordered_reference_proof):
        x=fn(parts,sources,scope,q)
        if x is not None:
            value,reason,ds,records=x
            return value,reason,ds,records
    view=[scoped_view(p,sources) for p in parts]
    rq=", ".join([f"According to {s}" for s in scope]+[q]) if scope else q
    r=prior.answer(root,view,rq)
    value=r.get("answer")
    # Relative descriptions alone are not named identity answers.
    if value and re.match(r"^who\b",q,re.I) and re.fullmatch(r"(?:the )?(?:younger|older|former|latter|first|second)(?: one)?",value,re.I):
        return None,"unresolved descriptive identity",[],[]
    if value is None:return None,r.get("reason","segmented abstention"),[],[]
    ids=[*r.get("anchors",[]),r["citation"]]
    if any(type(i) is not int or not 0<=i<len(parts) for i in ids):return None,"invalid segment citation",[],[]
    return value,"segmented "+r["reason"],ids,[]

def answer(root,sentences,question):
    if len(sentences)>256 or len(question)>2048 or any(len(s)>8192 for s in sentences):return prior.answer(root,sentences,question)
    scope,q=temporal.scoped_query(question)
    if q is None:return prior.answer(root,sentences,question)
    m=re.match(r"As of sentence (\d+),\s*",q,re.I);h=int(m[1]) if m else len(sentences)
    if m:q=q[m.end():]
    if not 1<=h<=len(sentences):return prior.answer(root,sentences,question)
    try:parts=spans(sentences[:h])
    except ValueError:return prior.answer(root,sentences,question)
    changed=len(parts)!=h
    special=correction_proof(parts,sentences,scope,q) is not None or relative_proof(parts,sentences,scope,q) is not None or ordered_reference_proof(parts,sentences,scope,q) is not None
    if m and not special and h<len(sentences):
        # A historical query may precede an explicit correction in the
        # full source set. Detect only the bounded correction protocol.
        try:special=correction_proof(spans(sentences),sentences,scope,q) is not None
        except ValueError:pass
    if not changed and not special:return prior.answer(root,sentences,question)
    if len(parts)>128:return old.gate(root,[[]],"segmentation bounds",sentences,question)
    # Process original source prefixes, not invented receipt times.
    timeline=[];steps=[];reason="segmentation no support"
    for k in range(h):
        active=[p for p in parts if p.source<=k]
        value,reason,ids,records=infer(root,active,sentences,scope,q)
        support=[active[i] for i in ids] if value is not None else []
        if support:
            primary=support[-1]
            proof=dict(value=value,citation=primary.source,anchors=sorted({p.source for p in support}-{primary.source}),key=old.digest(dict(scope=scope,spans=[asdict(p) for p in support],reconstruction=records)))
            timeline.append([proof])
        else:timeline.append([])
        steps.append(dict(source_step=k+1,answer=value,reason=reason,support_spans=[asdict(p) for p in support],reconstruction=records))
    result=old.gate(root,timeline,reason,sentences,question)
    result["segmentation"]=[asdict(p) for p in parts]
    result["reconstruction_trace"]=steps
    result["evidence_horizon"]=h
    return result

def answer_prompt(root,prompt):
    try:s,q=old.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,s,q)
