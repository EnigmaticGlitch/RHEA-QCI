"""Fallback-only integration with unmodified native PMR and v0.61 runtime."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v61'))
from probe_v61 import answer as previous_answer,configure
from typed_structure_v62 import from_selected,verify_model,review_emission

def answer(ss,q,ctx,model,prompt=None,method='typed'):
    if prompt is not None:
        from semantic_investigation import core
        try:ss,q=core.split_prompt(prompt)
        except ValueError:
            _,prior,tr=previous_answer(ss,q,ctx,prompt=prompt)
            return prior,prior,dict(v62=dict(state='INVALID_PROMPT',hypotheses=[],ambiguities=[]),allowed=False)
    _,prior,tr=previous_answer(ss,q,ctx,prompt=prompt)
    return extend(ss,q,ctx,model,prior,tr,method)

def extend(ss,q,ctx,model,prior,tr,method='typed'):
    _,_,_,root,E,_,_=ctx
    from semantic_investigation import core
    review=review_emission(ss,q,prior,model,bounds=E.bounds,graph=E.graph)
    if review['state']!='NO_VETO':
        # Removing permission invokes the same native gate with empty support.
        vetoed=core.gate(root,[[]],'v62 output evidence unresolved',ss,q)
        return prior,vetoed,dict(v62=review,v61=tr.get('v61'),allowed=False,output_review=True)
    allowed=bool(prior.get('answer') is None and tr.get('allowed') and
      tr['v61'].get('state') in ('NO_REPRESENTATION','NO_ADMISSIBLE_QUERY_PLAN','INHERITED_OR_PROTECTED'))
    result,c=from_selected(root,ss,q,prior,model,bounds=E.bounds,graph=E.graph,gate=core.gate,can_enter=allowed,method=method)
    return prior,result,dict(v62=c,v61=tr.get('v61'),allowed=allowed)
