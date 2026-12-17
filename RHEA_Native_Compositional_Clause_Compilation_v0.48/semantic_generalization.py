"""Native PMR compositional clause compiler.
Lexical variables are grounded by a query; source binders cannot discard fixed
arguments. Answer tokens are never included in compilation or ranking.
"""
from dataclasses import dataclass
import re
import semantic_transformation as prior
from semantic_investigation import prev as H,core,seg,grammar,ab
from semantic_discovery import forms,noun

@dataclass(frozen=True)
class Plan:
    family: str
    pattern: str
    kind: str
    anchors: tuple
    operators: tuple

NUM=r"(?:[0-9][0-9,]*|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?: thousand| million| billion)?"
DATE=r"(?:[0-9]{4}(?:[–-][0-9]{2,4}|s)?|(?:January|February|March|April|May|June|July|August|September|October|November|December)(?: [0-9]{1,2},)? [0-9]{4})"
GAP=r"(?P<answer>[^,;:!?“”‘’\[\]{}()]{1,160}?)"
STOP=re.compile(ab.BLOCK+"|"+grammar.MODAL+r"|\b(?:no|without|false|fictional|rumou?red|failed to|attempted|intended|alleged|hypothetical|possible|expected|supposed|suggested|disputed|retracted|supersedes|corrections?|alternative accounts?|misleading|example of|instead of)\b",re.I)
CONTRAST=re.compile(r"\b(?:correction|retraction|supersedes|alternative account|instead|actually|disputed|contradicts|incorrect|false)\b",re.I)
# Phrasal material permitted in an argument, with all words kept literal.
def phrase(x):
    return noun(x) and not re.search(r"\b(?:because|who|which|that|whether|when|while|if|not|never|was|were|is|are|has|have|had)\b",x,re.I)
def literal(x):
    return re.escape(x.strip())
def article(x):
    return re.sub(r"^(?:the|a|an) ","",x,flags=re.I)
def det(x):
    # Only the definite article is optional in an explicit title/label slot.
    return r"(?:the )?"+literal(re.sub(r"^the ","",x,flags=re.I))
def verb(x,past=False):
    # Inflect the interrogative's base verb, never reverse-stem arbitrary nouns.
    if x.lower() in grammar.LEX:
        f=grammar.LEX[x.lower()] if past else (x.lower(),x.lower()+"s",*grammar.LEX[x.lower()])
    elif re.fullmatch(r"[a-z]{4,20}",x,re.I):
        x=x.lower()
        if x.endswith("e"):f=(x+"d",) if past else (x,x+"s")
        elif x.endswith("y") and x[-2] not in "aeiou":f=(x[:-1]+"ied",) if past else (x,x[:-1]+"ies")
        else:f=(x+"ed",) if past else (x,x+"s")
    else:return None
    return "(?:"+"|".join(map(re.escape,f))+")"

