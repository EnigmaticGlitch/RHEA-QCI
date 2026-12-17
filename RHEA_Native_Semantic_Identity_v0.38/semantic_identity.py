"""Native RHEA scoped identity and revision ledger; no learned NLP.
Identity links are explicit, directional and local to a source scope.
"""
import re
from dataclasses import dataclass,asdict
import temporal_causal_semantics as prior
import semantic_context as old
from recursive_semantics import simple, term, norm, parse_query, TERM, MODAL
from temporal_causal_semantics import BASE, PAST, REL, VERBS, NUMBERS

def exact(p,s):return re.fullmatch(p,s.strip().rstrip("."),re.I)
def name(s):return norm(s)
def valid(s):return bool(s) and term(s)
def bound(s):
    return not re.search(MODAL,s,re.I) and not re.search(r"\b(?:not|never|or|said|claimed|denied)\b",s,re.I)

@dataclass(frozen=True)
class Binding:
    alias:str
    canonical:str
    citation:int

@dataclass(frozen=True)
class Frame:
    actor:str
    relation:str
    patient:str
    year:int
    citation:int
    anchors:tuple
    polarity:bool=True
    temporal_deps:tuple=()

class IdentityLedger:
    def __init__(self,scope,bodies):
        self.scope=scope;self.links={};self.types={};self.invalid=set();self.declarations=set();self.bindings=[]
        for i,s in bodies:
            m=exact(rf"({TERM}) is also known as ({TERM})",s)
            if m and valid(m[1]) and valid(m[2]):
                a,b=name(m[1]),name(m[2]);self.links.setdefault(b,[]).append((a,i));self.bindings.append(Binding(b,a,i));self.declarations.add(i);continue
            m=exact(rf"({TERM}) is not also known as ({TERM})",s)
            if m and valid(m[1]) and valid(m[2]):
                self.invalid.update((name(m[1]),name(m[2])));self.declarations.add(i);continue
            m=exact(rf"({TERM}) is (?:a|an) (person|organization|object|place)",s)
            if m and valid(m[1]):
                self.types.setdefault(name(m[1]),[]).append((m[2].lower(),i));self.declarations.add(i)
    def resolve(self,x):
        a=name(x);seen=set();anchors=[]
        while a in self.links:
            if a in seen or a in self.invalid or len(seen)>=16:return None,()
            seen.add(a);links=self.links[a]
            if len({t for t,i in links})!=1:return None,()
            t=links[0][0];anchors.extend(i for _,i in links);a=t
        if a in self.invalid:return None,()
        return a,tuple(sorted(set(anchors)))
    def kind(self,x):
        found=[]
        for a,rows in self.types.items():
            k,dep=self.resolve(a)
            if k==x:found.extend((t,i,dep) for t,i in rows)
        if len({t for t,_,_ in found})!=1:return None,()
        return found[0][0],tuple(sorted({i for _,i,_ in found}|{j for _,_,ds in found for j in ds}))
    def contested(self):
        # A collision contaminates all possible roots of this exact alias.
        out=set(self.invalid)
        for a,links in self.links.items():
            if self.resolve(a)[0] is None:
                out.add(a)
                for t,_ in links:
                    out.add(t);k,_=self.resolve(t)
                    if k:out.add(k)
        return out

def raw_frame(s):
    # Explicit dated action, with narrow intransitive resign extension.
    m=exact(rf"({TERM}) ({PAST}|resigned)(?: ({TERM}))? in (\d{{4}})",s)
    if m and valid(m[1]) and (not m[3] or valid(m[3])) and bound(s):
        return m[1],VERBS.get(m[2].lower(),"resign"),m[3] or "",int(m[4]),True
    m=exact(rf"({TERM}) did not ({BASE}|resign)(?: ({TERM}))? in (\d{{4}})",s)
    if m and valid(m[1]) and (not m[3] or valid(m[3])):
        return m[1],VERBS.get(m[2].lower(),"resign"),m[3] or "",int(m[4]),False
    # Reuse the native atom for a dated unambiguous passive/active clause.
    facts=simple(s,(),0)
    if len(facts)==1 and facts[0].time and re.fullmatch(r"\d{4}",facts[0].time):
        f=facts[0]
        return f.subject_surface,f.relation,f.surface,int(f.time),f.polarity
    return None

def bind_frame(raw,i,ledger,extra=()):
    a,r,b,y,p=raw;aa,ad=ledger.resolve(a);bb,bd=ledger.resolve(b)
    if aa is None or bb is None:return None
    return Frame(aa,r,bb,y,i,tuple(sorted(set((*ad,*bd,*extra))-{i})),p)

def question_frame(q,ledger):
    m=exact(rf"(?:when|in what year|what year) did ({TERM}) ({BASE}|resign)(?: ({TERM}))?",q)
    if not m or not valid(m[1]) or (m[3] and not valid(m[3])):return None
    a,ad=ledger.resolve(m[1]);b,bd=ledger.resolve(m[3] or "")
    return (a,VERBS.get(m[2].lower(),"resign"),b,tuple(sorted(set((*ad,*bd)))))

