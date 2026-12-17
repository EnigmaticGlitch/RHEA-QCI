"""RHEA-QCI v0.65 experimental evidence-scoped lexical induction.

Composition: 0.64.1 comparator -> explicit native PMR learning action ->
rephrased 0.64.1 comparator -> re-admission with original question and
separate exact source/definition dependency under unchanged native gate.
Does not introduce a transformer, fuzzy retrieval, or a new authority equation.
"""
from __future__ import annotations
import hashlib
import re
from epistemic_workspace_v65 import sha_text,digest,IntegrityError
from probe_v64 import answer as v64_answer
from native_planner_v64 import choose
from typed_structure_v62 import authority_matches,tokens
from recursive_arguments_v64 import morph,finite

DEF = re.compile(r'^For this record, "(?P<alias>[a-z]{3,24})" means "(?P<canonical>[a-z]{3,24})"\.$')
RETRACT = re.compile(r'^For this record, the definition of "(?P<alias>[a-z]{3,24})" is withdrawn\.$')
DANGEROUS = re.compile(r'\b(?:not|never|possibly|maybe|could|might|would|allegedly|hypothetical|fictional|if|unless|wrong|retracted|withdrawn)\b',re.I)
MINIMAL_Q = re.compile(r'^\s*(?:When|In what year|On what date)\b[^\n\r]{1,360}\?\s*$',re.I)
MAX_FACTS = 32


def _token(text,word):
    return re.search(r'\b'+re.escape(word)+r'\b',text,re.I) is not None

def _finite_predicate_witness(text,canonical):
    # Reuse the recovered RHEA native morphological family; this only
    # schedules a learning investigation, never admits a factual proof.
    return any(finite(w) and bool(morph(w)&morph(canonical))
               for w,_,_ in tokens(text) if w.isalpha())


def _native_permit(ctx,action,q,ss,history,observations):
    support={action:dict(nodes=[],observations=observations,opportunity_count=1)}
    selected,trace=choose(ctx[3],support,q,ss,history)
    if selected != action or not trace.get('plan_roots') or trace['plan_roots']!=trace.get('selected_roots'):
        return None
    return dict(action=action,roots=trace['plan_roots'],native=trace['candidates'][action]['native'],
                producer_count=trace.get('native_producers'),limit=trace.get('native_producer_limit'))


