"""RHEA-QCI v0.66 research: pure-function caching + bounded composition.

The immutable v0.65.1 answer is executed first. Successful parent answers and
all parent states outside NO_REPRESENTATION remain immutable by construction.
"""
from __future__ import annotations
import hashlib
from probe_v651 import answer as parent_answer
from native_planner_v64 import choose
from typed_structure_v62 import digest, authority_matches
from compositional_induction_v66 import parse_candidates,verify_model

def _factual_gate(*args, **kwargs):
    from semantic_investigation import core
    return core.gate(*args, **kwargs)


def _answer(ss,q,ctx,old,model,workspace,composition_model=None,budget=4,prompt=None):
    out,d=parent_answer(ss,q,ctx,old,model,workspace,budget=budget,prompt=prompt)
    state=dict(d,compositional=False,composition_reason='PARENT_PRESERVED')
    if composition_model is None or out.get('answer') is not None:
        return out,state
    if (prompt is not None or budget<1 or d.get('parent_state')!='NO_REPRESENTATION'
        or d.get('learned') or d.get('action') not in ('PRESERVE_PARENT',)):
        return out,state
    # Exact fixed-token opportunity prefilter for THIS experimental grammar.
    # It cannot license an answer; it only avoids model parsing and hashing
    # when the requisite nominal-event envelope is absent. A different
    # model family must use a different, independently proved prefilter.
    if not isinstance(ss,(list,tuple)) or not any(
            (' of ' in text.casefold()) and
            (' took place on ' in text.casefold() or ' occurred' in text.casefold())
            for text in ss if isinstance(text,str)):
        return out,dict(state,composition_reason='NO_COMPOSITION_ENVELOPE')
    if not verify_model(composition_model):return out,state
    matches=parse_candidates(ss,q,composition_model)
    if len(matches)!=1:return out,dict(state,composition_reason='NO_UNAMBIGUOUS_GROUNDED_PROPOSITION')
    hit=matches[0];src=ss[hit['citation']]
    # Admission to investigate is not permission to emit factual content.
    support={'COMPOSE_GROUNDED_RELATION':dict(nodes=[(hit['citation'],hit['source_span'])],
                          observations=[1,1,1,1],opportunity_count=1)}
    chosen,trace=choose(ctx[3],support,q,ss,[hit['rule_id'],composition_model['model_id']])
    if (chosen!='COMPOSE_GROUNDED_RELATION' or not trace.get('plan_roots')
        or trace['plan_roots']!=trace.get('selected_roots')):
        return out,dict(state,composition_reason='NATIVE_PLANNER_VETO')
    i=hit['citation'];val=hit['value']
    if src[slice(*hit['source_span'])]!=val:
        return out,dict(state,composition_reason='SOURCE_SPAN_INVALID')
    proof=dict(value=val,citation=i,anchors=[],
        key=digest(['v66-composition',q,ss,hit,composition_model['model_id'],trace['plan_roots']]),
        compositional_dependency=dict(model_id=composition_model['model_id'],
                   learned_rule_id=hit['rule_id'],training_roots=hit['training_proofs'],
                   source_span=hit['source_span'],predicate_pair=hit['role_spans']['predicate']))
    timeline=[[] for _ in range(i+1)];timeline[i]=[proof]
    authoritative=_factual_gate(ctx[3],timeline,'native v66 grounded compositional admission',ss,q)
    if not authority_matches(authoritative,val,i):
        return out,dict(state,composition_reason='NATIVE_FACTUAL_GATE_VETO')
    roots=authoritative['trace'][-1]
    if not roots.get('local_roots') or roots['local_roots']!=roots.get('parent_roots'):
        return out,dict(state,composition_reason='ROOT_MISMATCH')
    return authoritative,dict(state,compositional=True,composition_reason='NATIVE_GROUNDED_COMPOSITION',
             compositional_rule=hit['rule_id'],compositional_roots=roots['local_roots'],
             planner_roots=trace['plan_roots'],source_span=hit['source_span'])


def answer(ss,q,ctx,old,model,workspace,composition_model=None,budget=4,prompt=None):
    from code_optimization_v66 import clear, installed
    try:
        return _answer(ss,q,ctx,old,model,workspace,composition_model,budget,prompt)
    finally:
        # Do not retain source fragments in a long-lived LRU cache.
        if installed():clear()
