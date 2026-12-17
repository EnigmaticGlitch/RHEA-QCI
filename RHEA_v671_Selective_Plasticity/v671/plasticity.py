"""Selective native frame consolidation; no change to canonical mathematics."""
from copy import deepcopy
from compositional_induction_v66 import fit,validate,verify_model,parse_candidates,MAX_TRAIN,MAX_RULES
from typed_structure_v62 import digest

def consolidate(root, model, episode, gate):
    verify_model(model)
    p=deepcopy(model['payload']); old=p['training_examples']; neg=p['negative_examples']
    if not episode or len(old)+len(episode)>MAX_TRAIN: raise ValueError('capacity')
    if len({e['id'] for e in old+episode})!=len(old)+len(episode): raise ValueError('duplicate')
    affected={validate(e)[:2] for e in episode}
    rules=[]; changed=[]
    for frame in sorted(affected):
        subset=[e for e in old+episode if validate(e)[:2]==frame]
        local=fit(root,subset,neg,gate)['payload']['rules']
        if len(local)!=1: raise ValueError('no admitted frame')
        changed.extend(local)
    rules=[r for r in p['rules'] if (tuple(r['source_pattern']),tuple(r['question_pattern'])) not in affected]+changed
    rules.sort(key=lambda r:(tuple(r['source_pattern']),tuple(r['question_pattern'])))
    if len(rules)>MAX_RULES: raise ValueError('capacity')
    p.update(rules=rules,training_examples=old+episode,training_digest=digest(old+episode))
    result=dict(payload=p,model_id=digest(p)); verify_model(result)
    if any(parse_candidates(n['sentences'],n['question'],result) for n in neg): raise ValueError('contrast')
    return result
