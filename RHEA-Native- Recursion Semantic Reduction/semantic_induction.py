"""Supervised native relational induction: anti-unified, variable-bound
question/source pairs, with independent evidence and PMR admission.
No answer strings retained in executable templates; no statistical LLM.
"""
from dataclasses import dataclass,asdict
from collections import defaultdict
import re,hashlib,json
import semantic_abstraction as prior
import semantic_discovery as discovery
import contextual_segmentation as seg
import temporal_causal_semantics as temporal
import recursive_semantics as grammar
import semantic_context as old

TOKEN=re.compile(r"\w+(?:[-'’]\w+)*|[^\w\s]",re.UNICODE)
X="<X>";A="<A>"
STOP=set("a an the of in on at by to for from with and or is was were are be been being has had have do does did what who when where which how whose why that as this it its their his her".split())
BLOCK=prior.BLOCK
BOOK=()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
def tokens(s):
    m=list(TOKEN.finditer(s.strip()))
    # Terminal punctuation is an envelope, but internal punctuation is literal.
    while m and m[-1].group() in (".","?","!"):m.pop()
    return tuple(x.group().casefold() for x in m),m
def seq(s):return tokens(s)[0]
def locations(t,sub):
    return [i for i in range(len(t)-len(sub)+1) if t[i:i+len(sub)]==sub]
def lexical(t):return any(re.fullmatch(r"\w[\w'-]*",z) and z not in STOP for z in t)
def content(t):return tuple(z for z in t if z not in STOP and z not in (A,X) and re.fullmatch(r"\w[\w'-]*",z))
def bind_query(q,qt):
    i=qt.index(X);pre=qt[:i];post=qt[i+1:]
    if len(q)<=len(pre)+len(post) or q[:len(pre)]!=pre or (post and q[-len(post):]!=post):return None
    anchor=q[len(pre):len(q)-len(post) if post else len(q)]
    if not 1<=len(anchor)<=12 or not lexical(anchor) or any(z in ("?",",",";",":",'"') for z in anchor):return None
    # The bound anchor is not a clause or an embedded modal statement.
    if re.search(grammar.MODAL," ".join(anchor),re.I) or re.search(BLOCK," ".join(anchor),re.I):return None
    return anchor
def match_source(st,anchor,surface):
    tt,ms=tokens(surface)
    if not tt:return None
    pattern=[]
    for z in st:pattern.extend(anchor if z==X else (z,))
    i=pattern.index(A);pre=tuple(pattern[:i]);post=tuple(pattern[i+1:])
    if len(tt)<=len(pre)+len(post) or tt[:len(pre)]!=pre or (post and tt[-len(post):]!=post):return None
    end=len(tt)-len(post) if post else len(tt)
    if end-i>24:return None
    # Token offsets start in stripped text (scoped bodies already stripped).
    v=surface.strip()[ms[i].start():ms[end-1].end()]
    if not prior.phrase(v) or re.search(r"\b(?:is|was|were|are|did|has|have|had|will)\b",v,re.I):return None
    return v
@dataclass(frozen=True)
class Rule:
    id:str
    q:tuple
    s:tuple
    evidence:tuple
    anchors:int
    answers:int
    fixed:int

def views(s):
    out=prior.projections(s)
    # Scope is already resolved; whole-body polarity is checked before this
    # projection. Semicolon boundaries may delimit complete assertions.
    if ";" in s:
        for t in s.split(";"):
            t=t.strip()
            if t and len(t.split())>=4:out.extend(prior.projections(t))
    return sorted(set(out),key=lambda v:(len(v),v))[:16]

def proposals(q,s,v):
    qt=seq(q);st=seq(s);at=seq(v)
    if not qt or qt[0] not in ("who","what","when","where","which","how","whose","in","from","to") or not 3<=len(qt)<=35 or not 4<=len(st)<=65 or not at:return
    if re.search(BLOCK,s,re.I) or re.search(grammar.MODAL,s,re.I):return
    ap=locations(st,at)
    if len(ap)!=1 or locations(qt,at):return
    a=ap[0];b=a+len(at)
    for i in range(1,len(qt)):
        for j in range(i+1,min(len(qt),i+12)+1):
            anchor=qt[i:j]
            if not lexical(anchor) or len(locations(qt,anchor))!=1:continue
            if any(not re.fullmatch(r"\w[\w'-]*",z) for z in anchor):continue
            if re.search(BLOCK," ".join(anchor),re.I) or re.search(grammar.MODAL," ".join(anchor),re.I):continue
            pos=locations(st,anchor)
            if len(pos)!=1:continue
            u=pos[0];w=u+len(anchor)
            if not (w<a or b<u):continue # literal divider between anchor and answer
            qpat=qt[:i]+(X,)+qt[j:]
            if len(content(qpat))<1:continue
            if w<a:spat=st[:u]+(X,)+st[w:a]+(A,)+st[b:]
            else:spat=st[:a]+(A,)+st[b:u]+(X,)+st[w:]
            if not content(spat):continue
            # Exact reverse reconstruction on the example itself.
            if bind_query(qt,qpat)!=anchor or match_source(spat,anchor,s)!=v.strip():continue
            yield qpat,spat,anchor,at

