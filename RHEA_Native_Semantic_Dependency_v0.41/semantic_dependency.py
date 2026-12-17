"""Native scoped dependency graph over immutable source spans.
Explicit typed relations, bounded traversal, conservative conflict veto.
"""
import re
from dataclasses import dataclass,asdict
import contextual_segmentation as prior
import temporal_causal_semantics as temporal
import recursive_semantics as grammar
import semantic_context as old

TERM=grammar.TERM
TYPES={"city","town","village","country","continent","region","state","province","district","county","museum","library","archive","institute","organization","school","university","gallery","building","island","capital","facility"}
GEO={"city","town","village","country","continent","region","state","province","district","county","island","capital"}
TYPE="|".join(sorted(TYPES,key=len,reverse=True))
GT="|".join(sorted(GEO,key=len,reverse=True))
def n(s):return grammar.norm(s)
def full(p,s):return re.fullmatch(p,s.strip().rstrip("."),re.I)
def term(s):return grammar.term(s)
@dataclass(frozen=True)
class Edge:
    subject:str
    relation:str
    object:str
    surface:str
    positive:bool
    segments:tuple

class Graph:
    def __init__(self,parts,sources,scope):
        self.scope=scope;self.edges={};self.unknown=[]
        for j,p in enumerate(parts):
            s=prior.selected_body(p,sources,scope)
            if s is None:continue
            # Each recognized edge is explicit, not a lexical similarity.
            if re.search(grammar.MODAL,s,re.I):self.unknown.append((j,s));continue
            m=full(rf"({TERM}) (?:is|was) (?:a|an|the) ({TYPE}) (?:in|within) ({TERM})",s)
            if m and term(m[1]) and term(m[3]):
                self.add(m[1],"type",m[2],True,(j,));self.add(m[1],"located",m[3],True,(j,));continue
            m=full(rf"({TERM}) (?:is|was) (not )?(located|situated|based) (?:in|within) ({TERM})",s)
            if m and term(m[1]) and term(m[4]):
                self.add(m[1],"based" if m[3].lower()=="based" else "located",m[4],not m[2],(j,));continue
            m=full(rf"({TERM}) (?:is|was) (not )?(?:a|an|the) ({TYPE})",s)
            if m and term(m[1]):
                self.add(m[1],"type",m[3],not m[2],(j,));continue
            m=full(rf"({TERM}) (?:is|was) (not )?a member of ({TERM})",s)
            if m and term(m[1]) and term(m[3]):
                self.add(m[1],"member",m[3],not m[2],(j,));continue
            m=full(rf"({TERM}) (?:contains|contained) ({TERM})",s)
            if m and term(m[1]) and term(m[2]):
                self.add(m[1],"contains",m[2],True,(j,));continue
            m=full(rf"({TERM}) (?:does|did) not contain ({TERM})",s)
            if m and term(m[1]) and term(m[2]):
                self.add(m[1],"contains",m[2],False,(j,));continue
            facts=grammar.simple(s,scope,j)
            if not facts:self.unknown.append((j,s));continue
            accepted=False
            for f in facts:
                if f.relation=="is" and f.object in TYPES:
                    self.add(f.subject_surface,"type",f.surface,f.polarity,f.citations);accepted=True
                elif f.relation=="located" or f.relation in ("found","build","design","create"):
                    self.add(f.subject_surface,f.relation,f.surface,f.polarity,f.citations);accepted=True
            if not accepted:self.unknown.append((j,s))
        # Inverse geographic containment requires explicit type of container.
        # Generic membership/part-of/causality is never made transitive.
        for e in list(self.edges.values()):
            if e.relation=="contains":
                types=self.types(e.subject)
                if types is not None and types& GEO:
                    te=next(t for t in self.edges.values() if t.subject==e.subject and t.relation=="type" and t.positive and t.object in types&GEO)
                    self.add(e.object,"located",self.surface(e.subject),e.positive,tuple(sorted(set(e.segments+te.segments))))
    def add(self,a,r,b,p,ds):
        a=n(a);b0=n(b)
        if not a or not b0:return
        k=(a,r,b0,bool(p))
        if k not in self.edges:self.edges[k]=Edge(a,r,b0,b,bool(p),tuple(ds))
    def surface(self,x):
        for e in self.edges.values():
            if e.object==x:return e.surface
        # Original case of a subject only if available in exact sentence.
        return x
    def matching(self,a,r):
        return [e for e in self.edges.values() if e.subject==a and e.relation==r]
    def types(self,a):
        es=self.matching(a,"type");pos={e.object for e in es if e.positive};neg={e.object for e in es if not e.positive}
        if pos&neg or len(pos&GEO)>1:return None
        return pos
    def opaque_related(self,a,r):
        if r=="located":words=("located","situated","based","lies","within")
        elif r=="member":words=("member","membership")
        else:words=tuple(v for v,x in temporal.VERBS.items() if x==r)
        return any(re.search(r"\b"+re.escape(a)+r"\b",n(s)) and any(re.search(r"\b"+re.escape(w)+r"\b",s,re.I) for w in words) for _,s in self.unknown)
    def single(self,a,r):
        es=self.matching(a,r)
        pos={e.object:e for e in es if e.positive};neg={e.object for e in es if not e.positive}
        if len(pos)!=1 or set(pos)&neg or self.opaque_related(a,r):return None
        return next(iter(pos.values()))
    def path(self,start,wanted):
        seen={start};ds=[];path=[];a=start
        for _ in range(8):
            edge=self.single(a,"located")
            if edge is None:return None
            if edge.object in seen:return None
            seen.add(edge.object);path.append(edge);ds.extend(edge.segments);a=edge.object
            types=self.types(a)
            if types is None:return None
            if types and not types&(GEO|{"building","facility","museum","archive","library","gallery","school","university","institute"}):return None
            if wanted in types:
                te=next(e for e in self.matching(a,"type") if e.positive and e.object==wanted)
                ds.extend(te.segments);path.append(te)
                return edge.surface,tuple(dict.fromkeys(ds)),path
        return None

