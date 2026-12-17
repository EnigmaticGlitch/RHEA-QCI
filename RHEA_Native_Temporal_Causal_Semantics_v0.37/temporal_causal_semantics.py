"""Scoped temporal/causal proof supplement to RHEA v0.36, no external NLP.
Event time is semantic data; no receipt or processing clock becomes event time.
"""
from dataclasses import dataclass,asdict,replace
import re
import recursive_semantics as prior
import semantic_context as old

TERM=prior.TERM
NUM=prior.NUM
ORD=r"(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth|fourteenth|fifteenth|sixteenth|seventeenth|eighteenth|nineteenth|twentieth|twenty-first)"
PERIOD=rf"(?:the )?(?:early |mid-|mid |late )?{ORD} century"
REL=r"(?:[1-9]\d{0,2}|one|two|three|four|five|six|seven|eight|nine|ten|several|many|a few) years? (?:later|earlier)"
VERBS=dict(prior.FORMS,reopen="reopen",reopened="reopen",abandon="abandon",abandoned="abandon",cancel="cancel",cancelled="cancel",canceled="cancel",collapse="collapse",collapsed="collapse",install="install",installed="install")
BASE="|".join(sorted(VERBS,key=len,reverse=True))
PAST="|".join(sorted(set(prior.PAST)|{"reopened","abandoned","cancelled","canceled","collapsed","installed"},key=len,reverse=True))
NUMBERS={v:i for i,v in enumerate(("zero","one","two","three","four","five","six","seven","eight","nine","ten"))}

def norm(s):return prior.norm(s)
def full(p,s):return re.fullmatch(p,s.strip().rstrip("."),re.I)
def entity(s):return prior.term(s)
def article(s):return re.sub(r"^(?:the|a|an) ","",norm(s))
def scoped_query(q):
    scope=[];q=q.strip().rstrip("?")
    while (m:=re.match(r"According to (.+?),\s*",q,re.I)):
        scope.append(norm(m[1]));q=q[m.end():]
        if len(scope)>8:return None,None
    return tuple(scope),q

@dataclass(frozen=True)
class Event:
    scope:tuple
    actor:str
    relation:str
    patient:str
    time_surface:str
    time_kind:str
    year:int|None
    offset:int|None
    citation:int
    anchor:int|None
    anchor_event:str|None
    passive:bool=False
    clause:str=""

def event_id(e):return old.digest(asdict(e))

def time_query(q):
    m=full(rf"(when|in what year|what year) (?:was|were) ({TERM}) ({PAST})",q)
    if m and entity(m[2]):return (m[1].lower()!="when","",VERBS[m[3].lower()],article(m[2]),True)
    m=full(rf"(when|in what year|what year) did ({TERM}) ({BASE})(?: ({TERM}))?",q)
    if m and entity(m[2]) and (not m[4] or entity(m[4])):return (m[1].lower()!="when",article(m[2]),VERBS[m[3].lower()],article(m[4] or ""),False)
    return None

def event_from_clause(scope,s,i,anchor):
    # Explicit absolute year, century period, or relative offset; the latter
    # can only bind to one immediately preceding parsed event in same scope.
    if re.search(prior.MODAL,s,re.I) or re.search(r"\b(?:not|never|or|either|said|claimed|denied)\b",s,re.I):return None
    m=full(rf"({TERM}) (?:was|were) ({PAST}) (?:in|during) ({PERIOD}|\d{{4}})",s)
    if m and entity(m[1]):return Event(scope,"",VERBS[m[2].lower()],article(m[1]),m[3],"year" if m[3].isdigit() else "period",int(m[3]) if m[3].isdigit() else None,None,i,None,None,True)
    m=full(rf"({TERM}) ({PAST})(?: ({TERM}))? (?:in|during) ({PERIOD}|\d{{4}})",s)
    if m and entity(m[1]) and (not m[3] or entity(m[3])):return Event(scope,article(m[1]),VERBS[m[2].lower()],article(m[3] or ""),m[4],"year" if m[4].isdigit() else "period",int(m[4]) if m[4].isdigit() else None,None,i,None,None)
    # Explicit directional movement with a dated destination is a separate
    # event frame, not a location/date assertion about the destination.
    m=full(rf"({TERM}) moved to ({TERM}) in (\d{{4}})",s)
    if m and entity(m[1]) and entity(m[2]):return Event(scope,article(m[1]),"move-to",article(m[2]),m[3],"year",int(m[3]),None,i,None,None)
    # Restrict relative facts to asserted active event frames.
    m=full(rf"({TERM}) ({PAST})(?: ({TERM}))? ({REL})",s)
    if m and entity(m[1]) and (not m[3] or entity(m[3])) and anchor:
        n=m[4].split()[0].lower(); delta=int(n) if n.isdigit() else NUMBERS.get(n)
        if delta is not None and m[4].lower().endswith("earlier"):delta=-delta
        y=anchor.year+delta if anchor.year is not None and delta is not None else None
        if y is not None and not 1<=y<=9999:y=None
        return Event(scope,article(m[1]),VERBS[m[2].lower()],article(m[3] or ""),m[4],"relative",y,delta,i,anchor.citation,event_id(anchor))
    return None

