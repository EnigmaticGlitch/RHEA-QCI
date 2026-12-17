"""Native polyphasic hypothesis generation and independent cloze verification.
Proposal scores never authorize an answer. All new admissions use PMR.
"""
from dataclasses import dataclass,asdict
import re
import semantic_induction as prior
import semantic_abstraction as abstraction
import semantic_discovery as discovery
import contextual_segmentation as seg
import temporal_causal_semantics as temporal
import recursive_semantics as grammar
import semantic_context as old

TOKEN=prior.TOKEN; STOP=prior.STOP
CAP=2048; TOP=32; MAX_SPAN=18
MONTH=set("january february march april may june july august september october november december".split())
NUM=set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion".split())
PREP=set("in on at from to during by for with of about because through after before into under over between".split())
AUX=set("is are was were do does did has have had".split())
BLOCK=abstraction.BLOCK

@dataclass(frozen=True)
class Hypothesis:
    value:str
    source:int
    start:int
    end:int
    channel:str
    rank_score:float

@dataclass(frozen=True)
class Cloze:
    prefix:tuple
    suffix:tuple
    kind:str
    verb_index:int=-1
    verb_forms:tuple=()

def qt(s):return prior.seq(s)
def clean(s):return s.strip().rstrip("?")
def word(t):return bool(re.search(r"\w",t))
def lexical(t):return {x for x in t if word(x) and x not in STOP}
def quantity(t):
    return bool(t and any(re.fullmatch(r"\d[\d,.]*",x) or x in NUM for x in t))
def date(t):
    return bool(t and (any(re.fullmatch(r"\d{3,4}",x) or x in MONTH or x in ("century","centuries","decade","decades") for x in t)))
def qkind(q):
    x=qt(q)
    if x[:2]==("how","many") or x[:2]==("how","much"):return "quantity"
    if x and (x[0]=="when" or x[:3]==("in","what","year") or x[:2]==("what","year")):return "date"
    if x and x[0]=="who":return "entity"
    if x and x[0]=="where":return "place"
    return "span"

def typed(value,kind):
    t=qt(value)
    if not t or not any(word(x) for x in t) or len(t)>30:return False
    if kind=="year":return bool(re.fullmatch(r"\d{4}",value.strip()))
    if kind.startswith("typed:"):
        k=kind[6:];return (k in t or k+"s" in t or (k.endswith("s") and k[:-1] in t)) and len(t)<=12 and not any(x in AUX for x in t)
    if kind=="date":return date(t) and len(t)<=10 and not any(x in AUX for x in t)
    if kind=="quantity":return quantity(t) and len(t)<=6 and all(re.fullmatch(r"\d[\d,.]*",x) or x in NUM or x in ("and","-",",",".","%","approximately","about","around","over","under") for x in t)
    if kind=="entity":return bool(re.match(r"[A-Z]",value)) and not any(x in AUX for x in t) and len(t)<=12
    if kind=="place":return not date(t) and len(t)<=18 and not any(x in AUX for x in t)
    if kind=="cause":return len(t)<=24
    return len(t)<=24 and t[0] not in PREP and not any(x in AUX for x in t)

def bounds(sentences,question):
    if len(sentences)>256 or len(question)>2048 or any(len(s)>8192 for s in sentences):return None
    scope,q=temporal.scoped_query(question)
    if q is None:return None
    m=re.match(r"As of sentence (\d+),\s*",q,re.I);h=int(m[1]) if m else len(sentences)
    if m:q=q[m.end():]
    if not 1<=h<=len(sentences):return None
    try:parts=seg.spans(sentences[:h])
    except ValueError:return None
    if len(parts)>128 or sum(len(p.text) for p in parts)>24000:return None
    return scope,q,h,parts

