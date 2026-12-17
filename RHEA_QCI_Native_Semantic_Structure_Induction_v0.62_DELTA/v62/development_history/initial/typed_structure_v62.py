"""Native RHEA-QCI multi-role construction induction, experimental v0.62.

Grounded role spans are supervision, not discovered labels. Layouts are learned
from examples; source/question parsing operators are not enumerated here.
Rule and answer admission use the unchanged inherited RHEA PMR gate.
"""
from __future__ import annotations
from collections import defaultdict
import hashlib,json,re
from native_meaning_graph_v58 import (DATE,DATE_ANY,YEAR,CORRECTION,DISPUTE,
 TEMP_REL,UNSAFE,NEG,normal,morphset,nominal,finite_form)

VERSION='0.62'
TOKEN=re.compile(r"\w+(?:[-'’]\w+)*|[^\w\s]",re.UNICODE)
ROLES=frozenset(('actor','predicate','patient','time'))
ENTITY_ROLES=('actor','patient')
MAX_TOKENS=100
MAX_SEARCH=20000
MAX_MATCHES=128
MAX_PROPOSITIONS=128
BLOCK=re.compile(r'\b(?:not|never|no|neither|nor|denied|retracted|incorrect|wrong|'
 'purported|alleged|estimated|approximately|circa|about|attempted|scheduled|'
 'cancelled|canceled|failed|prevented|reportedly|reported|claimed|said|'
 'supposed|intended|planned|proposed|possibly|perhaps|could|would|should|'
 'might|unless|if|whether|before|after|until|since)\b',re.I)
ENTITY_BLOCK=re.compile(r'\b(?:and|or|but|because|while|whereas|when|then|'
 'did|does|was|were|is|are|has|had|have|will|can|who|which|that|it|they|'
 'he|she|them|his|her|its|their)\b',re.I)

def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()

def digest(x):return hashlib.sha256(canonical(x)).hexdigest()

def tokens(text):
    out=[(m.group().casefold(),m.start(),m.end()) for m in TOKEN.finditer(text)]
    while out and out[-1][0] in ('.','?','!'):out.pop()
    return out

def literal(text):return tuple(t[0] for t in tokens(text))

def _slot_valid(role,text):
    if role=='time':return re.fullmatch(DATE,text,re.I) is not None
    if role=='predicate':
        return re.fullmatch(r'[A-Za-z][A-Za-z-]{2,35}',text) is not None and not BLOCK.search(text)
    return (nominal(text) and not ENTITY_BLOCK.search(text) and not BLOCK.search(text)
            and not any(c in text for c in ',;:()[]{}"“”?!') and len(tokens(text))<=16)

def grounded_pattern(text,roles):
    """Validate exact labeled boundaries, then retain every unlabelled token."""
    if not isinstance(text,str) or not roles or set(roles)-ROLES:raise ValueError('roles/type')
    ts=tokens(text)
    if not 1<=len(ts)<=MAX_TOKENS:raise ValueError('token bounds')
    spans=[]
    for role,span in roles.items():
        if not isinstance(span,list) or len(span)!=2 or any(type(n)!=int for n in span):raise ValueError('span type')
        a,b=span
        if not 0<=a<b<=len(text):raise ValueError('span bounds')
        if not _slot_valid(role,text[a:b]):raise ValueError('slot type '+role)
        starts=[i for i,t in enumerate(ts) if t[1]==a]
        ends=[i+1 for i,t in enumerate(ts) if t[2]==b]
        if len(starts)!=1 or len(ends)!=1:raise ValueError('span not token aligned')
        spans.append((starts[0],ends[0],role))
    spans.sort()
    if any(spans[i][1]>spans[i+1][0] for i in range(len(spans)-1)):raise ValueError('overlap')
    result=[];i=0
    for a,b,role in spans:
        result.extend(t[0] for t in ts[i:a]);result.append('$'+role);i=b
    result.extend(t[0] for t in ts[i:])
    return result