def scoped_bodies(sentences,scope):
    out=[]
    for i,s in enumerate(sentences):
        tag=old.tag_scope(s)
        if tag and tag[0]==scope:out.append((i,tag[1].strip().rstrip(".")))
    return out

def event_graph(bodies,scope):
    events=[];anchor=None;last=-2
    for i,text in bodies:
        if i!=last+1:anchor=None
        last=i
        for s in text.split(";"):
            s=s.strip();e=event_from_clause(scope,s,i,anchor)
            if e:
                e=replace(e,clause=s)
                events.append(e); anchor=e
            else:
                # Allow an unambiguous existing native dated atom as anchor.
                facts=prior.simple(s,scope,i)
                if len(facts)==1 and facts[0].polarity and facts[0].time and re.fullmatch(r"\d{4}",facts[0].time):
                    f=facts[0];anchor=Event(scope,article(f.subject_surface),f.relation,article(f.surface),f.time,"year",int(f.time),None,i,None,None)
                    anchor=replace(anchor,clause=s)
                    events.append(anchor)
                else:anchor=None
    return events

def hit(value,i,record,anchors=()):
    return dict(value=value,citation=i,anchors=sorted(set(anchors)-{i}),key=old.digest(record))

def relevant(s,terms,verbs):
    return all(re.search(r"\b"+re.escape(t)+r"\b",article(s)) for t in terms if t) and any(re.search(r"\b"+re.escape(v)+r"\b",s,re.I) for v in verbs)

def temporal(bodies,scope,q,all_sentences):
    tq=time_query(q)
    if not tq:return None
    year,actor,rel,patient,passive=tq
    events=event_graph(bodies,scope)
    def match(e):return e.relation==rel and e.patient==patient and ((passive and (e.passive or e.actor)) or (not e.passive and e.actor==actor))
    matches=[e for e in events if match(e)]
    # A factual nominalization under explicit "following the construction"
    # is a narrow event mention, not general presupposition resolution.
    if passive and rel=="build" and not matches:
        for i,s in bodies:
            m=full(rf"({TERM}) (?:expanded|grew rapidly|grew) following the construction of (a|an|the) ({TERM}) in (?:the )?({PERIOD})",s)
            if m and entity(m[1]) and entity(m[3]) and not re.search(prior.MODAL,s,re.I):
                mention=article(m[3]);head=mention.split()[-1]
                # Unique head mention across selected scope; never choose
                # between two bridges/harbors identified by the same noun.
                if (patient==mention or patient==head) and sum(len(re.findall(r"\b"+re.escape(head)+r"\b",t,re.I)) for _,t in bodies)==1:
                    matches.append(Event(scope,"",rel,patient,m[4],"period",None,None,i,None,None,True,s))
    if not matches or all(e.time_kind=="year" for e in matches):return None
    terms=[actor,patient];verbs=[v for v,r in VERBS.items() if r==rel]
    parsed={(e.citation,e.clause) for e in matches}
    clauses=[(i,c.strip()) for i,s in bodies for c in s.split(";")]
    # Do not override a competing related unparsed assertion, even within
    # the same source sentence. A citation index is not a clause identity.
    for i,s in clauses:
        if (i,s) not in parsed and relevant(s,terms,verbs):return [],"temporal unresolved evidence",matches
    if year and any(e.year is None for e in matches):return [],"temporal precision unavailable",matches
    # A derived year and an explicit year can corroborate. In surface-time
    # queries prefer explicit year only when every matching event resolves to it.
    years={e.year for e in matches}
    if len(years)>1 or (None in years and len({norm(e.time_surface) for e in matches})>1):return [],"temporal conflict",matches
    # Never turn vague intervals into a guessed numeric date.
    if year:value=str(matches[0].year)
    elif len({norm(e.time_surface) for e in matches})==1:value=matches[0].time_surface
    elif len(years)==1 and None not in years:value=str(next(iter(years)))
    else:return [],"temporal conflict",matches
    # Preserve full chain of source indices for recursively relative events.
    # A relative proof cannot rely on a contested antecedent year.
    anchors=set()
    byid={event_id(e):e for e in events}
    proof_events={event_id(e):e for e in matches}
    for e in matches:
        a=e
        while a.anchor is not None:
            anchors.add(a.anchor)
            a=byid.get(a.anchor_event)
            if a is None:break
            proof_events[event_id(a)]=a
            peers=[p for p in events if (p.actor,p.relation,p.patient,p.passive)==(a.actor,a.relation,a.patient,a.passive)]
            if any(p.year!=a.year or (a.year is None and norm(p.time_surface)!=norm(a.time_surface)) for p in peers):
                return [],"temporal anchor conflict",list(proof_events.values())
            af=[a.actor,a.patient]
            av=[v for v,r in VERBS.items() if r==a.relation] or (["move","moved"] if a.relation=="move-to" else [])
            identities={(p.citation,p.clause) for p in peers}
            if any((i,t) not in identities and relevant(t,af,av) for i,t in clauses):
                return [],"temporal anchor unresolved evidence",list(proof_events.values())
        anchors.add(e.citation)
    evidence=list(proof_events.values())
    return [hit(value,matches[0].citation,[asdict(e) for e in evidence],anchors)],"temporal proof",evidence

