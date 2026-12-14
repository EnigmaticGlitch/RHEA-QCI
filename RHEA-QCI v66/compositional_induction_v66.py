"""Experimental RHEA-QCI native contrastive nominal-event composition.

No embeddings/transformers. Learn paired nominal/finite predicate correspondences
and complete typed source/question layouts from separately labelled examples.
A learned pattern alone is never factual authority; native PMR admission is
required during fit AND during each application, and the original factual
gate must admit the exact source span and original question.
"""
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
import hashlib
import re
from typed_structure_v62 import (grounded_pattern, bind, tokens, digest,
                                 BudgetExceeded, authority_matches)
from native_meaning_graph_v58 import normal, DATE_ANY
from claim_authority_v63 import DAY_DATE
from typed_structure_v62 import BLOCK, ENTITY_BLOCK
from recursive_arguments_v64 import safe

MIN_SUPPORT_PER_LEX = 2
MAX_TRAIN = 48
MAX_NEGATIVE = 256
MAX_RULES = 8
MAX_TEXT = 1400


def _match_label(text, spans):
    for name,p in spans.items():
        if not isinstance(p,list) or len(p)!=2 or not 0<=p[0]<p[1]<=len(text):
            raise ValueError('Unbound role span: '+name)
        if text[p[0]:p[1]].strip()!=text[p[0]:p[1]]:
            raise ValueError('Non-tight source span')


def validate(e):
    if not isinstance(e,dict) or e.get('asserted') is not True:
        raise ValueError('Unlicensed training example')
    source=e['source'];q=e['question']
    sr=e['source_roles'];qr=e['question_roles']
    if set(sr)!={'predicate','patient','time'} or set(qr)!={'predicate','patient'}:
        raise ValueError('Invalid complete role set')
    if len(source)>MAX_TEXT or len(q)>500 or len(tokens(source))>100 or len(tokens(q))>100:
        raise ValueError('Training bounds')
    _match_label(source,sr);_match_label(q,qr)
    sp=grounded_pattern(source,sr);qp=grounded_pattern(q,qr)
    nom=source[slice(*sr['predicate'])].casefold()
    verb=q[slice(*qr['predicate'])].casefold()
    patient=source[slice(*sr['patient'])]
    time=source[slice(*sr['time'])]
    if (not re.fullmatch('[a-z]{4,30}',nom) or not re.fullmatch('[a-z]{4,30}',verb)
        or not DAY_DATE.fullmatch(time) or len(list(DATE_ANY.finditer(source)))!=1
        or normal(patient)!=normal(q[slice(*qr['patient'])])
        or not safe(source) or BLOCK.search(source) or '?' in source):
        raise ValueError('Nonassertive, ambiguous or non-grounded example')
    return tuple(sp),tuple(qp),nom,verb,normal(patient),time


def parse_candidates(ss,q,model):
    """Return only full, exact, scope-safe candidate propositions.
    This is deliberately conservative and does not infer untrained meanings.
    """
    if (not isinstance(ss,(list,tuple)) or not all(isinstance(x,str) for x in ss)
        or not isinstance(q,str) or len(ss)>32 or len(q)>500 or sum(map(len,ss))>15000
        or not re.match(r'^\s*When\s+was\b',q,re.I) or not q.rstrip().endswith('?')):
        return []
    if any(len(s)>MAX_TEXT or not safe(s) or BLOCK.search(s) or ('"' in s or "'" in s)
           or len(list(DATE_ANY.finditer(s)))>1 for s in ss):
        return []
    result=[]
    try:
        for r in model['payload']['rules']:
            for query in bind(tuple(r['question_pattern']),q):
                qr=query['roles'];qpatient=normal(qr['patient']['text']);qverb=qr['predicate']['text'].casefold()
                for i,s in enumerate(ss):
                    if len(list(DATE_ANY.finditer(s)))!=1:continue
                    for source in bind(tuple(r['source_pattern']),s):
                        sr=source['roles'];nom=sr['predicate']['text'].casefold()
                        if r['pairs'].get(nom)!=qverb or normal(sr['patient']['text'])!=qpatient:
                            continue
                        time=sr['time']['text'];start,end=sr['time']['span']
                        if (not DAY_DATE.fullmatch(time) or s[start:end]!=time):continue
                        result.append(dict(citation=i,value=time,source_span=[start,end],
                                           role_spans={key:v['span'] for key,v in sr.items()},
                                           query_spans={key:v['span'] for key,v in qr.items()},
                                           rule_id=r['id'],source_hash=hashlib.sha256(s.encode()).hexdigest(),
                                           model_id=model['model_id'],training_proofs=r['roots']))
    except (BudgetExceeded,ValueError,KeyError,TypeError):
        return []
    # No ambiguity permitted. Semantically distinct interpretations cannot
    # win merely because the first rule happened to enumerate them.
    keys={(x['citation'],x['source_span'][0],x['source_span'][1],x['rule_id']) for x in result}
    if len(keys)!=1:return []
    # Duplicate equivalent binder partitions must not change authority.
    return [min(result,key=lambda x:digest(x))] if result else []


