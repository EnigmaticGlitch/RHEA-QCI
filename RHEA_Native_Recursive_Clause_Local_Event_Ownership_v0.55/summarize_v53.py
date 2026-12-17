import json,statistics,glob,zipfile,collections
from pathlib import Path
def read(p):return json.loads(Path(p).read_text())
rows=read('results_v53.json')['results'];base=read('baseline_v53.json');d=read('candidate_diagnostics_v53.json')
with zipfile.ZipFile('RHEA_Native_Recursive_Semantic_Operator_Induction_v0.52.zip') as z:old=json.loads(z.read('results_v52.json'))['results']
idx={(r['family'],r['id']):r for r in rows};assert len(idx)==len(rows)
def summ(rr):
 pos=[r for r in rr if r['expected'] is not None];neg=[r for r in rr if r['expected'] is None];t=sorted(r['latency_ms'] for r in rr)
 return dict(total=len(rr),correct=sum(r['correct'] for r in rr),answerable=len(pos),correct_cited=sum(r['correct'] for r in pos),incorrect_answerable=sum(not r['correct'] and r['answer'] is not None for r in pos),unanswerable=len(neg),unsupported=sum(r['answer'] is not None for r in neg),normalized_proofs=sum(r['reason']=='normalized contextual proof' for r in rr),normalized_revocations=sum(r['reason']=='normalized contextual revoked' for r in rr),mean_ms=round(statistics.mean(t),4),p95_ms=round(t[max(0,int(.95*len(t)+.999)-1)],4))
def compare(rr):
 pairs={(r['family'],r['id']):r for r in rr};b=[r for r in base if (r['family'],str(r['id'])) in pairs]
 return dict(total=len(b),correct=sum(r['baseline_correct'] for r in b),correct_cited=sum(r['baseline_correct'] and r['baseline_answer'] is not None for r in b),unsupported=sum(r['baseline_answer'] is not None and pairs[r['family'],str(r['id'])]['expected'] is None for r in b),wrong_positive=sum(r['baseline_answer'] is not None and not r['baseline_correct'] and pairs[r['family'],str(r['id'])]['expected'] is not None for r in b))
out=dict(all=summ(rows),prior=summ(old),inherited=summ([idx[r['family'],r['id']] for r in old]))
for k,f in [('controls','normalization-'),('opec','opec'),('role_swaps','role-swap-'),('v52_development','external-v52'),('fresh','external-v53')]:
 g=[r for r in rows if r['family'].startswith(f)];out[k]=summ(g)
 if k in ('controls','fresh'):out[k]['parent_comparator']=compare(g)
out['inherited_lost']=[dict(family=r['family'],id=r['id'],q=r['question'],old=r['answer'],new=idx[r['family'],r['id']]['answer']) for r in old if r['correct'] and not idx[r['family'],r['id']]['correct']]
out['inherited_gained']=[dict(family=r['family'],id=r['id'],q=r['question'],old=r['answer'],new=idx[r['family'],r['id']]['answer']) for r in old if not r['correct'] and idx[r['family'],r['id']]['correct']]
out['fresh_stage']={}
for v in (52,53):
 ds=[r for r in d if r['version']==v and r['answerable']]
 out['fresh_stage'][v]=dict(total=len(ds),literal_visible=sum(x['relational_visibility_rank'] is not None for x in ds),clause_planned=sum(bool(x['clause_plans']) for x in ds),operator_planned=sum(bool(x['operator_plans']) for x in ds),prior_planned=sum(bool(x['operator_plans'] or x['clause_plans']) for x in ds),normalization_planned=sum(bool(x['normalization_plans']) for x in ds),union_planned=sum(bool(x['normalization_plans'] or x['operator_plans'] or x['clause_plans']) for x in ds),normalization_matched=sum(bool(x['normalization_matches']) for x in ds),normalization_gold=sum(x['normalization_gold_match'] for x in ds),normalization_admitted=sum(x['normalization_proof'] for x in ds))
inv={f:read(f) for f in glob.glob('*invariants_v53.json')}
out['invariants']=dict(total=sum(map(len,inv.values())),passed=sum(sum(bool(x) for x in d.values()) for d in inv.values()),failed=[(f,k) for f,d in inv.items() for k,v in d.items() if not v])
model=read('induced_rules_v53.json');out['learning']=model['normalization_learning'];out['rulebook']=model['normalization_rules'];out['quarantine']=model['normalization_quarantine'];out['insufficient']=model['normalization_insufficient']
source_types={x['id']:x.get('origin','human') for f in ('training_v44.json','normalization_derived_v53.json','normalization_seed_v53.json') for x in read(f)}
out['support_origins']=dict(collections.Counter(source_types[v] for r in out['rulebook'] for v in r['supports']))
out['runtime']=read('runtime_v53.json');out['fresh_positive_answers']=[dict(id=r['id'],q=r['question'],answer=r['answer'],expected=r['expected'],correct=r['correct'],reason=r['reason']) for r in rows if r['family'].startswith('external-v53') and r['answer'] is not None]
g=read('external_manifest_v53.json')['gate'];fresh=out['fresh']
out['gate']=dict(literal_recall=out['fresh_stage'][53]['literal_visible']/fresh['answerable']>=g['candidate_recall_min'],correct_cited=fresh['correct_cited']>=g['correct_cited_min'],net_improvement=fresh['correct_cited']-fresh['parent_comparator']['correct_cited']>=g['fresh_net_improvement_min'],zero_unsupported=fresh['unsupported']==0,zero_inherited_losses=not out['inherited_lost'],controls=out['controls']['total']==out['controls']['correct'],invariants=not out['invariants']['failed'])
print(json.dumps(out,indent=2))
