"""Read-only adapter over the frozen native v61 and v62 implementations."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
for d in ('v56','v61','v62'):sys.path.insert(0,str(P.parent/d))
from probe_v61 import configure,answer as parent_answer
from probe_v62 import extend as v62_extend
from claim_authority_v63 import compile_local,review,corrected,digest,authority_matches

def extend(ss,q,ctx,model,prior,tr,base62,trace62,method='dependency'):
    _,_,_,root,E,_,_=ctx
    from semantic_investigation import core
    from typed_structure_v62 import review_emission
    # No reinterpretation of protected malformed, nested or raw prompt bounds.
    if prior.get('answer') is not None:
        if method=='dependency':
            rev=review(ss,q,prior,model,E.bounds,E.graph,method)
        else:
            rev=review(ss,q,prior,model,E.bounds,E.graph,method)
        if rev['state']!='NO_VETO':
            if method=='dependency':
                correction=corrected(ss,q,prior,rev,root,model,E.bounds,E.graph,core.gate)
                if correction:return correction
            if base62.get('answer') is None:return base62,rev
            return core.gate(root,[[]],'v63 claim authority withdrawn',ss,q),rev
        return prior,rev
    if base62.get('answer') is not None:return base62,dict(trace62['v62'],state='INHERITED_V62_PROOF')
    if not (tr.get('allowed') and tr.get('v61',{}).get('state') in ('NO_REPRESENTATION','NO_ADMISSIBLE_QUERY_PLAN','INHERITED_OR_PROTECTED')):
        return base62,dict(state='INHERITED_OR_PROTECTED',hypotheses=[],ambiguities=[],edges=[])
    c=compile_local(ss,q,model,bounds=E.bounds,graph=E.graph,method=method)
    if c['state']!='PROOF_CANDIDATE':return base62,c
    p=c['hypotheses'][0]
    proof=dict(value=p['value'],citation=p['source'],anchors=[x for x in p['dependencies'] if x!=p['source']],
        key=digest(['v63-claim',q,p,c['edges'],[digest(s) for s in ss]]))
    out=core.gate(root,[[] for _ in range(p['source'])]+[[proof]],'v63 claim-local dependency admission',ss,q)
    if not authority_matches(out,p['value'],p['source']):return base62,dict(c,state='PMR_VETO')
    return out,c

def answer(ss,q,ctx,model,prompt=None,method='dependency'):
    if prompt is not None:
        from semantic_investigation import core
        try:ss,q=core.split_prompt(prompt)
        except ValueError:
            _,prior,tr=parent_answer(ss,q,ctx,prompt=prompt)
            return prior,prior,prior,dict(state='INVALID_PROMPT',hypotheses=[],ambiguities=[],edges=[])
    _,prior,tr=parent_answer(ss,q,ctx,prompt=prompt)
    _,base62,trace62=v62_extend(ss,q,ctx,model,prior,tr)
    out,c=extend(ss,q,ctx,model,prior,tr,base62,trace62,method)
    return prior,base62,out,c