def compile_query(q):
    q=q.strip().rstrip("?").strip()
    if len(q)>240 or STOP.search(q):return []
    pp=[]
    def add(f,p,k,anchors,*ops):
        if all(phrase(a) for a in anchors) and len(p)<800:
            pp.append(Plan(f,p,k,tuple(anchors),tuple(ops)))
    # The templates share literal variables between the interrogative and
    # declarative phases. An answer is bound only by a typed missing argument.
    m=re.fullmatch(r"How many (.+?) (are|were) (?:there )?(in|at|on) (.+)",q,re.I)
    if m:
        u,c,prep,x=m.groups();s=literal(u);r=literal(x);p=literal(prep);n=f"(?P<answer>{NUM})"
        for z,op in [(f"There {c} {n} {s} {p} {r}","existential"),(f"{p} {r}, there {c} {n} {s}","location-front"),(f"{n} {s} {c} {p} {r}","count-subject")]:
            add("count",z,"number",(u,x),"quantity-wh",op)
    m=re.fullmatch(r"How many (.+?) (?:does|do|did) (.+?) (have|contain|include)",q,re.I)
    if m:
        u,x,v=m.groups();past=" did " in q.lower();pred=("had" if past else "(?:has|have)") if v.lower()=="have" else verb(v,past)
        if pred:add("count",f"{literal(x)} {pred} (?P<answer>{NUM}) {literal(u)}","number",(x,u),"quantity-wh","auxiliary-inversion")
    # Explicit classification and naming. End-bound or embedded explicit
    # naming apposition preserves the antecedent exactly.
    m=re.fullmatch(r"(?:What (?:is|are|was|were) (?:the name (?:for|of|given to) )?(.+?)(?: (?:called|known as))|What (?:is|was) the name (?:for|of|given to) (.+))",q,re.I)
    if m:
        x=m[1] or m[2];r=det(x)
        add("label",f"{r} (?:is|are|was|were) (?:called|known as|named) {GAP}","label",(x,),"label-wh","predication")
        add("label",f"{r}, (?:also )?(?:called|known as|named) {GAP}, .+","label",(x,),"label-wh","explicit-apposition")
    m=re.fullmatch(r"(.+?) (is|are|was|were) (?:classified|labelled|labeled) as what",q,re.I)
    if m:
        x,c=m.groups();add("classification",f"{literal(x)} {c} (?:classified|labelled|labeled) as {GAP}","label",(x,),"postposed-wh","classification")
    m=re.fullmatch(r"Who (?:is|was) (the .+)",q,re.I)
    if m:
        x=m[1];r=literal(x)
        add("identity",f"{r} (?:is|was) {GAP}","name",(x,),"identity-wh","descriptor-subject")
        add("identity",f"{GAP} (?:is|was) {r}","name",(x,),"identity-wh","descriptor-predicate")
    # An explicitly expressed type may be checked in the predicate rather
    # than inferred from the proper name or general world knowledge.
    m=re.fullmatch(r"(?:What|Which) (.+?) (is|was|are|were) (.+)",q,re.I)
    if m:
        typ,c,tail=m.groups()
        if len(typ.split())<=4 and len(tail.split())>=2 and not typ.lower().startswith(("the ","name ","kind ","type ","percentage ","number ")):
            add("typed-description",f"{GAP} {c} (?:a|an|the) {literal(typ)} (?:that|which) {literal(tail)}","name",(typ,tail),"typed-wh","explicit-relative-description")
    # A type-modifier WH is an unbound modifier of a stated head noun.
    # The head noun and every requested predicate word remain in the frame.
    m=re.fullmatch(r"What (?:type|kind) of (.+?) (is|was|are|were) (.+)",q,re.I)
    if m:
        x,c,tail=m.groups()
        if len(x.split())<=4:
            add("type-modifier",f"{GAP} {literal(x)} {c} {literal(tail)}","label",(x,tail),"modifier-wh","nominal-binding")
    # An attribute at an explicitly bounded historical time.
    m=re.fullmatch(r"What (is|was) (the .+?) (?:prior to|before) ([0-9]{4})",q,re.I)
    if m:
        c,x,y=m.groups()
        a=literal(x)
        if x.lower().startswith("the accepted "):
            a="the (?:generally )?"+literal(x[4:])
        val=r"(?P<answer>[^,;!?]{1,100}?)"
        add("historical-attribute",f"Until {y},? {a} {c} {val}","measurement",(x,y),"temporal-limit","attribute-wh")
    # Copular classifications with a relative clause and explicit predicate.
    m=re.fullmatch(r"What (.+?) (?:is|are) (.+?) (?:called|labelled|labeled|classified as)",q,re.I)
    if m:
        typ,x=m.groups()
        if len(typ.split())<=3:
            add("class-label",f"{literal(x)} (?:is|are) (?:called|labelled|labeled|classified as) {GAP} {literal(typ)}","label",(typ,x),"typed-wh","classification")
    # Attribute questions bind the complete nominal phrase.
    m=re.fullmatch(r"What (is|was|are|were) (the .+? (?:of|for) .+)",q,re.I)
    if m:
        c,x=m.groups()
        if not x.lower().startswith(("the name ","the reason ","the type ","the kind ","the purpose ")):
            add("attribute",f"{literal(x)} {c} {GAP}","phrase",(x,),"attribute-wh","copular-relation")
    # Open class predicate slots. A verb can only be recognized through
    # inflection in the exact assertion after all fixed subject words.
    m=re.fullmatch(r"(What|Who|When) (did|does|do) (.+)",q,re.I)
    if m:
        wh,aux,tail=m.groups();t=tail.split()
        for i in range(1,min(len(t),15)):
            x=" ".join(t[:i]);v=t[i];obj=" ".join(t[i+1:]);fv=verb(v,aux.lower()=="did")
            if not fv or not phrase(x) or obj and not phrase(obj):continue
            if wh.lower()=="when" and obj:
                e=f"{literal(x)} {fv} {literal(obj)}";d=f"(?P<answer>{DATE})"
                for z,op in [(f"{e} (?:in|on|during) {d}","time-tail"),(f"(?:In|On|During) {d}, {e}","time-front")]:
                    add("event-date",z,"date",(x,obj),"temporal-wh",op)
            elif wh.lower() in ("what","who") and not obj:
                add("object",f"{literal(x)} {fv} {GAP}","name" if wh.lower()=="who" else "phrase",(x,),"object-wh","auxiliary-inversion")
            elif wh.lower()=="what" and obj.lower() in ("to","from","with","for","on","in","at","by"):
                add("oblique",f"{literal(x)} {fv} {literal(obj)} {GAP}","phrase",(x,),"oblique-wh","preposition-retained")
    # Explicit passive actor, with the whole patient and predicate retained.
    m=re.fullmatch(r"Who (?:was|were) (.+?) ([a-z]+ed) by",q,re.I)
    if m:
        x,v=m.groups();add("agent",f"{literal(x)} (?:was|were) {literal(v)} by {GAP}","name",(x,),"agent-wh","passive-roles")
    return pp[:80]

