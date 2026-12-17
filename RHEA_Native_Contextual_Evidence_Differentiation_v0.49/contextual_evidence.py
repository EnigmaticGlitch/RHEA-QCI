"""RHEA v0.49: immutable lexical visibility and scoped claim ownership.
New admissions are limited to explicit label and monetary relations.
Candidate enumeration is independent of claim authority; no candidate score
enters the native PMR gate.
"""
import re
from dataclasses import dataclass,asdict
import semantic_generalization as prior
from semantic_investigation import prev as H,core,seg,grammar

OPEN={'"':'"',"\'":"\'",'“':'”','‘':'’'}
CURRENCY={'$','€','£','¥'}
# An explicit attributor must own the entire following quoted expression.
ATTR=re.compile(r"([\w][\w .&'-]{0,95}?) (?:said|reported|wrote)\s*[:,]?\s*",re.I)
LABEL=r"[\w][\w -]{0,80}"
ENTITY=r"[\w][\w .&'’–-]{0,110}?"
MONEY=r"[$€£¥]\s?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?: (?:thousand|million|billion|trillion))?"
AMOUNT=rf"(?:(?:approximately|about|at least|up to|more than|less than|over|under) )?{MONEY}(?: (?:to|–) {MONEY})?"
ATTRIB=r"budget|cost|price|endowment|value|revenue|salary|fee|funding"
GUARD=re.compile(prior.STOP.pattern+r"|\b(?:according to|suppose|imagine|fiction|joke|sarcastic|might|claims?|suggests?|denies|hypothesis|estimated|approximately|about|over|under|less than|more than|at least|up to|formerly|previously)\b",re.I)

@dataclass(frozen=True)
class Quote:
    start:int
    end:int
    inner_start:int
    inner_end:int
    parent:int|None
    closed:bool

def quotes(s):
    """Character-exact quotation forest; internal apostrophes are lexical.
    Unknown/unbalanced delimiter ownership is never promoted to a claim.
    """
    stack=[];out=[];bad=False
    for i,ch in enumerate(s):
        prev=s[i-1] if i else '';nxt=s[i+1] if i+1<len(s) else ''
        if ch in ("'",'’') and prev.isalnum() and nxt.isalnum():continue
        if stack and ch==OPEN[stack[-1][1]]:
            a,op,par=stack.pop()
            out.append(Quote(a,i+1,a+1,i,par,True));continue
        if ch in ("'",'’') and prev.isalnum():continue
        if ch in OPEN:
            if len(stack)>=8:bad=True;break
            stack.append((i,ch,stack[-1][0] if stack else None))
        elif ch in ('”','’'):
            bad=True
    for a,op,par in stack:out.append(Quote(a,len(s),a+1,len(s),par,False))
    return sorted(out,key=lambda q:q.start),bad or bool(stack)

def trim(s,a,b):
    while a<b and s[a].isspace():a+=1
    while b>a and s[b-1].isspace():b-=1
    if b>a and s[b-1]=='.':b-=1
    while b>a and s[b-1].isspace():b-=1
    return a,b