def generate(parts,sources,scope,q,cap=CAP):
    """Phase channels: typed spans, named spans, phrase spans, broad spans.
    Rank is a search-budget heuristic, not an entailment score."""
    qw=lexical(qt(q));kind=qkind(q);out=[]
    for p in parts:
        b=seg.selected_body(p,sources,scope)
        if b is None:continue
        o=p.text.find(b)
        if o<0:continue
        ms=list(TOKEN.finditer(b));t=[m.group().casefold() for m in ms]
        if len(t)>220:continue
        relevance=len(qw&lexical(t))/max(1,len(qw))
        isword=[word(x) for x in t]
        isdate=[date((x,)) for x in t];isnum=[quantity((x,)) for x in t]
        for i in range(len(t)):
            if not isword[i]:continue
            spanlex=set();hasdate=False;hasnum=False;hasaux=False
            for j in range(i+1,min(len(t),i+MAX_SPAN)+1):
                k=j-1;x=t[k];hasdate|=isdate[k];hasnum|=isnum[k];hasaux|=x in AUX
                if isword[k] and x not in STOP:spanlex.add(x)
                if not isword[k] and x not in (".","%",")"):continue
                value=b[ms[i].start():ms[k].end()]
                if len(value)>240:continue
                n=j-i
                if hasdate and n<=10:ch="temporal"
                elif hasnum and n<=8:ch="quantity"
                elif value[:1].isupper() and n<=10:ch="named"
                elif n<=12 and not hasaux:ch="phrase"
                else:ch="broad"
                preference=2.0 if ((kind=="date" and ch=="temporal") or (kind=="quantity" and ch=="quantity") or (kind in ("entity","place") and ch=="named")) else 0.
                boundary=(.25 if i==0 or t[i-1] in PREP|{",",":",";","("} else 0)+(.25 if j==len(t) or t[j] in PREP|{",",":",";",".",")"} else 0)
                novelty=len(spanlex-qw)/max(1,len(spanlex))
                score=round(4*relevance+preference+boundary+.4*novelty-.035*n,5)
                out.append(Hypothesis(value,p.source,p.start+o+ms[i].start(),p.start+o+ms[k].end(),ch,score))
    # Dedupe by exact location, stable selection; never rank proof by this score.
    best={}
    for x in out:
        k=(x.source,x.start,x.end)
        if k not in best or x.rank_score>best[k].rank_score:best[k]=x
    ordered=sorted(best.values(),key=lambda x:(-x.rank_score,x.source,x.start,x.end))
    return (ordered[:cap] if cap is not None else ordered),len(best)

