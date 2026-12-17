"""RHEA native research extension: independent typed event formation.

Parent modules are loaded as isolated parser namespaces. No process-global
mutation of the inherited engine. Source offsets and PMR authority are preserved.
"""
import sys,types, pathlib, re, collections
from dataclasses import replace,asdict
import clause_event_ownership as parent
import temporal_alignment as temporal
import semantic_normalization as N
import clause_anchoring as C
import relational_induction as R
from semantic_investigation import core
from semantic_hypotheses import CAP

MODES=('delimiter','typed-nominal','qualified','hard-block','typed-route')
BASESEP=re.compile(r'(?:,\s*(?:and|but)\s+|;\s*(?:(?:and|but)\s+)?|\s+(?:and|but)\s+)',re.I)
# A descriptor is explicit and noun-like. No relative, temporal, conditional,
# negative or reported clause is stripped. Source positions survive.
DESC=re.compile(r',\s*(?P<desc>(?:a|an|the) (?:[\w-]+ ){0,3}'+r'(?:'+C.PROF+r'|building|institution|organization|facility)'+r')\s*,\s*',re.I)
HARD=re.compile(r';\s*(?:(?:and|but)\s+)?',re.I)
BARE_GUARD=re.compile(r'\b(?:not|never|no|without|neither|either|or|did|does|do|will|would|could|should|may|might|has|have|had|is|are|was|were|been|being)\b',re.I)

def clone(module,name):
    obj=types.ModuleType(name);obj.__file__=module.__file__;sys.modules[name]=obj
    exec(compile(pathlib.Path(module.__file__).read_text(),module.__file__,'exec'),obj.__dict__)
    return obj

def coordinated_nominal(x):
    # Joint entity stays one exact role. Never infer that either individual
    # alone did a collective event. A verb-looking lowercase word inside a
    # conjunct is rejected rather than converted to an entity.
    if temporal.nominal(x):return True
    if not re.search(r'\band\b',x,re.I) or not C.nominal(x):return False
    parts=re.split(r'\s+and\s+',x,flags=re.I)
    if not 2<=len(parts)<=4:return False
    for a in parts:
        if not temporal.nominal(a) or BARE_GUARD.search(a):return False
        if any(temporal.finite(w) or w.casefold() in parent.STATE for w in re.findall(R.WORD,a)):return False
    return True