def fit(root, examples, negatives, gate):
    if not 2<=len(examples)<=MAX_TRAIN or len(negatives)>MAX_NEGATIVE:
        raise ValueError('Training/contrast bounds')
    if len({e.get('id') for e in examples})!=len(examples):raise ValueError('Duplicate training IDs')
    groups=defaultdict(list)
    for e in examples:
        sp,qp,nom,verb,patient,time=validate(e)
        groups[(sp,qp)].append((e,nom,verb,patient,time))
    if len(groups)>MAX_RULES:raise ValueError('Too many layouts')
    rules=[]
    for (sp,qp),rows in sorted(groups.items()):
        pairs=defaultdict(list)
        for e,nom,verb,patient,dt in rows:pairs[nom].append((e,verb,patient,dt))
        if len(pairs)<2:continue
        mapped={}
        for nom,items in pairs.items():
            if (len(items)<MIN_SUPPORT_PER_LEX or len({x[1] for x in items})!=1
                or len({x[2] for x in items})<2 or len({x[3] for x in items})<2):
                raise ValueError('Insufficient independent predicate/entity/time variation: '+nom)
            mapped[nom]=items[0][1]
        if len(set(mapped.values()))!=len(mapped):raise ValueError('Collision in learned predicates')
        evidence=[x[0] for x in rows]
        rule=dict(id=digest([sp,qp,sorted(mapped.items())]),source_pattern=list(sp),
                  question_pattern=list(qp),pairs=dict(sorted(mapped.items())),
                  supports=[e['id'] for e in evidence],support_hashes=[digest(e) for e in evidence],
                  source_hashes=[hashlib.sha256(e['source'].encode()).hexdigest() for e in evidence],
                  independent_examples=len(evidence),type='nominal-event-composition')
        temp_model=dict(model_id='fitting',payload=dict(rules=[rule]))
        # Contrast check is deliberately before RHEA gate admission.
        for neg in negatives:
            if parse_candidates(neg['sentences'],neg['question'],temp_model):
                raise ValueError('Negative contrast would be answered: '+neg['id'])
        proof=dict(value=rule['id'],citation=0,anchors=list(range(1,len(evidence))),
                   key=digest(['rhea-v66-native-grounded-pattern',rule]))
        out=gate(root,[[proof]],'native v66 grounded compositional rule admission',
                 [e['source'] for e in evidence], 'Induce RHEA native composition '+rule['id'])
        if not authority_matches(out,rule['id'],0):
            raise ValueError('Inherited native PMR rejected learned rule')
        rule['roots']=out['trace'][-1]['local_roots']
        rules.append(rule)
    if not rules:raise ValueError('No independently grounded rules')
    payload=dict(version='0.66-experimental',method='supervised contrast-constrained native composition',
        rules=rules,training_digest=digest(examples),negative_digest=digest(negatives),
        training_examples=examples,negative_examples=negatives,
        interpretation='Explicit labeled examples, not autonomous unrestricted semantic learning')
    return dict(model_id=digest(payload),payload=payload)


def verify_model(model):
    if model['model_id']!=digest(model['payload']):raise ValueError('Model hash mismatch')
    rules=model['payload']['rules'];ex=model['payload']['training_examples']
    neg=model['payload']['negative_examples']
    if model['payload']['training_digest']!=digest(ex) or model['payload']['negative_digest']!=digest(neg):
        raise ValueError('Changed training/contrast data')
    if not rules or len(rules)>MAX_RULES or len(ex)>MAX_TRAIN or len(neg)>MAX_NEGATIVE:
        raise ValueError('Model resource bounds')
    byid={e['id']:e for e in ex}
    for r in rules:
        if not r.get('roots') or r['id']!=digest([tuple(r['source_pattern']),tuple(r['question_pattern']),sorted(r['pairs'].items())]):
            raise ValueError('Learned identity/roots mismatch')
        if len(r['supports'])!=len(r['support_hashes']) or len(r['supports'])!=r['independent_examples']:
            raise ValueError('Incorrect support cardinality')
        for k,h,sh in zip(r['supports'],r['support_hashes'],r['source_hashes']):
            if digest(byid[k])!=h or hashlib.sha256(byid[k]['source'].encode()).hexdigest()!=sh:
                raise ValueError('Evidence changed')
            sp,qp,nom,verb,*_=validate(byid[k])
            if sp!=tuple(r['source_pattern']) or qp!=tuple(r['question_pattern']) or r['pairs'].get(nom)!=verb:
                raise ValueError('Pattern no longer backed by evidence')
    return True