def explicit_cause(s):
    if re.search(prior.MODAL,s,re.I) or re.search(r"\b(?:not|never|or|said|claimed|denied)\b",s,re.I):return False
    m=full(rf"({TERM}) ({PAST})(?: ({TERM}))?",s)
    return bool(m and entity(m[1]) and (not m[3] or entity(m[3])))

def causal(bodies,q):
    m=full(rf"what caused ({TERM}) to ({BASE})(?: ({TERM}))?",q)
    why=False
    if not m:m=full(rf"why did ({TERM}) ({BASE})(?: ({TERM}))?",q);why=True
    if not m or not entity(m[1]) or (m[3] and not entity(m[3])):return None
    actor,verb,patient=article(m[1]),VERBS[m[2].lower()],article(m[3] or "")
    hits=[];related=[]
    for i,s in bodies:
        if not relevant(s,[actor,patient],[v for v,r in VERBS.items() if r==verb]):continue
        related.append(i)
        if re.search(prior.MODAL,s,re.I) or re.search(r"\b(?:not|never|or|said|claimed|denied)\b",s,re.I):continue
        a=full(rf"({TERM}) (?:forced|caused|prompted) ({TERM}) to ({BASE})(?: ({TERM}))?",s)
        if a and entity(a[1]) and entity(a[2]) and (not a[4] or entity(a[4])) and (article(a[2]),VERBS[a[3].lower()],article(a[4] or ""))==(actor,verb,patient):
            hits.append(hit(a[1],i,dict(cause=a[1],effect=(actor,verb,patient),operator="explicit-causal")))
        b=full(rf"({TERM}) ({PAST})(?: ({TERM}))? because (.+)",s)
        if why and b and entity(b[1]) and (not b[3] or entity(b[3])) and (article(b[1]),VERBS[b[2].lower()],article(b[3] or ""))==(actor,verb,patient) and len(b[4])<=200 and explicit_cause(b[4]):
            hits.append(hit(b[4],i,dict(cause=b[4],effect=(actor,verb,patient),operator="because")))
    if hits and set(related)-{h["citation"] for h in hits}:return [],"causal unresolved evidence",[]
    if len({norm(h["value"]) for h in hits})>1:return [],"causal ambiguity",[]
    return hits,"causal proof" if hits else "causal unknown",[]

def quantity(bodies,q):
    m=full(rf"how many ({TERM}) occupy ({TERM})",q)
    if not m or not entity(m[1]) or not entity(m[2]):return None
    unit,location=article(m[1]),article(m[2]);hits=[];related=[]
    for i,s in bodies:
        if not relevant(s,[unit,location],["occupy","occupied"]):continue
        related.append(i)
        a=full(rf"({NUM}) ({TERM}) occupy ({TERM})(?:, with (.+))?",s)
        if a and entity(a[2]) and entity(a[3]) and (article(a[2]),article(a[3]))==(unit,location) and not re.search(prior.MODAL,s,re.I):
            hits.append(hit(a[1],i,dict(unit=unit,location=location,count=a[1])))
    if hits and set(related)-{h["citation"] for h in hits}:return [],"quantity unresolved evidence",[]
    if len({norm(h["value"]) for h in hits})>1:return [],"quantity conflict",[]
    return hits,"quantity proof" if hits else "quantity unknown",[]

def answer(root,sentences,question):
    if len(sentences)>256 or len(question)>2048 or any(len(s)>8192 for s in sentences):return prior.answer(root,sentences,question)
    scope,q=scoped_query(question)
    if q is None:return prior.answer(root,sentences,question)
    try:bodies=scoped_bodies(sentences,scope)
    except ValueError:return prior.answer(root,sentences,question)
    p=temporal(bodies,scope,q,sentences)
    if p is None:p=causal(bodies,q)
    if p is None:p=quantity(bodies,q)
    base=prior.answer(root,sentences,question)
    if p is None:return base
    hits,reason,events=p
    if base["reason"] in ("contradiction","compositional contradiction","invalid reference","equivocation","ambiguous correction referent","malformed scope","nonunique year interval"):return base
    if base["answer"] is not None and hits and norm(base["answer"])!=norm(hits[0]["value"]):
        hits=[];reason="legacy/temporal disagreement"
    result=old.gate(root,[hits],reason,sentences,question)
    result["temporal_events"]=[asdict(e) for e in events]
    result["proof_status"]="supported" if result["answer"] is not None else ("conflict" if any(x in reason for x in ("conflict","disagreement","ambiguity")) else "unresolved")
    return result

def answer_prompt(root,prompt):
    try:s,q=old.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,s,q)