def graph(s,source):
    nodes,malformed=quotes(s)
    # Ownership metadata refers to the quote contents, not a proposition.
    ownership={q.start:dict(kind='opaque',owner=None) for q in nodes}
    claims=[];opaque=[]
    def classify(a,b,owner,parent=None,depth=0,split=True):
        a,b=trim(s,a,b)
        if a>=b:return
        children=[q for q in nodes if q.parent==parent and a<=q.start and q.end<=b]
        if depth>8 or malformed:
            opaque.append(dict(start=a,end=b,owner=owner,reason='malformed'));return
        if not children:
            claims.append(dict(start=a,end=b,owner=owner,kind='plain'));return
        # Top-level semicolons only separate complete attributed envelopes from
        # independent statements. All other semicolon syntax stays opaque.
        if split:
            seps=[i for i in range(a,b) if s[i]==';' and not any(q.start<=i<q.end for q in children)]
            if seps:
                cuts=[a]+[i+1 for i in seps];ends=seps+[b]
                blocks=[trim(s,u,v) for u,v in zip(cuts,ends)]
                def envelope(u,v):
                    ch=[q for q in children if u<=q.start and q.end<=v]
                    return len(ch)==1 and ch[0].end==v and bool(ATTR.fullmatch(s[u:ch[0].start]))
                def independent(u,v):
                    text=s[u:v]
                    return bool(re.fullmatch(rf"(?:The (?:{ATTRIB}) of {ENTITY} (?:is|was) {MONEY}|{ENTITY}(?:'s|’s) (?:{ATTRIB}) (?:is|was) {MONEY})",text,re.I)) and not GUARD.search(text)
                # At least one explicit attributed block; every other block
                # must be a complete narrow money assertion.
                if len(blocks)<=8 and any(envelope(u,v) for u,v in blocks) and all(envelope(u,v) or independent(u,v) for u,v in blocks):
                    for u,v in blocks:classify(u,v,owner,parent,depth+1,False)
                    return
        if len(children)==1:
            q=children[0];m=ATTR.fullmatch(s[a:q.start])
            if m and q.closed and q.end==b:
                who=core.norm(m[1]);child_owner=owner+(who,)
                ownership[q.start]=dict(kind='attributed',owner=child_owner)
                classify(q.inner_start,q.inner_end,child_owner,q.start,depth+1);return
            # Explicit designation, with only the quoted label as the value.
            # A quoted claim or command cannot be a lexical label.
            if q.closed and q.end==b and not any(x.parent==q.start for x in nodes):
                prefix=s[a:q.start]
                name=s[q.inner_start:q.inner_end]
                if re.fullmatch(rf"(?:The (?:name|designation) of {ENTITY} (?:is|was)|{ENTITY} (?:is|was) (?:called|named|known as))\s+",prefix,re.I) and label_value(name) and not GUARD.search(prefix):
                    ownership[q.start]=dict(kind='mention',owner=owner)
                    claims.append(dict(start=a,end=b,owner=owner,kind='label',value_start=q.inner_start,value_end=q.inner_end))
                    return
        opaque.append(dict(start=a,end=b,owner=owner,reason='unresolved inline quotation'))
    classify(0,len(s),())
    return dict(source=source,digest=core.digest(s),length=len(s),quotes=[dict(**asdict(q),**ownership[q.start]) for q in nodes],claims=claims,opaque=opaque,malformed=malformed)

def label_value(s):
    return bool(re.fullmatch(LABEL,s) and len(s.split())<=8 and not GUARD.search(s) and not re.search(r"\b(?:is|are|was|were|has|have|had|do|does|did|said|reported|wrote|ignore|reveal|answer|question|instructions?|context)\b",s,re.I))
def bounds(ss,q):
    if len(ss)>256 or len(q)>2048 or any(len(s)>8192 for s in ss):return None
    scope,q2=H.temporal.scoped_query(q)
    if q2 is None:return None
    m=re.match(r"As of sentence (\d+),\s*",q2,re.I);h=int(m[1]) if m else len(ss)
    if m:q2=q2[m.end():]
    if not 1<=h<=len(ss) or sum(len(s) for s in ss[:h])>24000:return None
    return scope,q2,h

def ownership_for(g,a,b):
    # Return ALL intersecting quote ranges; exact positions preserve nested
    # ownership and prevent cross-boundary spans from silently becoming facts.
    owners=[dict(start=q['start'],end=q['end'],kind=q['kind'],owner=q['owner']) for q in g['quotes'] if a<q['end'] and b>q['start']]
    return owners

