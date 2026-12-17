"""Native bounded semantic abstraction: recursive reference expressions and
scope-preserving clause projections. Every terminal proof is source-grounded."""
from dataclasses import dataclass, asdict
import re
import semantic_discovery as prior
import contextual_segmentation as seg
import temporal_causal_semantics as temporal
import recursive_semantics as grammar
import semantic_context as old

@dataclass(frozen=True)
class Ref:
    literal:str=""
    attribute:str=""
    parent:object=None
@dataclass(frozen=True)
class Plan:
    relation:str
    ref:Ref
    fixed:str=""
@dataclass(frozen=True)
class Proof:
    value:str
    source:int
    start:int
    end:int
    relation:str
    subject:str
    segment:int
    dependencies:tuple=()

def norm(s):return prior.literal(s)
def clean(s):return s.strip().rstrip(".")
def eq(a,b):return norm(a)==norm(b)
def phrase(s):
    return bool(s and len(s)<=240 and len(s.split())<=28 and not re.search(r'\b(?:if|unless|whether|not|never|may|might|could|would|should|said|claimed|alleged|reportedly|supposedly|instead|rather|except|neither|nor)\b',s,re.I) and not re.search(r'[;!?“”‘’\[\]{}]',s))
def atom(s):return prior.noun(s) and not re.search(r'\b(?:of the|which|who|that)\b',s,re.I)
def parse_ref(s,depth=0):
    s=s.strip()
    if depth>=4:return None
    # Only explicit definite nested attributes are treated as expressions.
    m=re.fullmatch(r"(?:the )?([\w -]{1,60}?) of (the .+)",s,re.I)
    if m and depth<3:
        p=parse_ref(m[2],depth+1)
        if p and atom(m[1]):return Ref(attribute=m[1],parent=p)
    if phrase(s):return Ref(literal=s)
    return None

def plan(q):
    q=clean(q.rstrip("?"))
    m=re.fullmatch(r"What (?:is|was|are|were) (.+?) (?:often |commonly )?abbreviated as",q,re.I)
    if m and phrase(m[1]):return Plan("abbreviation",Ref(literal=m[1]))
    m=re.fullmatch(r"(?:What (?:is|was) the|The) (.+?) (?:of|for) (.+)",q,re.I)
    if m and atom(m[1]):
        r=parse_ref(m[2])
        if r:return Plan("attribute",r,m[1])
    m=re.fullmatch(r"(Who|Which [\w -]+) (?:is|was|are|were) (the .+)",q,re.I)
    if m and phrase(m[2]) and (m[1].lower()=="who" or re.search(r"\b"+re.escape(m[1][6:])+r"\b",m[2],re.I)):return Plan("inverse",Ref(literal=m[2]))
    m=re.fullmatch(r"What (?:is|was|are|were) (.+)",q,re.I)
    if m and phrase(m[1]) and not re.search(r'\b(?:called|known|located|found|used|given|made|abbreviated)\b',m[1],re.I):
        return Plan("definition",Ref(literal=m[1]))
    return None

# Conservative projection: keep main assertion before a trailing subordinate
# clause or adjunct, never treat subordinate content as independent assertion.
def projections(body):
    out=[body]
    for t in out:
        if len(out)>=10:break
        for m in re.finditer(r",\s*(?:such as|which|where|including|with|while)\b|\s+(?:when|with the goal|in order)\b",t,re.I):
            p=t[:m.start()].strip()
            if len(p.split())>=4 and p not in out:out.append(p)
            if len(out)>=10:break
        m=re.match(r"^(?:In|On|During|Starting in|By) [^,]{1,75},\s*(.+)$",t,re.I)
        if m and m[1] not in out:out.append(m[1])
    return out[:12]

BLOCK=r'\b(?:not|never|if|unless|whether|might|could|would|should|may|allegedly|reportedly|claimed|said|believed|thought|according|instead|rather than|corrected|correction|superseded|alternative account|contradictory|conflicting|denied|disputed|no longer)\b'
def proof(value,body,span,j,rel,subj):
    value=clean(value)
    if not phrase(value):return None
    # exact literal original record offsets; no synthesized answers
    i=body.find(value)
    if i<0 or body.find(value,i+1)>=0:return None
    o=span.text.find(body)
    if o<0 or span.text.find(body,o+1)>=0:return None
    return Proof(value,span.source,span.start+o+i,span.start+o+i+len(value),rel,subj,j)