def hit(f,extra=(),record=None):
    return dict(value=str(f.year),citation=f.citation,anchors=sorted(set((*f.anchors,*extra))-{f.citation}),key=old.digest(record or asdict(f)))

def frames(bodies,ledger,projected=None,marked=()):
    out=[];focus=None;last=-2;uncertain=[]
    projected=projected or {}
    for i,s in bodies:
        if i in projected:
            focus=projected[i];last=i;continue
        if i in marked:
            focus=None;last=i;continue
        if i in ledger.declarations:focus=None;last=i;continue
        if i!=last+1:focus=None
        last=i
        p=exact(rf"(He|She|It) ({PAST}|resigned)(?: ({TERM}))? (?:in (\d{{4}})|({REL}|twelve years later))",s)
        if p:
            if focus is None:uncertain.append((i,s));continue
            # Require a complete type assignment for every mentioned entity.
            ids={x for x in (focus.actor,focus.patient) if x}
            kinds={x:ledger.kind(x) for x in ids}
            wanted="person" if p[1].lower() in ("he","she") else "nonperson"
            choices=[x for x,(k,_) in kinds.items() if k and ((k=="person")== (wanted=="person"))]
            if any(k is None for k,_ in kinds.values()) or len(choices)!=1:
                uncertain.append((i,s));focus=None;continue
            a=choices[0];b,bd=ledger.resolve(p[3] or "")
            if b is None:uncertain.append((i,s));focus=None;continue
            if p[4]:y=int(p[4])
            else:
                n=p[5].split()[0].lower();d=int(n) if n.isdigit() else (12 if n=="twelve" else NUMBERS.get(n))
                if d is None:uncertain.append((i,s));focus=None;continue
                y=focus.year+(-d if p[5].endswith("earlier") else d)
            if not 1<=y<=9999:uncertain.append((i,s));focus=None;continue
            anchors=set((focus.citation,*focus.anchors,*bd))
            for _,dep in kinds.values():anchors.update(dep)
            deps=() if p[4] else (*focus.temporal_deps,(focus.actor,focus.relation,focus.patient,focus.year))
            f=Frame(a,VERBS.get(p[2].lower(),"resign"),b,y,i,tuple(sorted(anchors-{i})),True,deps)
        else:
            raw=raw_frame(s)
            f=bind_frame(raw,i,ledger) if raw else None
        if f:
            out.append(f);focus=f if f.polarity else None
        else:
            uncertain.append((i,s));focus=None
    return out,uncertain

ID=r"[A-Za-z][A-Za-z0-9_-]{0,31}"
@dataclass(frozen=True)
class Revision:
    id:str
    parent:str|None
    frame:Frame

def records(bodies,ledger):
    rev={};error=False;marked=set()
    for i,s in bodies:
        m=exact(rf"Event ({ID}): (.+)",s);c=exact(rf"Correction ({ID}) supersedes ({ID}): (.+)",s)
        if not (m or c):continue
        marked.add(i);e=m or c
        raw=raw_frame(e[2] if m else e[3])
        f=bind_frame(raw,i,ledger) if raw else None
        if f is None or not f.polarity:error=True;continue
        r=Revision(e[1].lower(),None if m else e[2].lower(),f)
        if r.id in rev:
            z=rev[r.id]
            if (z.parent,z.frame.actor,z.frame.relation,z.frame.patient,z.frame.year)!=(r.parent,f.actor,f.relation,f.patient,f.year):error=True
        else:rev[r.id]=r
    return rev,error,marked

def active_revisions(rev):
    children={}
    for k,r in rev.items():
        if r.parent is not None:
            p=rev.get(r.parent)
            if p is None:return None
            if (p.frame.actor,p.frame.relation,p.frame.patient)!=(r.frame.actor,r.frame.relation,r.frame.patient):return None
            children.setdefault(r.parent,[]).append(k)
    if any(len(v)>1 for v in children.values()):return None
    active={};visited=set()
    for k,r in rev.items():
        if r.parent is not None:continue
        chain=[r];seen={k}
        while chain[-1].id in children:
            r=rev[children[chain[-1].id][0]]
            if r.id in seen:return None
            seen.add(r.id);chain.append(r)
        active[k]=chain;visited.update(seen)
    return active if visited==set(rev) else None