def validate_example(e):
    if e.get('asserted') is not True or e.get('scope')!='plain' or e.get('projection')!='time':
        raise ValueError('unlicensed grounding')
    sr,qr=e['source_roles'],e['question_roles']
    if not {'predicate','time'}<=set(sr) or 'predicate' not in qr or 'time' in qr:raise ValueError('missing role')
    if not set(qr)<=set(sr) or not set(qr)&set(ENTITY_ROLES):raise ValueError('unbound role')
    if any(f.search(e['source']) for f in (BLOCK,CORRECTION,DISPUTE,TEMP_REL,UNSAFE,NEG)):
        raise ValueError('nonasserted training source')
    sp=grounded_pattern(e['source'],sr);qp=grounded_pattern(e['question'],qr)
    sv=e['source'][slice(*sr['predicate'])];qv=e['question'][slice(*qr['predicate'])]
    if not morphset(sv)&morphset(qv):raise ValueError('unlicensed predicate equivalence')
    for role in set(qr)&set(ENTITY_ROLES):
        if normal(e['source'][slice(*sr[role])])!=normal(e['question'][slice(*qr[role])]):
            raise ValueError('role identity mismatch')
    return sp,qp

def authority_matches(result,value,citation):
    trace=result.get('trace') or []
    return bool(result.get('answer')==value and result.get('citation')==citation and trace
        and trace[-1].get('local_roots') and trace[-1].get('local_roots')==trace[-1].get('parent_roots'))

def fit(root,examples,gate,predecessor=None):
    """Typed anti-unification + native rule admission; immutable model payload."""
    groups=defaultdict(dict);reject=[];seen=set()
    for e in examples:
        try:
            if e['id'] in seen:raise ValueError('duplicate training id')
            seen.add(e['id']);sp,qp=validate_example(e)
            h=digest(e);key=digest([sp,qp,e['projection']])
            groups[key].setdefault(digest(e['source']),dict(example=e,hash=h,sp=sp,qp=qp))
        except (ValueError,KeyError,TypeError) as exc:
            reject.append(dict(id=e.get('id'),reason=str(exc)))
    rules=[]
    for rid,group in sorted(groups.items()):
        rows=sorted(group.values(),key=lambda x:x['example']['id'])
        examples0=[r['example'] for r in rows]
        role_diversity={role:len({normal(e['source'][slice(*e['source_roles'][role])]) for e in examples0})
            for role in examples0[0]['source_roles']}
        # Repetition cannot authorize a generic schema. Multiple role values,
        # predicates, and dates must ground the same complete layout.
        if len(rows)<2 or any(v<2 for v in role_diversity.values()):
            reject.append(dict(id=rid,reason='insufficient independent role variation'));continue
        r=dict(id=rid,source_pattern=rows[0]['sp'],question_pattern=rows[0]['qp'],projection='time',
            support_ids=[e['id'] for e in examples0],support_hashes=[x['hash'] for x in rows],
            source_hashes=[digest(e['source']) for e in examples0],role_diversity=role_diversity)
        src=[e['source'] for e in examples0]
        proof=dict(value=rid,citation=0,anchors=list(range(1,len(src))),key=digest(['v62-rule',r]))
        out=gate(root,[[proof]],'native typed construction admission',src,'Induce typed construction '+rid)
        if not authority_matches(out,rid,0):
            reject.append(dict(id=rid,reason='PMR admission veto'));continue
        r['admission_roots']=out['trace'][-1]['local_roots'];r['admission_parent_roots']=out['trace'][-1]['parent_roots']
        r['admission_native']=out.get('native');rules.append(r)
    payload=dict(version=VERSION,method='grounded-multi-role-layout-induction',predecessor=predecessor,
        training_hash=digest(examples),training_examples=len(examples),rules=rules,rejected=reject,
        exact_memory=examples,supervision='Explicit researcher-authored role spans on constructed sources; no autonomous semantic labels')
    return dict(payload=payload,model_id=digest(payload))