def ingest(ss,ctx,model,workspace):
    """Observe unambiguous explicit statements. Native PMR permits the
    action, but does not make the claimed equivalence objectively true.
    Corrections are replayed in source order; conflicts do not overwrite.
    """
    if len(ss)>MAX_FACTS or sum(map(len,ss))>15000:raise ValueError('v65 input bounds')
    defs=[];revs=[];fact_ix=[]
    for i,s in enumerate(ss):
        m=DEF.fullmatch(s)
        r=RETRACT.fullmatch(s)
        if m:defs.append((i,s,m.group('alias'),m.group('canonical')))
        elif r:revs.append((i,s,r.group('alias')))
        else:fact_ix.append(i)
    ambiguous={a for a in {x[2] for x in defs} if len({x[3] for x in defs if x[2]==a})>1}
    # A previous definition and a newly observed contrary definition form
    # an epistemic conflict across turns, even when the new verb has no
    # matching factual witness. Remember this ambiguity as sealed evidence.
    ambiguous.update(workspace.conflicted_aliases())
    for i,s,alias,canonical in defs:
        prior=workspace.current(alias)
        if prior and prior['canonical']!=canonical:
            ambiguous.add(alias)
    for alias in sorted(ambiguous-workspace.conflicted_aliases()):
        defining=[s for _,s,a,_ in defs if a==alias]
        permission=_native_permit(ctx,'OBSERVE_LEXICAL_CONFLICT',alias,ss,
                                 [sha_text(s) for s in defining],[1,1,1,1])
        if permission is None:
            raise IntegrityError('Native conflict recording rejected; fail closed')
        workspace.append(dict(kind='CONFLICT',alias=alias,
                              source_hashes=sorted(sha_text(s) for s in defining),
                              source_hash=sha_text('|'.join(defining)),
                              native_roots=permission['roots'],model_id=model['model_id']))
    facts=[ss[i] for i in fact_ix]
    fact_hashes=[sha_text(x) for x in facts]
    actions=[]
    for i,s in enumerate(ss):
        m=DEF.fullmatch(s)
        r=RETRACT.fullmatch(s)
        if r:
            alias=r['alias'];prior=workspace.current(alias)
            if prior is not None:
                permission=_native_permit(ctx,'REVOKE_LEXICAL_BINDING',s,ss,[prior['source_hash']], [1,1,1,1])
                if permission:
                    workspace.append(dict(kind='REVOKE',alias=alias,evidence=s,source_hash=sha_text(s),
                                          replaces=prior['source_hash'],native_roots=permission['roots'],model_id=model['model_id']))
                    actions.append(dict(action='REVOKE',alias=alias,native=permission))
            continue
        if not m:continue
        alias=m['alias'];canonical=m['canonical']
        if alias in ambiguous or alias==canonical:continue
        if sha_text(s) in workspace.revoked_sources(alias):continue
        # The canonical predicate must be present in bounded fact evidence.
        matching=[sha_text(f) for f in facts if _finite_predicate_witness(f,canonical) and not DANGEROUS.search(f)]
        if not matching:continue
        if any(_token(f,alias) and DANGEROUS.search(f) for f in facts):continue
        prior=workspace.current(alias)
        if prior:
            if prior['canonical']==canonical and prior['source_hash']==sha_text(s):continue
            # Different target or evidence cannot silently replace a binding.
            continue
        permission=_native_permit(ctx,'LEARN_LEXICAL_BINDING',s,ss,[sha_text(x) for x in facts], [1,1,1,1])
        if not permission:continue
        binding=dict(kind='BIND',alias=alias,canonical=canonical,definition=s,
                     source_hash=sha_text(s),evidence_index=i,source_span=[m.start('alias'),m.end('canonical')],
                     fact_hashes=sorted(set(matching)),model_id=model['model_id'],
                     native_roots=permission['roots'],scope_hash=sha_text(workspace.scope))
        workspace.append(binding)
        actions.append(dict(action='BIND',alias=alias,canonical=canonical,native=permission))
    return dict(actions=actions,conflicts=sorted(ambiguous))