def select(bodies,scope,q):
    ledger=IdentityLedger(scope,bodies)
    rev,error,marked=records(bodies,ledger)
    iq=exact(rf"What year is recorded for event ({ID})",q)
    frame_q=question_frame(q,ledger)
    if not (iq or frame_q):return None
    feature=bool(ledger.declarations or marked or iq)
    if not feature:return None
    if frame_q:
        a,r,b,qd=frame_q
        if a is None or b is None or {a,b}&ledger.contested():return [],"identity ambiguous",ledger,rev
        wanted=(a,r,b)
    else:wanted=None;qd=()
    if error:return [],"event record conflict",ledger,rev
    active=active_revisions(rev)
    if active is None:return [],"event chain unresolved",ledger,rev
    out=[];matched=[];projected={}
    for k,chain in active.items():
        f=chain[-1].frame
        anchors=tuple(j for rr in chain for j in (rr.frame.citation,*rr.frame.anchors))
        # Reconstruct the active event at its original discourse position.
        # A later correction is not a new discourse referent.
        first=chain[0].frame.citation
        projected[first]=Frame(f.actor,f.relation,f.patient,f.year,first,tuple(sorted(set(anchors)-{first})),f.polarity)
        if (iq and k==iq[1].lower()) or (wanted==(f.actor,f.relation,f.patient)):
            if {f.actor,f.patient}&ledger.contested():return [],"identity ambiguous",ledger,rev
            anchors=tuple(j for rr in chain for j in (rr.frame.citation,*rr.frame.anchors))
            out.append(hit(f,(*anchors,*qd),dict(root=k,versions=[asdict(x) for x in chain],scope=scope)))
    if iq:return out,"event identity",ledger,rev
    fs,unknown=frames(bodies,ledger,projected,marked)
    for f in fs:
        if (f.actor,f.relation,f.patient)==wanted:
            matched.append(f)
            if f.polarity:
                for da,dr,db,dy in f.temporal_deps:
                    peers=[x for x in (*fs,*projected.values()) if (x.actor,x.relation,x.patient)==(da,dr,db)]
                    if any(not x.polarity or x.year!=dy for x in peers):
                        return [],"identity temporal dependency conflict",ledger,rev
                out.append(hit(f,qd))
            else:return [],"identity negative evidence",ledger,rev
    # An opaque relevant clause cannot be ignored. Exact entity names and
    # explicit aliases are checked, rather than arbitrary substring matching.
    if out:
        eq={x:set() for x in (wanted[0],wanted[2]) if x}
        for x in eq:
            eq[x].add(x)
            for alias in ledger.links:
                if ledger.resolve(alias)[0]==x:eq[x].add(alias)
        for i,s in unknown:
            n=name(s)
            verbs=[v for v,vr in VERBS.items() if vr==wanted[1]] or (["resign","resigned"] if wanted[1]=="resign" else [])
            if re.match(r"^(he|she|it|they)\b",n) and any(re.search(r"\b"+re.escape(v)+r"\b",n) for v in verbs):
                return [],"identity unresolved pronoun evidence",ledger,rev
            if all(any(re.search(r"\b"+re.escape(t)+r"\b",n) for t in vals) for vals in eq.values()) and any(re.search(r"\b"+re.escape(v)+r"\b",n) for v in verbs):
                return [],"identity unresolved relevant evidence",ledger,rev
    if len({h["value"] for h in out})>1:return [],"identity event ambiguity",ledger,rev
    return out,"identity proof",ledger,rev

def answer(root,sentences,question):
    if len(sentences)>256 or len(question)>2048 or any(len(s)>8192 for s in sentences):return prior.answer(root,sentences,question)
    scope,q=prior.scoped_query(question)
    if q is None:return prior.answer(root,sentences,question)
    horizon=len(sentences)
    m=re.match(r"As of sentence (\d+),\s*",q,re.I)
    if m:
        horizon=int(m[1]);q=q[m.end():]
        if not 1<=horizon<=len(sentences):return old.gate(root,[[]],"invalid evidence horizon",sentences,question)
    try:bodies=prior.scoped_bodies(sentences[:horizon],scope)
    except ValueError:return prior.answer(root,sentences,question)
    p=select(bodies,scope,q)
    if p is None:
        if m:return old.gate(root,[[]],"unsupported historical query",sentences,question)
        return prior.answer(root,sentences,question)
    hits,reason,ledger,rev=p
    # Run each evidence prefix through native ReconciledPMR. Final scope
    # and original sentences remain untouched; revisions are not overwritten.
    timeline=[]
    for j in range(1,len(bodies)+1):
        x=select(bodies[:j],scope,q)
        timeline.append(x[0] if x else [])
    if not timeline:timeline=[[]]
    result=old.gate(root,timeline,reason,sentences,question)
    result["identity_bindings"]=[asdict(b) for b in ledger.bindings]
    result["event_revisions"]=[asdict(r) for r in rev.values()]
    # These IDs identify text-level objects within the selected scope, not
    # verified real-world people or authenticated external authorities.
    result["entity_ids"]={a:old.digest(dict(scope=scope,entity=a)) for a in sorted({k for a in (*ledger.links,*ledger.types,*(x for r in rev.values() for x in (r.frame.actor,r.frame.patient))) if a for k in (ledger.resolve(a)[0],) if k and k not in ledger.contested()})}
    roots=active_revisions(rev)
    result["event_identities"]={} if roots is None else {k:dict(identity=old.digest(dict(scope=scope,root=k)),active_version=chain[-1].id,versions=[old.digest(asdict(r)) for r in chain]) for k,chain in roots.items()}
    result["evidence_horizon"]=horizon
    return result

def answer_prompt(root,prompt):
    try:s,q=old.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,s,q)