def typed(v,k):
    if not ab.phrase(v) or v!=v.strip() or STOP.search(v):return False
    if k=="measurement":return bool(re.fullmatch(r"[0-9][0-9,.]* [\w]+(?: \([0-9][0-9,.]* [\w]+\))?",v))
    if k=="number":return bool(re.fullmatch(NUM,v,re.I))
    if k=="date":return bool(re.fullmatch(DATE,v,re.I))
    if re.search(r"\b(?:is|are|was|were|has|have|had|did|does|will|which|who|that|where|when|then|because|and then|such as|including)\b",v,re.I):return False
    if k=="name":return bool(re.fullmatch(r"[A-Z][\w'’.-]*(?: (?:[A-Z][\w'’.-]*|de|of|the|van|von|da)){0,7}",v))
    if k=="label":return len(v.split())<=8 and bool(re.fullmatch(r"[\w][\w '’/&.-]*",v))
    return phrase(v) and len(v.split())<=14

def projections(b):
    yield b,"whole"
    # Explicit punctuation-delimited exemplification. The focal assertion
    # precedes the adjunct. All original text is retained in the witness.
    for m in re.finditer(r"(?:,\s*|\s+[–—]\s+)(?:among others|for example|including|such as)\b",b,re.I):
        yield b[:m.start()].rstrip(),"example-tail"
    # Additive extension preserves the first conjunct when the second adds
    # a new location or example. The source body is still polarity checked.
    for m in re.finditer(r" but also (?:in|at|on|among) ",b,re.I):
        yield b[:m.start()].rstrip(),"additive-conjunct"
    # Leading non-restrictive discourse adverb, with punctuation.
    m=re.match(r"(?:However|Moreover|Furthermore|Additionally|In particular|Hence|Thus),\s+",b,re.I)
    if m:
        yield b[m.end():],"discourse-prefix"
        for z in re.finditer(r" but also (?:in|at|on|among) ",b[m.end():],re.I):
            yield b[m.end():m.end()+z.start()].rstrip(),"discourse-additive"