def answer(ss,q,ctx,old,model,workspace,budget=4,prompt=None):
    if not isinstance(ss,(list,tuple)) or not all(isinstance(x,str) for x in ss) or not isinstance(q,str):
        raise ValueError('Invalid input types')
    if budget<0 or budget>4:raise ValueError('Invalid bounds')
    ss=list(ss)
    if prompt is not None or len(q)>500 or len(ss)>MAX_FACTS or sum(map(len,ss))>15000:
        _,prior,diag=v64_answer(ss,q,ctx,old,model,budget=budget,prompt=prompt)
        return prior,dict(parent_state=diag.get('state'),parent_answer=prior.get('answer'),
                          induction={'actions':[], 'conflicts':[]},learned=False,action='PRESERVE_PARENT_UNSUPPORTED_V65_SCOPE')
    learned=ingest(ss,ctx,model,workspace)
    baseline,out,diag=v64_answer(ss,q,ctx,old,model,budget=budget)
    state=dict(parent_state=diag.get('state'),parent_answer=out.get('answer'),
               induction=learned,learned=False,action='PRESERVE_PARENT',
               workspace_head=workspace.verify()['head'])
    if out.get('answer') is not None:return out,state
    # An unresolved or revoked parent state must never be overridden by
    # lexical learning, even if a rewritten question could produce a value.
    if diag.get('state')!='NO_REPRESENTATION' or not MINIMAL_Q.fullmatch(q) or DANGEROUS.search(q) or ('"' in q or "'" in q):
        return out,state
    if learned['conflicts']:return out,dict(state,action='ABSTAIN_CONFLICT')
    current=workspace.bindings()
    matches=[a for a in current if _token(q,a)]
    if len(matches)!=1:return out,state
    alias=matches[0];binding=current[alias]
    if binding['model_id']!=model['model_id'] or binding['scope_hash']!=sha_text(workspace.scope):
        return out,state
    if binding['source_hash']!=sha_text(binding['definition']) or DEF.fullmatch(binding['definition']) is None:
        raise IntegrityError('Definition content mismatch')
    defined=DEF.fullmatch(binding['definition'])
    if defined['alias']!=alias or defined['canonical']!=binding['canonical']:
        raise IntegrityError('Definition roles mismatch')
    # Binding can only be used with an identical original supported fact,
    # never to transfer a word meaning to an unrelated new statement.
    relevant=[i for i,s in enumerate(ss) if sha_text(s) in binding['fact_hashes']]
    if not relevant or any(RETRACT.fullmatch(s) and RETRACT.fullmatch(s)['alias']==alias for s in ss):
        return out,state
    if any(DANGEROUS.search(s) and (_token(s,alias) or _token(s,binding['canonical']))
           for s in ss if not DEF.fullmatch(s) and not RETRACT.fullmatch(s)):
        return out,state
    rewritten=re.sub(r'\b'+re.escape(alias)+r'\b',binding['canonical'],q,flags=re.I)
    if rewritten==q or not MINIMAL_Q.fullmatch(rewritten):return out,state
    ev_ss=list(ss)
    if binding['definition'] not in ev_ss:ev_ss.append(binding['definition'])
    definition_index=ev_ss.index(binding['definition'])
    # Differentiation of an exact witnessed lexical definition from event
    # predicates: the *only* excluded event-parser record is the mapping
    # itself. It is retained in full as a native proof anchor below. Other
    # corrections, contradictions and context stay visible to v64.
    event_indices=[i for i in range(len(ev_ss)) if i!=definition_index]
    event_ss=[ev_ss[i] for i in event_indices]
    _,canonical_out,canonical_diag=v64_answer(event_ss,rewritten,ctx,old,model,budget=budget)
    canonical_index=canonical_out.get('citation')
    value=canonical_out.get('answer')
    index=(event_indices[canonical_index] if isinstance(canonical_index,int)
           and 0<=canonical_index<len(event_indices) else None)
    if (not isinstance(index,int) or index not in relevant or not isinstance(value,str)
            or value not in ev_ss[index] or not authority_matches(canonical_out,value,canonical_index)
            or canonical_diag.get('state') not in ('PROOF_CANDIDATE','INHERITED_AUTHORIZED')):
        return out,dict(state,action='ABSTAIN_NO_CANONICAL_PROOF')
    # Independent native PMR operation admits application of the exact
    # evidence-scoped correspondence. Not a learned factual-confidence score.
    permit=_native_permit(ctx,'APPLY_LEXICAL_BINDING',q,ev_ss,
                          [binding['source_hash'],sha_text(ev_ss[index])],[1,1,1,1])
    if not permit:return out,dict(state,action='ABSTAIN_NATIVE_POLICY')
    from semantic_investigation import core
    proof=dict(value=value,citation=index,anchors=[definition_index],
               key=digest(['v65-evidence-scoped-lexical',alias,binding['canonical'],q,rewritten,
                           binding['source_hash'],sha_text(ev_ss[index]),canonical_out['trace'][-1]['local_roots']]),
               lexical_dependency=dict(alias=alias,canonical=binding['canonical'],
                                       definition_index=definition_index,model_id=model['model_id'],
                                       original_question=q,rewritten_question=rewritten))
    timeline=[[] for _ in range(index+1)];timeline[index]=[proof]
    regated=core.gate(ctx[3],timeline,'native v65 evidence-scoped lexical admission',ev_ss,q)
    if not authority_matches(regated,value,index):return out,dict(state,action='ABSTAIN_FACTUAL_GATE')
    last=regated['trace'][-1]
    if not last['local_roots'] or last['local_roots']!=last['parent_roots']:
        return out,dict(state,action='ABSTAIN_ROOT_MISMATCH')
    state.update(learned=True,action='NATIVE_LEXICAL_ANSWER',rewritten_question=rewritten,
                 citation=index,definition_index=definition_index,
                 planner_roots=permit['roots'],factual_roots=last['local_roots'],
                 semantic_proof=proof['key'],canonical_state=canonical_diag.get('state'))
    workspace.append(dict(kind='DECISION',question_sha=sha_text(q),fact_sha=sha_text(ev_ss[index]),
                          definition_sha=binding['source_hash'],proof_hash=proof['key'],
                          citation=index,value_sha=sha_text(value),native_roots=last['local_roots']))
    state['workspace_head']=workspace.verify()['head']
    return regated,state
