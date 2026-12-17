"""Claim-local authority experiment, using authenticated v62 layouts and native PMR.
Offsets always index original source strings. No external parser or semantic model.
"""
from __future__ import annotations
import re
from collections import defaultdict
from typed_structure_v62 import (bind, digest, _aligned, _year, _clearly_distinct, tokens,
    BLOCK, CORRECTION, DISPUTE, TEMP_REL, UNSAFE, NEG, DATE, DATE_ANY, YEAR, normal,
    morphset, finite_form, BudgetExceeded, authority_matches, ENTITY_ROLES, review_emission)
FLAGS=(BLOCK,CORRECTION,DISPUTE,TEMP_REL,UNSAFE,NEG)
GLOBAL=re.compile(r'\b(?:all (?:of the )?(?:dates|years|statements|claims) (?:in (?:the )?(?:preceding|prior|above|previous) (?:passage|text|account|paragraph|statements) )?(?:were|are) (?:wrong|incorrect|invalid|withdrawn|retracted)|(?:the )?(?:preceding|prior|above|previous) (?:passage|account|text) (?:was|is) (?:fictional|fiction|withdrawn|retracted|incorrect))\b',re.I)
FORCE=re.compile(r'\b(?:rehearsal|fictional|hypothetical|counterfactual)\s+(?:script|play|scenario|story|example)|\b(?:script|scenario)\s+contains\s*:|\b(?:statement|assertion|sentence)\s+is\s+(?:fictional|fiction|hypothetical)',re.I)
DEICTIC=re.compile(r'^\s*(?:it|this|that|they|these|those|the (?:date|event|year|claim|statement|assertion|preceding|prior|previous|above))\b',re.I)
CORRECT_NOMINAL=re.compile(rf'^\s*(?:the )?(?P<action>[a-z-]+) (?:date|year) of (?P<entity>[^,;:?!]+?) (?:was|is) corrected from (?P<old>{DATE}) to (?P<new>{DATE})[.\s]*$',re.I)
DAY_DATE=re.compile(r'^(?:[A-Za-z]+\s+\d{1,2},?\s+\d{4}|\d{1,2}\s+[A-Za-z]+\s+\d{4})$',re.I)
READ=re.compile(rf'^\s*read (?P<old>{DATE}) as (?P<new>{DATE})[.\s]*$',re.I)
# Explicit independent conjunction boundaries only. A bare "and" is not a split.
DELIMITER=re.compile(r';\s*(?:(?:but|and|yet)\s+)?|,\s+(?:but|and|yet|whereas)\s+',re.I)
REVOCATION=re.compile(r'\b(?:wrong|incorrect|invalid|withdrawn|retracted|fiction|fictional|invented|counterfactual|rehearsal|typographical error|never occurred|merely|corrected|correction)\b',re.I)

def query_form(q):
    return re.sub(r'^(?:on (?:what|which) date|in (?:what|which) year|(?:what|which) year)\b','When',q,flags=re.I)

def distinct_entity(entity,other):
    a,b=normal(entity),normal(other)
    return bool(a and b and a!=b and (' '+a+' ') not in (' '+b+' ') and (' '+b+' ') not in (' '+a+' '))

def has_entity(body,entity):
    a=normal(entity)
    return bool(a and ' '+a+' ' in ' '+normal(body)+' ')

def forms(q,model):
    result={}
    for r in model['payload']['rules']:
        for z in bind(r['question_pattern'],query_form(q)):
            result.setdefault(digest(z['roles']), (z['roles'],r['id']))
    return list(result.values())

def parse_node(node,patterns):
    body=node['body']
    if (len(body)>3000 or '?' in body or FORCE.search(body) or any(f.search(body) for f in FLAGS)
        or len(list(DATE_ANY.finditer(body)))!=1):return []
    matches={}
    for pat,rid in patterns.items():
        for z in bind(pat,body):
            roles=z['roles']
            if not finite_form(roles['predicate']['text']):continue
            # Never let a temporal adjunct hide another temporal expression.
            rs={k:dict(text=v['text'],span=[node['span'][0]+a for a in v['span']]) for k,v in roles.items()}
            matches.setdefault(digest(rs),(rs,rid))
    return list(matches.values())