def make(mode):
    if mode not in MODES:raise ValueError(mode)
    m=clone(parent,'_rhea56_'+mode.replace('-','_'))
    t=clone(temporal,'_rhea56_t_'+mode.replace('-','_'));m.T=t
    m.SEP=BASESEP
    if mode in ('typed-nominal','qualified','hard-block','typed-route'):
        t.nominal=coordinated_nominal
        t.BARRIER=re.compile(temporal.BARRIER.pattern.replace('(?:and|or|','(?:or|',1),re.I)
    olddirect=m.direct_frames
    def decorated(s,a,b,prev=None,kind='direct'):
        out=olddirect(s,a,b,prev,kind)
        if mode in ('qualified','hard-block','typed-route') and kind=='direct':
            x=s[a:b]
            for hit in DESC.finditer(x):
                # Descriptor must attach to an independently identified actor
                # or passive patient and the first comma must touch that role.
                u,v=a+hit.start(),a+hit.end()
                if parent.ENVELOPE.search(hit[0]) or N.BLOCK.search(hit[0]) or temporal.BARE_YEAR.search(hit[0]):continue
                reduced=s[a:u]+' '+s[v:b];mp=list(range(a,u))+[None]+list(range(v,b))
                fs=t._frames(reduced,dict(start=0,end=len(reduced)))
                if len(fs)!=1:continue
                f=fs[0]
                try:
                    f=replace(f,actor=m.mapped_role(s,f.actor,mp),patient=m.mapped_role(s,f.patient,mp),predicate=m.mapped_role(s,f.predicate,mp),date=m.mapped_role(s,f.date,mp),preposition=m.mapped_role(s,f.preposition,mp),auxiliary=m.mapped_role(s,f.auxiliary,mp),qualifier=m.mapped_role(s,f.qualifier,mp),clause=(a,b),path=(('nominal-apposition',u,v),))
                except ValueError:continue
                subject=f.actor if f.voice=='active' else f.patient
                if not subject or subject.end!=u or f.predicate.start<v:continue
                out.append(m.Event(a,b,f,'affirmed','direct',None,(),(('apposition',u,v),),s[a:b],()))
        return list({core.digest(asdict(e)):e for e in out}.values())
    m.direct_frames=decorated
    olddecompose=m.decompose
    def decompose(s,c):
        nodes,diag=olddecompose(s,c)
        if nodes or mode=='delimiter':return nodes,diag
        a,b=c['start'],c['end'];body=s[a:b]
        if len(body)>1000 or parent.ENVELOPE.search(body):return nodes,diag
        # Single-node typed extension: a separate structural key, not silently
        # promoted to the old compound-rule book.
        fs=decorated(s,a,b)
        if len(fs)==1:
            n=fs[0];f=n.frame
            if n.qualifiers and any(q[0]=='apposition' for q in n.qualifiers):k='typed-single-apposition'
            elif any(r and re.search(r'\band\b',r.text,re.I) for r in (f.actor,f.patient)):k='typed-single-nominal'
            else:k=None
            if k:return [replace(n,inherited=k)],dict(reason=k,attempts=diag['attempts']+1)
        # Partial hard-boundary method: unresolved siblings remain explicit
        # opaque nodes and veto any related candidate. Never cross global
        # assertion/ownership envelopes or discard unparsed text.
        if mode in ('hard-block','typed-route'):
            cuts=list(HARD.finditer(body))
            if not cuts or len(cuts)>4:return nodes,diag
            spans=[(a, a+cuts[0].start())]+[(a+c.end(),a+cuts[i+1].start() if i+1<len(cuts) else b) for i,c in enumerate(cuts)]
            res=[]
            for j,(u,v) in enumerate(spans):
                u,v=m.trim(s,u,v);z=decorated(s,u,v)
                edge=() if j==0 else (a+cuts[j-1].start(),a+cuts[j-1].end(),cuts[j-1][0])
                if len(z)==1:res.append(replace(z[0],inherited='hard-block-direct',edge=edge))
                else:res.append(m.Event(u,v,None,'opaque','opaque-hard-block',None,(),(),s[u:v],edge))
            if any(n.frame for n in res) and any(n.frame is None for n in res):return res,dict(reason='typed-hard-block',attempts=diag['attempts']+len(res))
        return nodes,diag
    m.decompose=decompose
    return m

def blocked(base):
    return (base['answer'] is not None or any(t.get('roots') for t in base.get('trace',[])) or base.get('evidence_trace') or base.get('composition_trace') or base.get('transformation') or base.get('referential_hypotheses') or re.search(r'conflict|contradict|ambig|negative|unresolved|invalid|malformed|bound|equivocation|revok|veto',base.get('reason',''),re.I))

def route_state(ss,q,base):
    if base['answer'] is not None:return 'emitted'
    if any(t.get('roots') for t in base.get('trace',[])):return 'previous-authority'
    if not blocked(base):return 'no-proof-open'
    if base['reason']=='conflict or no support' and not any(base.get(k) for k in ('evidence_trace','composition_trace','transformation','referential_hypotheses')):
        tl,why=core.semantic(ss,q)
        if why=='role' and not any(tl):return 'ambiguous-code-no-literal-proof'
    return 'protected'