def plan(q):
    q=q.strip().rstrip("?")
    m=full(rf"In (?:which|what) ({GT}) (?:is|was) (?:the )?({TYPE}) that ({TERM}) (founded|built|designed|created)(?: located)?",q)
    if m and term(m[3]):return ("selector",m[1].lower(),n(m[3]),m[2].lower(),temporal.VERBS[m[4].lower()])
    m=full(rf"In (?:which|what) ({GT}) (?:is|was) ({TERM})(?: located)?",q)
    if m and term(m[2]):return ("location",m[1].lower(),n(m[2]))
    m=full(rf"(?:Which|What) ({GT}) (?:is|was) ({TERM}) located in",q)
    if m and term(m[2]):return ("location",m[1].lower(),n(m[2]))
    m=full(rf"What organization is ({TERM}) a member of",q)
    if m and term(m[1]):return ("member",n(m[1]))
    return None

def solve(parts,sources,scope,p):
    g=Graph(parts,sources,scope);path=[];deps=[]
    def fail(reason):return None,reason,[],[asdict(e) for e in g.edges.values()],[]
    if p[0]=="member":
        e=g.single(p[1],"member")
        if not e:return fail("dependency membership unresolved")
        value=e.surface;deps=list(e.segments);path=[e]
    else:
        if p[0]=="selector":
            _,wanted,a,typ,rel=p
            es=g.matching(a,rel);pos=[e for e in es if e.positive]
            negative={e.object for e in es if not e.positive}
            if g.opaque_related(a,rel) or any(e.object in negative for e in pos):return fail("dependency selector conflict")
            if any(g.types(e.object) is None or not g.types(e.object) for e in pos):return fail("dependency selector unknown type")
            eligible=[e for e in pos if typ in g.types(e.object)]
            if len(eligible)!=1:return fail("dependency selector ambiguity")
            e=eligible[0];start=e.object;deps.extend(e.segments);path.append(e)
            te=next(t for t in g.matching(start,"type") if t.object==typ and t.positive);deps.extend(te.segments);path.append(te)
        else:_,wanted,start=p
        result=g.path(start,wanted)
        if not result:return fail("dependency path unresolved")
        value,ds,pp=result;deps.extend(ds);path.extend(pp)
    return value,"native dependency proof",list(dict.fromkeys(deps)),[asdict(e) for e in g.edges.values()],[asdict(e) for e in path]

def answer(root,sentences,question):
    if len(sentences)>256 or len(question)>2048 or any(len(x)>8192 for x in sentences):return prior.answer(root,sentences,question)
    scope,q=temporal.scoped_query(question)
    if q is None:return prior.answer(root,sentences,question)
    m=re.match(r"As of sentence (\d+),\s*",q,re.I);h=int(m[1]) if m else len(sentences)
    if m:q=q[m.end():]
    p=plan(q)
    if not p:return prior.answer(root,sentences,question)
    if not 1<=h<=len(sentences):return old.gate(root,[[]],"invalid evidence horizon",sentences,question)
    try:parts=prior.spans(sentences[:h])
    except ValueError:return old.gate(root,[[]],"dependency malformed scope",sentences,question)
    if len(parts)>128:return old.gate(root,[[]],"dependency bounds",sentences,question)
    timeline=[];trace=[];reason="dependency unresolved"
    for k in range(h):
        active=[v for v in parts if v.source<=k]
        value,reason,ds,edges,path=solve(active,sentences,scope,p)
        support=[active[i] for i in ds]
        if value is not None and support:
            primary=support[-1]
            timeline.append([dict(value=value,citation=primary.source,anchors=sorted({v.source for v in support}-{primary.source}),key=old.digest(dict(plan=p,path=path,spans=[asdict(v) for v in support],scope=scope)))])
        else:timeline.append([])
        trace.append(dict(source_step=k+1,answer=value,reason=reason,edges=edges,path=path,support_spans=[asdict(v) for v in support]))
    result=old.gate(root,timeline or [[]],reason,sentences,question)
    result["dependency_trace"]=trace;result["evidence_horizon"]=h
    return result

def answer_prompt(root,prompt):
    try:s,q=old.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,s,q)