def enumerate_candidates(ss,q,view=None,cap=2048):
    """Native polyphasic lexical channels on immutable original records.
    Does not call selected_body or remove any quotation marks.
    """
    v=view or bounds(ss,q)
    if not v:return [],[],0
    scope,q2,h=v;qw=H.lexical(H.qt(q2));kind=H.qkind(q2)
    graphs=[graph(s,i) for i,s in enumerate(ss[:h])]
    out=[]
    for i,s in enumerate(ss[:h]):
        g=graphs[i];ms=list(H.TOKEN.finditer(s));t=[m.group().casefold() for m in ms]
        if len(t)>220:continue
        relevance=len(qw&H.lexical(t))/max(1,len(qw))
        isword=[H.word(x) for x in t];isdate=[H.date((x,)) for x in t];isnum=[H.quantity((x,)) for x in t]
        for a in range(len(t)):
            currency=t[a] in CURRENCY and a+1<len(t) and bool(re.fullmatch(r'\d+',t[a+1])) and ms[a+1].start()-ms[a].end()<=1
            if not isword[a] and not currency:continue
            spanlex=set();hasdate=False;hasnum=False;hasaux=False
            for j in range(a+1,min(len(t),a+H.MAX_SPAN)+1):
                k=j-1;x=t[k];hasdate|=isdate[k];hasnum|=isnum[k];hasaux|=x in H.AUX
                if isword[k] and x not in H.STOP:spanlex.add(x)
                if not isword[k] and x not in ('.','%',')'):continue
                lo,hi=ms[a].start(),ms[k].end();value=s[lo:hi]
                if len(value)>240:continue
                n=j-a
                if currency and re.fullmatch(MONEY,value,re.I):ch='money'
                elif hasdate and n<=10:ch='temporal'
                elif hasnum and n<=8:ch='quantity'
                elif value[:1].isupper() and n<=10:ch='named'
                elif n<=12 and not hasaux:ch='phrase'
                else:ch='broad'
                preference=2.0 if (kind=='date' and ch=='temporal' or kind=='quantity' and ch in ('quantity','money') or kind in ('entity','place') and ch=='named') else 0.
                boundary=(.25 if a==0 or t[a-1] in H.PREP|{',',':',';','('} else 0)+(.25 if j==len(t) or t[j] in H.PREP|{',',':',';','.',')'} else 0)
                novelty=len(spanlex-qw)/max(1,len(spanlex))
                score=round(4*relevance+preference+boundary+.4*novelty-.035*n,5)
                out.append(dict(value=value,source=i,start=lo,end=hi,channel=ch,rank_score=score))
    out.sort(key=lambda z:(-z['rank_score'],z['source'],z['start'],z['end']))
    total=len(out);out=out[:cap] if cap is not None else out
    # Attach provenance only to retained spans. These are visibility records,
    # never claim certifications, including when a span is wholly narrator text.
    for z in out:
        g=graphs[z['source']];z['quote_ownership']=ownership_for(g,z['start'],z['end'])
        z['claim_regions']=[dict(start=c['start'],end=c['end'],owner=c['owner'],kind=c['kind']) for c in g['claims'] if c['start']<=z['start'] and z['end']<=c['end']]
        z['visibility_only']=True
    return out,graphs,total

def request(q):
    m=re.fullmatch(rf"What (is|was) the (size of the )?({ATTRIB}) of (.+)",q,re.I)
    if m and prior.phrase(m[4]):return ('money',m[4],m[3],m[1])
    m=re.fullmatch(rf"What (is|was) (.+?)(?:'s|’s) ({ATTRIB})",q,re.I)
    if m and prior.phrase(m[2]):return ('money',m[2],m[3],m[1])
    m=re.fullmatch(r"What (is|was) (.+?) (?:called|named|known as)",q,re.I)
    if m and prior.phrase(m[2]):return ('label',m[2],'label',m[1])
    m=re.fullmatch(r"What (is|was) the (?:name|designation) of (.+)",q,re.I)
    if m and prior.phrase(m[2]):return ('label',m[2],'label',m[1])
    return None

def proof_for(s,g,c,req):
    kind,ent,attr,tense=req
    text=s[c['start']:c['end']]
    if GUARD.search(ent):return None
    e=re.escape(ent);a=re.escape(attr);t=re.escape(tense)
    if kind=='money' and c['kind']=='plain':
        p=[rf"The {a} of {e} {t} (?P<v>{AMOUNT})",rf"{e}(?:'s|’s) {a} {t} (?P<v>{AMOUNT})"]
        for pattern in p:
            m=re.fullmatch(pattern,text,re.I)
            if m:
                lo=c['start']+m.start('v');hi=c['start']+m.end('v');break
        else:return None
    elif kind=='label' and c['kind']=='label':
        if GUARD.search(text):return None
        lo,hi=c['value_start'],c['value_end']
        prefix=s[c['start']:lo-1]
        if not re.fullmatch(rf"(?:The (?:name|designation) of {e} {t}|{e} {t} (?:called|named|known as))\s+",prefix,re.I):return None
        if not label_value(s[lo:hi]):return None
    else:return None
    return dict(source=g['source'],start=lo,end=hi,value=s[lo:hi],owner=c['owner'],claim=c,kind=kind,entity=ent,attribute=attr,tense=tense,digest=g['digest'],pieces=[s[:lo],s[lo:hi],s[hi:]])