def related(plan,b):
    # Opaque related evidence is conservatively a veto, irrespective of rank.
    # Exact phrase boundary avoids matching Arden inside Ardennes.
    return all(re.search(r"(?<!\w)"+literal(article(x))+r"(?!\w)",b,re.I) for x in plan.anchors)

def find(ss,q,view,plans):
    scope,q2,h,parts=view
    pool,_=H.generate(parts,ss,scope,q2,cap=None)
    witnesses=[];opaque=[]
    for p in parts:
        b=seg.selected_body(p,ss,scope)
        if not b:continue
        matched=False
        if not STOP.search(b) and not re.search(r'["“”]|\b(?:although|but(?! also (?:in|at|on|among) )|except|despite|either|neither|or)\b',b,re.I):
            for plan in plans:
                for s,projection in projections(b):
                    m=re.fullmatch(plan.pattern,s,re.I)
                    if not m:continue
                    v=m['answer']
                    if not typed(v,plan.kind):continue
                    # The bound answer must occur uniquely in its scoped body.
                    if b.count(s)!=1 or b.count(v)!=1:continue
                    off=ss[p.source].find(b,p.start,p.end)
                    if off<0 or ss[p.source].find(b,off+1,p.end)>=0:continue
                    lo=off+b.index(s)+m.start('answer');hi=lo+len(v)
                    src=ss[p.source]
                    w=dict(source=p.source,start=lo,end=hi,value=v,scope=scope,body_span=[off,off+len(b)],clause_span=[off+b.index(s),off+b.index(s)+len(s)],family=plan.family,operators=plan.operators+(projection,),anchors=plan.anchors,pieces=[src[:lo],v,src[hi:]],digest=core.digest(src))
                    witnesses.append(w);matched=True
        if not matched and (CONTRAST.search(b) or any(related(z,b) for z in plans)):
            opaque.append(p.source)
    timeline=[];trace=[]
    for k in range(h):
        locations={(z.source,z.start,z.end) for z in [x for x in pool if x.source<=k][:H.CAP]}
        ws=[w for w in witnesses if w['source']<=k]
        values={core.norm(w['value']) for w in ws}
        veto=[i for i in opaque if i<=k]
        selected=min(ws,key=lambda w:(w['source'],w['start'],w['family'])) if len(values)==1 and not veto else None
        if selected and (selected['source'],selected['start'],selected['end']) not in locations:selected=None
        timeline.append([dict(value=selected['value'],citation=selected['source'],anchors=[],key=core.digest([scope,q2,selected]))] if selected else [])
        trace.append(dict(step=k+1,values=sorted(values),veto=veto,selected=selected))
    return timeline,dict(plans=len(plans),witnesses=witnesses,trace=trace)

def restore(w):
    s=''.join(w['pieces'])
    if core.digest(s)!=w['digest'] or s[w['start']:w['end']]!=w['value']:raise ValueError("witness")
    return s

def answer(root,ss,q):
    base=prior.answer(root,ss,q)
    if base['answer'] is not None or base.get('transformation') or base.get('referential_hypotheses') or any(t.get('roots') for t in base.get('trace',[])):return base
    if re.search(r"conflict|contradict|ambig|negative|unresolved|invalid|malformed|bound|equivocation|revok",base.get('reason',''),re.I):return base
    v=H.bounds(ss,q)
    if not v:return base
    plans=compile_query(v[1])
    if not plans:return base
    timeline,trace=find(ss,q,v,plans)
    if not any(timeline):
        base['compiler_trace']=trace
        return base
    r=core.gate(root,timeline,'compiled proof' if timeline[-1] else 'compiled proof revoked',ss,q)
    r['compiler_trace']=trace
    return r

def answer_prompt(root,prompt):
    try:s,q=core.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,s,q)
