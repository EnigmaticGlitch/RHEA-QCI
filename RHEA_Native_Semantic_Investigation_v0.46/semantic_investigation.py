"""RHEA v0.46. Scoped, source-bound proof obligations. No answer keys in inference."""
import re
from dataclasses import asdict
import semantic_hypotheses as prev
import semantic_context as core
import contextual_segmentation as seg
import recursive_semantics as grammar
import semantic_abstraction as ab
import semantic_discovery as disc
NOUN={'merge':'merger','expand':'expansion','collapse':'collapse','arrive':'arrival','resign':'resignation','open':'opening','close':'closure','depart':'departure','reopen':'reopening','begin':'beginning'}
NEG=ab.BLOCK+r'|\b(?:no|without|false|failed|cancelled|planned|proposed|rumored|reportedly|denies|retracted|supersedes|incorrect|revised)\b'
def plan(q):
    q=q.strip().rstrip('?')
    m=re.fullmatch(r'(?:in what year|what year|when) did (.+) (\w+)',q,re.I)
    if m and m[2].lower() in NOUN and all(disc.noun(s) for s in re.split(' and ',m[1],flags=re.I)):
        return ('event',m[1],NOUN[m[2].lower()])
    m=re.fullmatch(r'Who (\w+ed) (.+)',q,re.I)
    if m and disc.noun(m[2]):return ('agent',m[2],m[1])
    m=re.fullmatch(r'How many (\w+) (?:does|do|did) (.+) (?:have|contain)',q,re.I)
    if m and disc.noun(m[2]):return ('count',m[2],m[1])
    m=re.fullmatch(r'Why (was|were) (.+?) (\w+ed)',q,re.I)
    if m and disc.noun(m[2]):return ('cause',m[2],m[1]+' '+m[3])
    m=re.fullmatch(r'Where (?:is|was) the (\w+) (?:that|which) (.+) (\w+ed)',q,re.I)
    if m and disc.noun(m[2]):return ('chain',m[2],m[3]+' '+m[1])
    return None

def solve(request,visible,pool,depth=0):
    kind,subject,relation=request
    graph=[];anchors=[]
    if kind=='chain':
        verb,unit=relation.split()
        child,proofs,nodes=solve(('object',subject,verb),visible,pool,depth+1)
        graph+=nodes
        if child is None or not child['value'].casefold().endswith(' '+unit.casefold()):
            return None,[],graph+[dict(state='missing or mismatched intermediate type',depth=depth)]
        anchors=proofs+[child];subject=child['value'];kind='location';relation='located in'
    a=re.escape(subject);r=re.escape(relation)
    patterns={
        'event':rf'(?:(?:Following|After|Since) )?The {r} of {a} (?:occurred |took place )?in (\d{{4}})(?:, .+)?',
        'agent':rf'{a} (?:was|were) {r} by (.+?)(?: in \d{{4}})?',
        'count':rf'{a} (?:has|have|had|contains?|contained) ({grammar.NUM}) {r}(?:, [^,]+)?',
        'cause':rf'{a} {r} because (.+)',
        'object':rf'{a} {r} (.+)',
        'location':rf'{a} (?:is|was) (?:located|situated) in (.+)'}
    hits=[];veto=[]
    for j,p,b in visible:
        related=subject.casefold() in b.casefold()
        if re.search(NEG,b,re.I) or re.search(grammar.MODAL,b,re.I):
            if related or re.search(r'\b(?:alternative account|correction|instead|supersedes)\b',b,re.I):veto.append(j)
            continue
        m=re.fullmatch(patterns[kind],b,re.I)
        if not m:
            if related and not any(d["segment"]==j for d in anchors) and (kind in ('event','location','object','agent') or relation.casefold() in b.casefold()):veto.append(j)
            continue
        v=m[1]
        if kind in ('object','location','agent') and (not disc.noun(v) or not v[0].isupper() or re.search(r'\b(?:by|from|to|in|at|with)\b',v,re.I)):
            veto.append(j);continue
        z=ab.proof(v,b,p,j,kind,subject)
        if not z or (z.source,z.start,z.end) not in pool:veto.append(j);continue
        hits.append(asdict(z))
    ok=not veto and len({z['value'].casefold() for z in hits})==1
    graph.append(dict(depth=depth,role=kind,subject=subject,relation=relation,proofs=hits,veto=veto,state='bound' if ok else 'conflict or opaque' if veto or hits else 'missing relation'))
    return (hits[0] if ok else None),anchors,graph

def answer(root,ss,q):
    base=prev.answer(root,ss,q)
    refining=base['answer'] is not None
    if not refining and (base.get('referential_hypotheses') or any(x['roots'] for x in base.get('trace',[]))):return base
    if re.search('conflict|contradict|ambig|negative|unresolved|invalid|malformed|bound|revok',base.get('reason',''),re.I):return base
    view=prev.bounds(ss,q)
    if not view:return base
    scope,q2,h,parts=view;request=plan(q2)
    if not request:return base
    if refining:
        needs_trim=request[0]=='agent' and re.search(r' in [0-9]{4}$',base['answer'])
        alt=request[0]=='count' and any(re.search(r'\b(?:alternative account|instead)\b',seg.selected_body(p,ss,scope) or '',re.I) for p in parts)
        if not (needs_trim or alt):return base
    candidates,_=prev.generate(parts,ss,scope,q2,cap=None)
    visible=[(j,p,seg.selected_body(p,ss,scope)) for j,p in enumerate(parts)]
    history=[];timeline=[]
    for k in range(h):
        pool={(z.source,z.start,z.end) for z in [c for c in candidates if c.source<=k][:prev.CAP]}
        z,anchors,graph=solve(request,[(j,p,b) for j,p,b in visible if b and p.source<=k],pool)
        history.append(dict(step=k+1,graph=graph,proof=z,dependencies=anchors))
        if z:
            assert all(ss[p['source']][p['start']:p['end']]==p['value'] for p in anchors+[z])
            timeline.append([dict(value=z['value'],citation=z['source'],anchors=sorted({p['source'] for p in anchors}-{z['source']}),key=core.digest([scope,q2,z,anchors]))])
        else:timeline.append([])
    if refining and needs_trim and (not z or z['source']!=base['citation'] or not base['answer'].startswith(z['value']+' in ')):return base
    if not any(timeline):
        base['investigation_trace']=history
        return base
    result=core.gate(root,timeline,'investigation proof' if z else 'investigation revoked',ss,q)
    result['investigation_trace']=history
    return result

def answer_prompt(root,prompt):
    try:s,q=core.split_prompt(prompt)
    except ValueError:return prev.answer_prompt(root,prompt)
    return answer(root,s,q)

def diagnose(ss,q):
    """Shadow execution for the full horizon. No gold input."""
    v=prev.bounds(ss,q)
    if not v:return [],dict(stage='bounds')
    scope,q2,h,parts=v
    pool,total=prev.generate(parts,ss,scope,q2)
    pp=prev.plans(q2);req=plan(q2)
    visible=[(j,p,seg.selected_body(p,ss,scope)) for j,p in enumerate(parts)]
    visible=[x for x in visible if x[2]]
    z,tr,reason=prev.investigate(parts,ss,scope,q2,pool,pp)
    new,anchors,graph=solve(req,visible,{(c.source,c.start,c.end) for c in pool}) if req else (None,[],[])
    return pool,dict(scope=scope,horizon=h,generated=total,plans=len(pp),request=req,graph=graph,old_matches=tr,old_reason=reason,old_proof=asdict(z) if z else None,new_proof=new)