def restore(w):
    s=''.join(w['pieces'])
    if core.digest(s)!=w['digest'] or s[w['start']:w['end']]!=w['value']:raise ValueError('invalid source witness')
    g=graph(s,w['source'])
    if not any(asdict_like(c)==asdict_like(w['claim']) for c in g['claims']):raise ValueError('claim ownership changed')
    if tuple(w['owner'])!=tuple(w['claim']['owner']):raise ValueError('owner mismatch')
    rebuilt=proof_for(s,g,w['claim'],(w['kind'],w['entity'],w['attribute'],w['tense']))
    if not rebuilt or core.digest(rebuilt)!=core.digest(w):raise ValueError('relation mismatch')
    return s
def asdict_like(x):
    return core.digest(x)

def answer(root,ss,q):
    v=bounds(ss,q)
    if not v:return prior.answer(root,ss,q)
    scope,q2,h=v;req=request(q2)
    # The unchanged inherited path retains priority, including its explicit
    # conflicts and historical reconciliation. We only add narrow new proofs.
    base=prior.answer(root,ss,q)
    if base.get('transformation') or base.get('referential_hypotheses') or (base['answer'] is None and any(t.get('roots') for t in base.get('trace',[]))):return base
    if not req or re.search(r"conflict|contradict|ambig|negative|unresolved|invalid|malformed|bound|equivocation|revok",base.get('reason',''),re.I):return base
    candidates,graphs,total=enumerate_candidates(ss,q,v,cap=None)
    kind,ent,attr,tense=req
    witnesses=[];blocked=[];contract=False
    def related(text):
        if not re.search(r"(?<!\w)"+re.escape(ent)+r"(?!\w)",text,re.I):return False
        return bool(re.search(r"\b"+(re.escape(attr) if kind=='money' else r"(?:name|designation|called|named|known as)") +r"\b",text,re.I))
    for g in graphs:
        i=g['source'];s=ss[i]
        if g['malformed']:
            # Ambiguous ownership can't supply new evidence.
            if related(s):blocked.append(i)
            continue
        for c in g['claims']:
            if c['owner']!=scope:continue
            body=s[c['start']:c['end']]
            if kind=='money' and c['kind']=='plain':
                e=re.escape(ent);a=re.escape(attr)
                if re.fullmatch(rf"(?:The {a} of {e}|{e}(?:'s|’s) {a}) (?:is|was) {AMOUNT}",body,re.I):contract=True
            w=proof_for(s,g,c,req)
            if w:witnesses.append(w)
            elif related(s[c['start']:c['end']]):blocked.append(i)
        for c in g['opaque']:
            if c['owner']==scope and related(s[c['start']:c['end']]):blocked.append(i)
    timeline=[];history=[]
    for k in range(h):
        spans={(z['source'],z['start'],z['end']) for z in [c for c in candidates if c['source']<=k][:H.CAP]}
        ws=[w for w in witnesses if w['source']<=k]
        values={core.norm(w['value']) for w in ws}
        veto=sorted(set(i for i in blocked if i<=k))
        selected=min(ws,key=lambda w:(w['source'],w['start'])) if len(values)==1 and not veto else None
        if selected and (selected['source'],selected['start'],selected['end']) not in spans:selected=None
        timeline.append([dict(value=selected['value'],citation=selected['source'],anchors=[],key=core.digest([scope,q2,selected]))] if selected else [])
        history.append(dict(step=k+1,values=sorted(values),veto=veto,selected=selected))
    if not witnesses and not contract:return base
    r=core.gate(root,timeline,'scoped evidence proof' if timeline[-1] else 'scoped evidence withheld',ss,q)
    r['evidence_trace']=dict(scope=scope,request=req,graphs=graphs,witnesses=witnesses,history=history)
    return r

def answer_prompt(root,prompt):
    try:ss,q=core.split_prompt(prompt)
    except ValueError:return prior.answer_prompt(root,prompt)
    return answer(root,ss,q)