def node_list(ss,scope,h,graph,method):
    nodes=[];opaque=[]
    for i,s in enumerate(ss[:h]):
        g=graph(s,i)
        if g.get('malformed'):raise ValueError('malformed scope')
        opaque.extend(dict(source=i,span=[o['start'],o['end']]) for o in g.get('opaque',[]) if tuple(o.get('owner',()))==tuple(scope))
        for c in g.get('claims',[]):
            if tuple(c.get('owner',()))!=tuple(scope) or c.get('kind')!='plain':continue
            a,b=c['start'],c['end'];body=s[a:b]
            sections=[(a,b)]
            # A quote, parenthesis, conditional or report envelope can govern
            # both halves; never split it. Full source ownership remains.
            if method=='dependency' and not any(x in body for x in '()"“”[]{}:') and not re.match(r'\s*(?:if|unless|although|according to|suppose|imagine)\b',body,re.I) and not FORCE.search(body):
                ds=list(DELIMITER.finditer(body))
                if ds and len(ds)<=4:
                    starts=[a]+[a+d.end() for d in ds];ends=[a+d.start() for d in ds]+[b]
                    if all(x<y for x,y in zip(starts,ends)):sections=list(zip(starts,ends))
            for x,y in sections:
                while x<y and s[x].isspace():x+=1
                while y>x and s[y-1].isspace():y-=1
                nodes.append(dict(source=i,span=[x,y],body=s[x:y],scope=list(scope),whole=[a,b],split=len(sections)>1))
    return nodes,opaque

def relation(node,hit,parsed):
    """Conservative negative/relevance edges. Date coincidence alone is not identity."""
    body=node['body'];qr=hit['query_roles'];sr=hit['roles']
    if GLOBAL.search(body):return 'global-withdrawal'
    fictional=re.fullmatch(r'(.+?) in a fictional (?:story|play|scenario)[.\s]*',body,re.I)
    if fictional and CORRECT_NOMINAL.fullmatch(fictional[1]):return 'nonactual-correction-envelope'
    m=CORRECT_NOMINAL.fullmatch(body)
    if m:
        entities=[v['text'] for k,v in qr.items() if k in ENTITY_ROLES]
        if entities and all(distinct_entity(m['entity'],x) for x in entities):return 'different-explicit-owner'
        if len(entities)==1 and normal(m['entity'])==normal(entities[0]) and nominal_forms(m['action']) and not nominal_forms(m['action'])&morphset(sr['predicate']['text']):return 'different-explicit-predicate'
        return 'targeted-correction-unresolved'
    if READ.fullmatch(body):return 'date-revision'
    if DEICTIC.search(body):return 'unresolved-anaphora'
    entities=[v['text'] for k,v in qr.items() if k in ENTITY_ROLES]
    mentions=any(has_entity(body,x) for x in entities)
    action=any(morphset(t[0])&morphset(sr['predicate']['text']) for t in tokens(body))
    if parsed and all(_clearly_distinct(p,qr) for p,_ in parsed):
        return 'distinct-typed-proposition'
    if mentions and (action or DATE_ANY.search(body) or REVOCATION.search(body)):
        return 'related-unresolved'
    if REVOCATION.search(body) and (hit['value'].casefold() in body.casefold() or not DATE_ANY.search(body)):
        return 'unbound-revocation'
    if node['source']==hit['source'] and node['split']:
        # Only explicit independent adjacent clauses can be complementary.
        # An unparsed dependent tail may modify the selected clause.
        if parsed or (not mentions and re.match(r'^(?:the|a|an)\s+[^,;]{1,100}\s+(?:was|were|did|had|has|have|is|are)\b',body,re.I) and DATE_ANY.search(body)):
            return 'separate-explicit-clause'
        return 'unresolved-sibling'
    # Exact date-only overlap remains cautionary unless typed distinction.
    if hit['value'].casefold() in body.casefold():return 'unbound-date-overlap'
    return 'no-identified-dependency'