YEAR_QUESTION=re.compile(r'^(?:in (?:what|which) year|(?:what|which) year)\b',re.I)
YEAR_INTERVAL=re.compile(r'(?<!\d)\d{4}\s*(?:[–—-]|to|and|or|/)\s*\d{2,4}(?!\d)',re.I)
TEMPORAL_REQUEST=re.compile(r'^(?:when|in (?:what|which) year|(?:what|which) year)\b',re.I)
DEICTIC_CORRECTION=re.compile(r'(?:(?:that|this|the) date (?:was|is) (?:wrong|incorrect|false)|(?:the )?(?:actual|correct) date (?:was|is) '+temporal.DATE+r')',re.I)
PRONOUN_NEG=re.compile(r'(?:it|they|he|she) (?:was|were|did) not (?P<pred>[A-Za-z-]+)(?: by (?P<actor>[^;,.!?]+))?',re.I)
def correction_hazards(ss,q,base):
    bd=parent.E.bounds(ss,q)
    if not bd or not TEMPORAL_REQUEST.match(bd[1]) or base['citation'] is None:return []
    scope,question,h=bd;c=base['citation'];value=base['answer']
    if not 0<=c<h or not re.search(r'\b\d{4}\b',value):return []
    plans=temporal.qplans(question)
    found=[]
    # Examine only same-owner explicit local correction or immediately
    # adjacent correction. An opaque referent is not assumed equivalent;
    # output is withheld until identity can be resolved. No revised value.
    for i in range(c,min(h,c+2)):
        g=parent.E.graph(ss[i],i)
        if g['malformed']:continue
        for claim in g['claims']:
            if claim['owner']!=scope or claim['kind']!='plain':continue
            a,b=claim['start'],claim['end'];text=ss[i][a:b]
            cuts=list(HARD.finditer(text));spans=[(0,cuts[0].start())]+[(m.end(),cuts[k+1].start() if k+1<len(cuts) else len(text)) for k,m in enumerate(cuts)] if cuts else [(0,len(text))]
            for lo,hi in spans:
                if i==c and (lo==0 or value not in text[:lo]):continue
                if i==c+1 and lo!=0:continue
                x=text[lo:hi].strip()
                if DEICTIC_CORRECTION.fullmatch(x):
                    found.append(dict(source=i,start=a+lo,end=a+hi,text=text[lo:hi],kind='unresolved-local-date-correction',owner=scope));continue
                m=PRONOUN_NEG.fullmatch(x)
                if m and any(R.morph(p.pred,m['pred']) and (not m['actor'] or not p.actor or C.eq(p.actor,m['actor'])) for p in plans):
                    found.append(dict(source=i,start=a+lo,end=a+hi,text=text[lo:hi],kind='unresolved-pronominal-negation',owner=scope))
    return found

def output_contract(ss,q,base):
    # Singular year request cannot be satisfied by a multi-year interval.
    # Keep factual authority and original value in diagnostics; withholding
    # is not a claim that the stored PMR root has been revoked.
    bd=parent.E.bounds(ss,q)
    if bd and base['answer'] is not None:
        if YEAR_QUESTION.match(bd[1]) and YEAR_INTERVAL.search(base['answer']):
            return dict(base,answer=None,citation=None,reason='output type: nonunique year',withheld=dict(value=base['answer'],citation=base['citation'],reason='singular-year request'))
        hazards=correction_hazards(ss,q,base)
        if hazards:
            return dict(base,answer=None,citation=None,reason='output withheld: unresolved local correction',withheld=dict(value=base['answer'],citation=base['citation'],reason='unresolved evidence dependency',hazards=hazards))
    return base

def apply(root,m,ss,q,base,allow_no_literal=False):
    typed=output_contract(ss,q,base)
    if typed is not base:return typed
    state=route_state(ss,q,base)
    if state!='no-proof-open' and not (allow_no_literal and state=='ambiguous-code-no-literal-proof'):return base
    tl,tr=m.solve(ss,q)
    if not any(tl):return base
    r=core.gate(root,tl,'native atomic event proof' if tl[-1] else 'native atomic event revoked',ss,q)
    r['atomic_event_trace']=tr
    r['atomic_route_state']=state
    return output_contract(ss,q,r)

def answer(root,m,ss,q,allow_no_literal=False):
    return apply(root,m,ss,q,parent.answer(root,ss,q),allow_no_literal)

def answer_prompt(root,m,prompt,allow_no_literal=False):
    try:ss,q=core.split_prompt(prompt)
    except ValueError:return parent.answer_prompt(root,prompt)
    return answer(root,m,ss,q,allow_no_literal)