def plans(q):
    t=qt(q);out=set()
    if not t:return ()
    def add(pre,suf,kind,v=-1,forms=()):
        if len(pre)+len(suf)>=2 and len(pre)+len(suf)<=40:
            out.add(Cloze(tuple(pre),tuple(suf),kind,v,tuple(sorted(set(forms)))))
    # Transform explicit interrogative inversion into a declarative cloze.
    # No arbitrary deletion of question constraints.
    wh=t[0];start=1;kind=qkind(q);unit=()
    if t[:3]==("in","what","year"):wh="when";start=3;kind="year"
    elif t[:2]==("what","year"):wh="when";start=2;kind="year"
    elif t[:2]==("how","many"):
        wh="quantity";start=2
        ix=next((i for i in range(start,len(t)) if t[i] in AUX),None)
        if ix is None or ix==start:return ()
        unit=t[start:ix];start=ix
        if not lexical(unit) or len(unit)>7:return ()
    if wh in ("which","what") and start+2<len(t) and t[start] not in AUX and t[start] not in STOP:
        # A stated type must occur in the answer itself; do not infer
        # membership from world knowledge or capitalization.
        typ=t[start];verb=t[start+1]
        if verb in grammar.FORMS or verb.endswith(("ed","s")):
            fs=discovery.forms(verb)
            if fs:add((),t[start+1:],"typed:"+typ,-2,fs)
    if wh not in ("what","who","when","where","why","quantity"):return tuple(out)
    rest=t[start:]
    if not rest:return ()
    if rest[0] in ("did","do","does"):
        r=rest[1:]
        for i in range(1,min(13,len(r))):
            subject=r[:i];verb=r[i];tail=r[i+1:]
            if not discovery.noun(" ".join(subject)) or not re.fullmatch(r"[a-z][a-z-]{1,}",verb):continue
            fs=discovery.forms(verb)
            if not fs and len(verb)==3 and verb.endswith("e"):fs=(verb,verb+"d",verb+"s")
            if not fs:continue
            pre=subject+(verb,)
            if wh in ("what","who"):add(pre,tail,"entity" if wh=="who" else "span",i,fs)
            elif wh=="quantity":add(pre,unit+tail,"quantity",i,fs)
            elif wh=="why":add(pre+tail+("because",),(),"cause",i,fs)
            elif wh in ("when","where"):
                for p in (("in","on","during","at") if wh=="when" else ("in","at","from","to")):
                    add(pre+tail+(p,),(),kind,i,fs)
    elif rest[0] in ("is","are","was","were","has","have","had"):
        aux=rest[0];r=rest[1:]
        if not r:return ()
        if wh=="quantity":add((),unit+(aux,)+r,"quantity")
        elif wh in ("what","who"):
            # Copula inversion, or exact asked complement after a predicate.
            if aux in ("is","are","was","were") and not any(x in AUX for x in r):
                add(r+(aux,),(),"entity" if wh=="who" else "span")
                if wh=="who":add((),(aux,)+r,"entity")
            for i in range(1,min(13,len(r))):
                if not discovery.noun(" ".join(r[:i])):continue
                add(r[:i]+(aux,)+r[i:],(),"entity" if wh=="who" else "span")
        elif wh in ("when","where"):
            for i in range(1,min(13,len(r)+1)):
                if not discovery.noun(" ".join(r[:i])):continue
                for p in (("in","on","during","at") if wh=="when" else ("in","at","from","to")):
                    add(r[:i]+(aux,)+r[i:]+(p,),(),kind)
    elif wh in ("what","who"):
        # Subject WH: preserve the exact supplied predicate and arguments.
        if len(rest)>=2 and word(rest[0]) and rest[0] not in STOP and (rest[0] in grammar.PAST or rest[0].endswith(("ed","s"))):
            add((),rest,"entity" if wh=="who" else "span")
    return tuple(sorted(out,key=lambda p:(p.prefix,p.suffix,p.kind,p.verb_index,p.verb_forms)))

def match(plan,view):
    t,m=prior.tokens(view);left=plan.prefix;right=plan.suffix
    if len(t)<=len(left)+len(right):return None
    for i,z in enumerate(left):
        if i==plan.verb_index:
            if t[i] not in plan.verb_forms:return None
        elif t[i]!=z:return None
    if right:
        tail=t[-len(right):]
        if plan.verb_index==-2:
            if tail[0] not in plan.verb_forms or tail[1:]!=right[1:]:return None
        elif tail!=right:return None
    j=len(t)-len(right);value=view.strip()[m[len(left)].start():m[j-1].end()]
    if not typed(value,plan.kind) or not abstraction.phrase(value):return None
    # Role boundary guard: unknown gap is a phrase, not a second assertion
    # or an unrequested relation.
    if plan.kind not in ("cause","date") and any(z in (";",":","?","!") for z in qt(value)):return None
    return value

def views(b):
    if re.match(r"^(?:Before|After|Following)\b",b,re.I):return [b]
    out=prior.views(b)
    for v in list(out):
        # Do not discard before/after/following constraints: doing so can
        # erase an inconsistent chronology even if the focal date is literal.
        # Temporal adjunct at end is optional only when question template
        # still matches every expressed constraint.
        m=re.match(r"^(.+?) (?:in|on|during) (?:[A-Z][a-z]+ (?:\d{1,2}, )?)?\d{4}$",v)
        if m:out.append(m[1])
        # Retain explicit frequency qualification in original proof record.
        for z in re.finditer(r"\b(?:is|was|are|were) (?:often|commonly|generally|typically) ",v,re.I):
            t=v[:z.start()]+z.group().split()[0]+" "+v[z.end():]
            out.append(t)
    return sorted(set(out),key=lambda s:(len(s),s))[:24]