SAFE_EDGES=frozenset(('distinct-typed-proposition','different-explicit-owner','separate-explicit-clause','no-identified-dependency','different-explicit-predicate','nonactual-correction-envelope'))
def compile_local(ss,q,model,*,bounds,graph,method='dependency'):
    result=dict(state='NO_REPRESENTATION',hypotheses=[],edges=[],ambiguities=[])
    bd=bounds(ss,q)
    if bd is None:return dict(result,state='INVALID_BOUNDS')
    scope,query,h=bd
    if scope or h>256 or sum(map(len,ss[:h]))>24000 or len(query)>3000:return dict(result,state='UNSUPPORTED_SCOPE')
    try:
        qs=forms(query,model)
        if not qs:return dict(result,state='NO_QUERY_LAYOUT')
        nodes,opaque=node_list(ss,scope,h,graph,method)
        if opaque:return dict(result,state='OPAQUE_SCOPE',ambiguities=opaque)
        patterns={tuple(r['source_pattern']):r['id'] for r in model['payload']['rules']}
        hits=[];parsed=[]
        for i,node in enumerate(nodes):
            claims=parse_node(node,patterns);parsed.append(claims)
            for sr,rid in claims:
                for qr,qid in qs:
                    if not _aligned(sr,qr,'typed'):continue
                    # A malformed/conditional leading sibling cannot license a
                    # clause split. No detached second clause from such a source.
                    if node['split'] and any(f.search(ss[node['source']][node['whole'][0]:node['span'][0]]) for f in FLAGS):continue
                    value,vspan=_year(query,sr['time']['text'],sr['time']['span'])
                    if re.match(r'^on (?:what|which) date\b',query,re.I) and not DAY_DATE.fullmatch(value):continue
                    hit=dict(source=node['source'],claim=node['span'],node=i,roles=sr,query_roles=qr,value=value,value_span=vspan,scope=list(scope),rule_id=rid,query_rule_id=qid,model_id=model['model_id'],source_hash=digest(ss[node['source']]),dependencies=[node['source']])
                    if ss[hit['source']][slice(*vspan)]!=value:raise ValueError('span mismatch')
                    hits.append(hit)
                    if len(hits)>128:raise BudgetExceeded('claim budget')
        if not hits:return result
        # Reconcile full proposition occurrences, not merely equal dates.
        unique={}
        for x in hits:
            key=digest({k:(sorted(morphset(v['text'])) if k=='predicate' else normal(v['text'])) for k,v in x['roles'].items()})
            unique.setdefault(key,[]).append(x)
        if len(unique)!=1:return dict(result,state='COMPETING_PROPOSITIONS',hypotheses=hits)
        group=next(iter(unique.values()));hit=min(group,key=lambda x:(x['source'],x['value_span']))
        covered={x['node'] for x in group};deps={x['source'] for x in group};edges=[];bad=[]
        for i,node in enumerate(nodes):
            if i in covered:continue
            edge=relation(node,hit,parsed[i])
            item=dict(source=node['source'],span=node['span'],kind=edge,claim=hit['claim'],target_source=hit['source'])
            edges.append(item)
            if edge not in SAFE_EDGES:bad.append(item)
        hit=dict(hit,dependencies=sorted(deps))
        return dict(result,state='UNRESOLVED_CONTEXT' if bad else 'PROOF_CANDIDATE',hypotheses=[hit],edges=edges,ambiguities=bad)
    except (BudgetExceeded,ValueError,TypeError) as exc:return dict(result,state='BOUNDED_FAILURE',ambiguities=[str(exc)])