def pattern_literal(s):
    x=re.sub(r'^(?:the|a|an)\s+','',s.strip(),flags=re.I)
    return r"(?:the |a |an )?"+re.escape(x)

def collect(parts,sources,scope,rel,subject,prop=""):
    hits=[];blocked=[];a=pattern_literal(subject);p=pattern_literal(prop) if prop else ""
    for j,x in enumerate(parts):
        b=seg.selected_body(x,sources,scope)
        if b is None:continue
        # Don't promote a reported/conditional/negative embedded assertion.
        related=bool(re.search(r'(?<!\w)'+a+r'(?!\w)',b,re.I)) and (not prop or bool(re.search(r'(?<!\w)'+p+r'(?!\w)',b,re.I)))
        # Relation-specific opacity: mention of a subject in a different
        # grammatical role is not a conflicting definition/abbreviation.
        if rel=="abbreviation":
            related=related and bool(re.search(r"\babbreviat(?:ed|ion|e)\b",b,re.I))
        elif rel=="definition":
            related=bool(re.search(r"(?<!\w)(?<!of )(?<!for )"+a+r"\s*(?:,|(?:is|was|are|were)\b)",b,re.I))
        if re.search(BLOCK,b,re.I) or re.search(grammar.MODAL,b,re.I):
            if related or re.search(r'\b(?:alternative account|correction|corrected|instead|superseded|conflicting account)\b',b,re.I):blocked.append(j)
            continue
        patterns=[]
        if rel=="attribute":
            patterns=[rf"{p} of {a} (?:is|was|are|were) (.+)",rf"{a}['’]s {p} (?:is|was|are|were) (.+)",rf"{a} (?:has|had|have) (?:an? |the )?{p}(?: of| is)? (.+)",rf"{a} (?:is|was) .+? with (?:.+? and )?(?:an? |the )?{p} (.+)"]
        elif rel=="definition":patterns=[rf"{a} (?:is|was|are|were) ((?:an? |the )?.+)",rf"{a}, (?:an? |the )(.+?), (?:is|was|are|were) .+"]
        elif rel=="inverse":patterns=[rf"(.+?) (?:is|was|are|were) {a}",rf"([^,]+), [^,]+, (?:is|was|are|were) {a}"]
        elif rel=="abbreviation":patterns=[rf"{a} (?:is|was) (?:often |commonly )?abbreviated (?:as )?(.+)",rf"{a}, (?:often |commonly )?abbreviated (?:as )?([^,]+), .+"]
        found=[]
        # For projections, choose shortest asserted main clause that yields
        # a proof, rather than inventing a second alternative answer.
        for t in sorted(projections(b),key=len):
            for pat in patterns:
                m=re.fullmatch(pat,t,re.I)
                if not m:continue
                v=m[1]
                if rel in ("attribute","abbreviation","inverse") and not phrase(v):continue
                if rel=="definition" and not re.match(r"(?:an? |the )",v,re.I):continue
                if rel=="inverse" and not atom(v):continue
                z=proof(v,b,x,j,rel,subject)
                if z:found.append(z)
            if found:break
        if found:hits.extend(found)
        elif related and (rel=="attribute" or re.search(r'\b(?:is|was|are|were|abbreviated)\b',b,re.I)):
            blocked.append(j)
    if blocked or len({norm(z.value) for z in hits})!=1:return None,dict(relation=rel,subject=subject,attribute=prop,blocked=blocked,candidates=[asdict(z) for z in hits])
    return hits[0],dict(relation=rel,subject=subject,attribute=prop,blocked=[],candidates=[asdict(z) for z in hits])

def resolve(ref,parts,sources,scope,depth=0):
    if depth>=4:return None,[],[]
    if ref.literal:return ref.literal,[],[]
    s,deps,tree=resolve(ref.parent,parts,sources,scope,depth+1)
    if s is None:return None,deps,tree
    z,t=collect(parts,sources,scope,"attribute",s,ref.attribute)
    return (z.value,deps+[z],tree+[t]) if z else (None,deps,tree+[t])