def verify_model(model,examples=None):
    if model['model_id']!=digest(model['payload']):raise ValueError('model digest mismatch')
    p=model['payload'];memory=p['exact_memory']
    if p['training_hash']!=digest(memory):raise ValueError('grounding digest mismatch')
    if examples is not None and p['training_hash']!=digest(examples):raise ValueError('training mismatch')
    byid={e['id']:e for e in memory}
    if len(byid)!=len(memory):raise ValueError('duplicate IDs')
    for r in p['rules']:
        if not r.get('admission_roots') or r['admission_roots']!=r['admission_parent_roots']:raise ValueError('unadmitted rule')
        for i,h in zip(r['support_ids'],r['support_hashes']):
            e=byid[i];sp,qp=validate_example(e)
            if digest(e)!=h or sp!=r['source_pattern'] or qp!=r['question_pattern']:raise ValueError('rule grounding drift')
        if len(r['support_ids'])!=len(r['support_hashes']):raise ValueError('support mismatch')
    return True

class BudgetExceeded(ValueError):pass

def bind(pattern,text,partial=False):
    """Enumerate bounded token partitions. Never accept a truncated search."""
    ts=tokens(text);n=len(ts)
    if not 1<=n<=MAX_TOKENS:return []
    found=[];steps=0
    def walk(k,i,slots,start):
        nonlocal steps
        steps+=1
        if steps>MAX_SEARCH or len(found)>MAX_MATCHES:raise BudgetExceeded('binding budget')
        if k==len(pattern):
            if i==n or partial:
                found.append(dict(roles=slots,span=[ts[start][1],ts[i-1][2]]))
            return
        if i>=n:return
        atom=pattern[k]
        if not atom.startswith('$'):
            if ts[i][0]==atom:walk(k+1,i+1,slots,start)
            return
        role=atom[1:];cap=1 if role=='predicate' else 6 if role=='time' else 16
        for j in range(i+1,min(n,i+cap)+1):
            if n-j<len(pattern)-k-1:break
            a,b=ts[i][1],ts[j-1][2];value=text[a:b]
            if not _slot_valid(role,value):continue
            if role in slots:raise ValueError('repeated slot')
            walk(k+1,j,dict(slots,**{role:dict(text=value,span=[a,b])}),start)
    for start in range(n if partial else 1):walk(0,start,{},start)
    return found

def _aligned(src,query,method):
    if not morphset(src['predicate']['text'])&morphset(query['predicate']['text']):return False
    if method=='untyped':
        # Comparator deliberately preserves entity membership, not role order.
        need={normal(query[r]['text']) for r in ENTITY_ROLES if r in query}
        have={normal(src[r]['text']) for r in ENTITY_ROLES if r in src}
        return need<=have
    return all(r in src and normal(src[r]['text'])==normal(query[r]['text']) for r in ENTITY_ROLES if r in query)

def _year(query,date,span):
    if re.match(r'^(?:in (?:what|which) year|(?:what|which) year)\b',query,re.I):
        ys=list(re.finditer(YEAR,date))
        if len(ys)!=1:return None
        y=ys[0];return y.group(),[span[0]+y.start(),span[0]+y.end()]
    return date,span