def review(ss,q,prior,model,bounds,graph,method):
    """Keep v62 safeguards except a proven distinct-owner correction edge."""
    old=review_emission(ss,q,prior,model,bounds=bounds,graph=graph)
    bd=bounds(ss,q)
    if bd is None or prior.get('answer') is None or not isinstance(prior.get('citation'),int):return old
    scope,query,h=bd;cite=prior['citation'];value=prior['answer']
    if scope or cite>=h or not re.fullmatch(DATE,str(value),re.I):return old
    if re.match(r'^on (?:what|which) date\b',query,re.I) and not DAY_DATE.fullmatch(value):
        return dict(state='INSUFFICIENT_DATE_PRECISION',hypotheses=[],ambiguities=[dict(source=cite,kind='missing-day-month')])
    for i,s in enumerate(ss[:h]):
        g=graph(s,i)
        for c in g.get('claims',[]):
            if c.get('owner') or c.get('kind')!='plain':continue
            body=s[c['start']:c['end']]
            if i>=cite and GLOBAL.search(body):
                return dict(state='GLOBAL_WITHDRAWAL',hypotheses=[],ambiguities=[dict(source=i,span=[c['start'],c['end']])])
    if old['state']=='NO_VETO':return old
    if method not in ('local','dependency') or old['state']!='UNRESOLVED_CONTEXT':return old
    # A previous typed review blocked the witness. Only remove that veto if
    # complete independent binding now identifies all other nodes as distinct.
    new=compile_local(ss,q,model,bounds=bounds,graph=graph,method=method)
    if new['state']=='PROOF_CANDIDATE':
        hit=new['hypotheses'][0]
        if hit['value']==value and hit['source']==cite:
            return dict(state='NO_VETO',hypotheses=[hit],ambiguities=[],edges=new['edges'])
    return old

def nominal_forms(action):
    w=action.casefold()
    if not w.endswith('ing') or len(w)<5:return frozenset()
    stem=w[:-3]
    return frozenset({stem,stem+'e'}|({stem[:-1]} if len(stem)>2 and stem[-1]==stem[-2] else set()))

def corrected(ss,q,prior,root,model,bounds,graph,gate):
    """Bounded ordered correction chain with complete prior-event identity.
    Every intermediate proof is reconciled by the actual native PMR; only
    the final authorized root may become an outward answer.
    """
    bd=bounds(ss,q)
    if bd is None:return None
    scope,query,h=bd
    if scope or not 2<=h<=8 or h!=len(ss):return None
    if not re.match(r'^when\b',query,re.I):return None
    first=READ.fullmatch(ss[1]) or CORRECT_NOMINAL.fullmatch(ss[1])
    if first is None or len(list(DATE_ANY.finditer(ss[0])))!=1:return None
    from typed_structure_v62 import compile_hypotheses
    local=compile_hypotheses([ss[0]],query,model,bounds=bounds,graph=graph)
    if local['state']!='PROOF_CANDIDATE' or local['hypotheses'][0]['value']!=first['old']:return None
    hit=local['hypotheses'][0];value=hit['value'];seen={value}
    original=dict(value=value,citation=0,anchors=[],key=digest(['v63-initial',q,hit]))
    timeline=[[original]];edges=[];revisions=[]
    for i in range(1,h):
        m=READ.fullmatch(ss[i]);named=False
        if m is None:m=CORRECT_NOMINAL.fullmatch(ss[i]);named=True
        if m is None or m['old']!=value or m['new'] in seen:return None
        if named:
            roles=[v['text'] for k,v in hit['roles'].items() if k in ENTITY_ROLES]
            if len(roles)!=1 or normal(roles[0])!=normal(m['entity']):return None
            if not nominal_forms(m['action'])&morphset(hit['roles']['predicate']['text']):return None
        elif i==1 and prior.get('answer') is None:
            return None
        new=m['new'];seen.add(new)
        rev=dict(source=i,value=new,value_span=list(m.span('new')),kind='explicit-named-revision' if named else 'explicit-date-substitution',
            original=hit,replaces_source=i-1,replaces_value=value,dependencies=list(range(i+1)))
        revisions.append(rev);edges.append(dict(kind='replaces',source=i,target_source=i-1))
        p=dict(value=new,citation=i,anchors=list(range(i)),key=digest(['v63-revision',q,hit,revisions,ss[:i+1]]))
        timeline.append([p]);value=new
    if prior.get('answer') is not None and prior['answer'] not in seen:return None
    out=gate(root,timeline,'v63 recursive explicit revision with bound witness',ss,q)
    if authority_matches(out,value,h-1):
        return out,dict(state='PROOF_READY_REVISION',hypotheses=revisions,edges=edges,ambiguities=[],native_trace=out['trace'],native=out['native'],archives=out['archives'])
    return None