def fit(root,examples,min_support=2):
    pool=defaultdict(dict);neg=[];n=0
    for e in examples:
        if not e["accepted"]:neg.append(e);continue
        n+=1
        for value,j in e["accepted"][:3]:
            s=e["sentences"][j]
            if re.search(BLOCK,s,re.I) or re.search(grammar.MODAL,s,re.I):continue
            for view in views(s):
                for qpat,spat,a,v in proposals(e["question"],view,value):
                    k=(qpat,spat);h=digest(seq(s))
                    # Deduplicate literal statements, regardless of repeated IDs.
                    pool[k].setdefault(h,(e["id"],a,v,s))
    admitted=[];quarantined=[];stats=dict(positive_examples=n,negative_examples=len(neg),proposals=len(pool),eligible=0,dominated=0,negative_veto=0,pmr_veto=0)
    eligible=[]
    for (q,s),ev in pool.items():
        vals=list(ev.values());anchors={x[1] for x in vals};answers={x[2] for x in vals}
        if len(anchors)<min_support or len(answers)<min_support or len(vals)<min_support:continue
        stats["eligible"]+=1
        fixed=len(content(q))+len(content(s))
        eligible.append((q,s,vals,fixed))
    # Anti-unification specificity: among rules induced from exactly the
    # same set of example IDs, retain the most constrained literal skeleton.
    best={}
    for q,s,vals,f in eligible:
        k=tuple(sorted(x[0] for x in vals));best[k]=max(f,best.get(k,0))
    for q,s,vals,f in sorted(eligible,key=lambda z:(z[0],z[1])):
        ids=tuple(sorted(x[0] for x in vals));rid=digest([q,s])
        if f<best[ids]:stats["dominated"]+=1;continue
        # The same induced shape must not entail a labeled unsupported case.
        veto=[]
        for e in neg:
            anchor=bind_query(seq(e["question"]),q)
            if anchor and any(match_source(s,anchor,v) for t in e["sentences"] for v in views(t)):veto.append(e["id"])
        if veto:
            stats["negative_veto"]+=1;quarantined.append(dict(id=rid,reason="negative training evidence",negative_ids=veto));continue
        # Actual inherited PMR gate commits to all independent supports.
        src=[x[3] for x in vals];support=dict(value=rid,citation=0,anchors=list(range(1,len(src))),key=digest([q,s,ids,[digest(z) for z in src]]))
        r=old.gate(root,[[support]],"induced schema admission",src,"Induce "+rid)
        if r["answer"]!=rid:stats["pmr_veto"]+=1;continue
        admitted.append(Rule(rid,q,s,ids,len({x[1] for x in vals}),len({x[2] for x in vals}),f))
    stats["admitted"]=len(admitted)
    return tuple(admitted),stats,quarantined

def solve(parts,sources,scope,q,book):
    qt=seq(q);matches=[];trace=[]
    for r in book:
        anchor=bind_query(qt,r.q)
        if not anchor:continue
        hits=[];blocked=[];fixed=content(r.s)
        for j,p in enumerate(parts):
            b=seg.selected_body(p,sources,scope)
            if b is None:continue
            st=seq(b);related=bool(locations(st,anchor)) and all(t in st for t in fixed)
            if re.search(BLOCK,b,re.I) or re.search(grammar.MODAL,b,re.I):
                if locations(st,anchor) or re.search(r"\b(?:alternative account|corrected|correction|instead|superseded)\b",b,re.I):blocked.append(j)
                continue
            matched=False
            for view in views(b):
                v=match_source(r.s,anchor,view)
                if v:
                    z=prior.proof(v,b,p,j,"induced:"+r.id," ".join(anchor))
                    if z:hits.append(z);matched=True;break
            if not matched and related:blocked.append(j)
        trace.append(dict(rule=r.id,anchor=list(anchor),training_ids=list(r.evidence),candidates=[asdict(z) for z in hits],blocked=blocked))
        if hits and (blocked or len({prior.norm(z.value) for z in hits})!=1):return None,trace,"induced conflicting evidence"
        if hits:matches.append((hits[0],r))
    if not matches or len({prior.norm(z.value) for z,r in matches})!=1:return None,trace,"induced no unique proof"
    return min(matches,key=lambda zr:(zr[0].source,-zr[1].fixed,zr[1].id)),trace,"native induced relation"

def answer(root,sentences,question,book=None):
    book=BOOK if book is None else book
    base=prior.answer(root,sentences,question)
    if not book or base["answer"] is not None or base.get("referential_hypotheses") or any(t.get("roots",0) for t in base.get("trace",[])):return base
    if any(w in base.get("reason","").lower() for w in ("conflict","contradiction","ambig","negative","unresolved","invalid","malformed","bound","equivocation","revok")):return base
    if len(sentences)>256 or len(question)>2048 or any(len(s)>8192 for s in sentences):return base
    scope,q=temporal.scoped_query(question)
    if q is None:return base
    m=re.match(r"As of sentence (\d+),\s*",q,re.I);h=int(m[1]) if m else len(sentences)
    if m:q=q[m.end():]
    if not 1<=h<=len(sentences) or not any(bind_query(seq(q),r.q) for r in book):return base
    try:parts=seg.spans(sentences[:h])
    except ValueError:return base
    if len(parts)>128:return base
    if any(re.search(r"\b(?:supersedes|was corrected from|also known as|refers to)\b",p.text,re.I) for p in parts):return base
    timeline=[];history=[]
    for k in range(h):
        active=[p for p in parts if p.source<=k]
        hit,t,why=solve(active,sentences,scope,q,book)
        if hit:
            z,r=hit;assert sentences[z.source][z.start:z.end]==z.value
            timeline.append([dict(value=z.value,citation=z.source,anchors=[],key=old.digest(dict(scope=scope,query=q,proof=asdict(z),rule=r.id)))])
        else:timeline.append([])
        history.append(dict(source_step=k+1,proof=asdict(hit[0]) if hit else None,rule=hit[1].id if hit else None,trace=t,reason=why))
    if not any(timeline):return base
    result=old.gate(root,timeline,why,sentences,question)
    result["induction_trace"]=history;result["evidence_horizon"]=h
    return result

def answer_prompt(root,prompt):
    try:s,q=old.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,s,q)