def investigate(parts,sources,scope,q,pool,pp):
    byloc={(x.source,x.start,x.end):x for x in pool};hits=[];trace=[];potential=[]
    for j,p in enumerate(parts):
        b=seg.selected_body(p,sources,scope)
        if b is None:continue
        t=qt(b)
        for plan in pp:
            fixed=lexical(plan.prefix+plan.suffix)
            # Ignore inflection for the blocked relation predicate only.
            if plan.verb_index>=0:
                fixed=fixed-{plan.prefix[plan.verb_index]}
            elif plan.verb_index==-2:fixed=fixed-{plan.suffix[0]}
            related=bool(fixed) and fixed.issubset(set(t))
            if re.search(BLOCK,b,re.I) or re.search(grammar.MODAL,b,re.I):
                if related or re.search(r"\b(?:alternative account|corrected|correction|instead|superseded)\b",b,re.I):potential.append((j,"veto"))
                continue
            for view in views(b):
                value=match(plan,view)
                if not value:continue
                z=abstraction.proof(value,b,p,j,"cloze:"+plan.kind," ".join(plan.prefix))
                if z and (z.source,z.start,z.end) in byloc:
                    hits.append(z);trace.append(dict(proof=asdict(z),plan=asdict(plan)))
                break
            else:
                if related:potential.append((j,"opaque"))
    if not hits:return None,trace,"hypothesis no structural proof"
    # A clause with a proof is not opaque just because other candidate
    # inversion plans failed. A different related unparsed source is a veto.
    hit_segments={z.segment for z in hits}
    if any(k=="veto" or j not in hit_segments for j,k in potential):return None,trace,"hypothesis unresolved evidence"
    if len({abstraction.norm(z.value) for z in hits})!=1:return None,trace,"hypothesis competing values"
    return min(hits,key=lambda z:(z.source,z.start,z.end)),trace,"native polyphasic proof"

def answer(root,sentences,question):
    base=prior.answer(root,sentences,question)
    if base["answer"] is not None or base.get("referential_hypotheses") or any(t.get("roots",0) for t in base.get("trace",[])):return base
    if any(w in base.get("reason","").lower() for w in ("conflict","contradiction","ambig","negative","unresolved","invalid","malformed","bound","equivocation","revok")):return base
    b=bounds(sentences,question)
    if not b:return base
    scope,q,h,parts=b;pp=plans(q)
    if not pp:return base
    if any(re.search(r"\b(?:supersedes|was corrected from|also known as|refers to)\b",p.text,re.I) for p in parts):return base
    # Generation precedes investigation; no candidate is admitted by rank.
    timeline=[];history=[]
    all_candidates,_=generate(parts,sentences,scope,q,cap=None)
    for k in range(h):
        active=[p for p in parts if p.source<=k]
        visible=[x for x in all_candidates if x.source<=k];pool=visible[:CAP];total=len(visible)
        z,tr,reason=investigate(active,sentences,scope,q,pool,pp)
        if z:
            assert sentences[z.source][z.start:z.end]==z.value
            timeline.append([dict(value=z.value,citation=z.source,anchors=[],key=old.digest(dict(scope=scope,query=q,proof=asdict(z))))])
        else:timeline.append([])
        history.append(dict(source_step=k+1,candidates=len(pool),generated=total,proof=asdict(z) if z else None,structural_matches=tr,reason=reason))
    if not any(timeline):return base
    r=old.gate(root,timeline,reason,sentences,question)
    r["polyphasic_trace"]=history;r["evidence_horizon"]=h
    return r

def answer_prompt(root,prompt):
    try:s,q=old.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,s,q)

def diagnose(sentences,question):
    b=bounds(sentences,question)
    if not b:return [],0
    scope,q,h,parts=b
    return generate(parts,sentences,scope,q)