def solve(parts,sources,scope,q):
    p=plan(q)
    if p:
        subject,deps,tr=resolve(p.ref,parts,sources,scope)
        if subject is None:return None,[],tr,"abstraction dependency unresolved"
        z,t=collect(parts,sources,scope,p.relation,subject,p.fixed)
        if z:return z,deps,tr+[t],"native recursive abstraction"
        return None,deps,tr+[t],"abstraction no unique proof"
    # Reuse discovery grammar on main-clause projections, preserve roles.
    pp=prior.plan(q)
    if not pp:return None,[],[],"abstraction unsupported shape"
    plans=pp if isinstance(pp,tuple) else (pp,);hits=[];trace=[]
    for plan_ in plans:
        found=[];blocked=[]
        for j,x in enumerate(parts):
            b=seg.selected_body(x,sources,scope)
            if b is None:continue
            args=[v for v in (plan_.actor,plan_.patient) if v]
            related=bool(args) and all(re.search(r'(?<!\w)'+pattern_literal(v)+r'(?!\w)',b,re.I) for v in args) and any(re.search(r'\b'+re.escape(f)+r'\b',b,re.I) for f in plan_.forms)
            if re.search(BLOCK,b,re.I) or re.search(grammar.MODAL,b,re.I):
                if related or re.search(r'\b(?:alternative account|corrected|correction|instead)\b',b,re.I):blocked.append(j)
                continue
            views=projections(b)
            if plan_.actor and re.fullmatch(r"[A-Z][\w'-]*(?: [A-Z][\w'-]*)+",plan_.actor):
                # Explicit role-title prefix preceding the exact proper name.
                # Never remove a relational noun phrase such as "son of".
                role=r"(?:[A-Za-z-]+ ){0,3}(?:scientist|historian|professor|engineer|physician|researcher|writer|artist|composer|architect|director|astronomer|mathematician|politician|journalist)"
                for t in list(views):
                    n=re.match(r"^(?:the )?"+role+r" ("+re.escape(plan_.actor)+r" .+)$",t,re.I)
                    if n and not re.search(r"\b(?:of|former|alleged|not|acting)\b",t[:n.start(1)],re.I):views.append(n[1])
            for t in sorted(set(views),key=lambda v:(len(v),v)):
                c=prior.candidate(t,plan_,j)
                if c and c.positive:
                    z=proof(c.value,b,x,j,plan_.slot,c.actor)
                    if z:found.append(z);break
            else:
                if related:blocked.append(j)
        trace.append(dict(plan=asdict(plan_),blocked=blocked,candidates=[asdict(z) for z in found]))
        if found and (blocked or len({norm(z.value) for z in found})!=1):return None,[],trace,"abstraction conflict"
        if found:hits.append(found[0])
    if len(hits)!=1:return None,[],trace,"abstraction no unique projection"
    return hits[0],[],trace,"native clause abstraction"

def answer(root,sentences,question):
    base=prior.answer(root,sentences,question)
    if base["answer"] is not None or base.get("referential_hypotheses") or any(t.get("roots",0) for t in base.get("trace",[])):return base
    if any(w in base.get("reason","").lower() for w in ("conflict","contradiction","ambig","negative","unresolved","invalid","malformed","bound","equivocation","revok")):return base
    if len(sentences)>256 or len(question)>2048 or any(len(s)>8192 for s in sentences):return base
    scope,q=temporal.scoped_query(question)
    if q is None:return base
    m=re.match(r"As of sentence (\d+),\s*",q,re.I);h=int(m[1]) if m else len(sentences)
    if m:q=q[m.end():]
    if not 1<=h<=len(sentences):return base
    try:parts=seg.spans(sentences[:h])
    except ValueError:return base
    if len(parts)>128:return base
    if any(re.search(r'\b(?:supersedes|was corrected from|also known as|refers to)\b',x.text,re.I) for x in parts):return base
    final,deps,tr,reason=solve(parts,sentences,scope,q)
    # Don't replace previous structured abstention with unsupported new trace
    # unless a new proof existed at some prefix.
    timeline=[];history=[]
    for k in range(h):
        active=[x for x in parts if x.source<=k]
        z,d,t,r=solve(active,sentences,scope,q)
        if z:
            anchors=sorted({x.source for x in d}-{z.source})
            assert sentences[z.source][z.start:z.end]==z.value
            for x in d:assert sentences[x.source][x.start:x.end]==x.value
            timeline.append([dict(value=z.value,citation=z.source,anchors=anchors,key=old.digest(dict(scope=scope,query=q,terminal=asdict(z),dependencies=[asdict(x) for x in d])))])
        else:timeline.append([])
        history.append(dict(source_step=k+1,proof=asdict(z) if z else None,dependencies=[asdict(x) for x in d],tree=t,reason=r))
    if not any(timeline):return base
    r=old.gate(root,timeline,reason,sentences,question)
    r["abstraction_trace"]=history;r["evidence_horizon"]=h
    return r

def answer_prompt(root,prompt):
    try:s,q=old.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,s,q)