def compile_hypotheses(ss,q,model,*,bounds,graph,method='typed'):
    empty=dict(hypotheses=[],ambiguities=[],unmatched=[])
    bd=bounds(ss,q)
    if bd is None:return dict(empty,state='INVALID_BOUNDS')
    scope,q,h=bd
    if len(q)>3000 or h>256 or sum(map(len,ss[:h]))>24000:return dict(empty,state='INVALID_BOUNDS')
    # Unknown corrections are a veto; a positive rule never erases context.
    if any(f.search(s) for s in ss[:h] for f in (BLOCK,CORRECTION,DISPUTE,TEMP_REL,UNSAFE,NEG)):
        return dict(empty,state='AUTHORITY_UNRESOLVED')
    if method not in ('exact','untyped','typed','partial'):raise ValueError('method')
    rules=model['payload']['rules'];matches=[];unmatched=[];query_count=0
    try:
        for r in rules:
            qs=bind(r['question_pattern'],q)
            if not qs:continue
            query_count+=len(qs)
            for i,s in enumerate(ss[:h]):
                g=graph(s,i)
                if g.get('malformed'):return dict(empty,state='MALFORMED_SCOPE')
                for c in g.get('claims',[]):
                    if c.get('owner')!=scope or c.get('kind')!='plain':continue
                    a,b=c['start'],c['end'];body=s[a:b]
                    # Current extension licenses one complete event per claim.
                    if len(list(DATE_ANY.finditer(body)))!=1:continue
                    if method=='exact' and not any(literal(e['source'])==literal(body) and literal(e['question'])==literal(q)
                        for e in model['payload']['exact_memory'] if e['id'] in r['support_ids']):continue
                    ps=bind(r['source_pattern'],body,partial=method=='partial')
                    for p in ps:
                        sr=p['roles']
                        if not finite_form(sr['predicate']['text']):continue
                        for z in qs:
                            qr=z['roles']
                            if not _aligned(sr,qr,method):continue
                            date=sr['time'];span=[a+x for x in date['span']]
                            projection=_year(q,date['text'],span)
                            if projection is None:continue
                            value,vspan=projection
                            roles={role:dict(text=v['text'],span=[a+x for x in v['span']]) for role,v in sr.items()}
                            hit=dict(source=i,claim=[a,b],roles=roles,query_roles=qr,value=value,value_span=vspan,
                                scope=list(scope),rule_id=r['id'],model_id=model['model_id'],source_hash=digest(s),
                                dependencies=[i],match_span=[a+x for x in p['span']])
                            assert s[slice(*vspan)]==value
                            matches.append(hit)
                            if len(matches)>MAX_PROPOSITIONS:raise BudgetExceeded('proposition budget')
    except BudgetExceeded as exc:return dict(empty,state='SEARCH_EXHAUSTED',detail=str(exc))
    if not query_count:return dict(empty,state='NO_QUERY_LAYOUT')
    if not matches:return dict(empty,state='NO_REPRESENTATION')
    unique={}
    for p in matches:
        # Full event roles, source and exact time witness matter, not just date.
        key=digest([p['source'],p['value_span'],{k:normal(v['text']) for k,v in p['roles'].items()}])
        unique.setdefault(key,p)
    hits=list(unique.values())
    if len(hits)>1:
        return dict(state='COMPETING_PROPOSITIONS',hypotheses=hits,ambiguities=[dict(kind='unresolved-event-bindings',labels=list(unique))],unmatched=unmatched)
    return dict(state='PROOF_CANDIDATE',hypotheses=hits,ambiguities=[],unmatched=unmatched)

def from_selected(root,ss,q,selected,model,*,bounds,graph,gate,can_enter,method='typed'):
    if selected.get('answer') is not None or not can_enter:
        return selected,dict(state='INHERITED_OR_PROTECTED',hypotheses=[],ambiguities=[])
    c=compile_hypotheses(ss,q,model,bounds=bounds,graph=graph,method=method)
    if c['state']!='PROOF_CANDIDATE':return selected,c
    p=c['hypotheses'][0]
    proof=dict(value=p['value'],citation=p['source'],anchors=[i for i in p['dependencies'] if i!=p['source']],
        key=digest(['v62-proposition',q,p]))
    tl=[[] for _ in range(p['source'])]+[[proof]]
    out=gate(root,tl,'native grounded multi-role induction',ss,q)
    c['pmr_returned']=dict(answer=out.get('answer'),citation=out.get('citation'))
    if not authority_matches(out,p['value'],p['source']):
        c['state']='PMR_VETO';return selected,c
    return out,c
