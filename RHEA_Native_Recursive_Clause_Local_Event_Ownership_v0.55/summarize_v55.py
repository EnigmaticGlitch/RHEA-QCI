"""Deterministic summary of the frozen v0.55 raw rows and separate recovered-negative audit."""
import collections,glob,json,statistics,zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
read=lambda p:json.loads((P/p).read_text())
rows=read('results_v55.json')['results'];base=read('baseline_v55.json');d=read('candidate_diagnostics_v55.json')
with zipfile.ZipFile(P/'RHEA_Native_Temporal_Relational_Alignment_v0.54.zip') as z:old=json.loads(z.read('results_v54.json'))['results']
idx={(r['family'],r['id']):r for r in rows};assert len(idx)==len(rows)
def summ(rr):
 pos=[r for r in rr if r['expected'] is not None];neg=[r for r in rr if r['expected'] is None];t=sorted(r['latency_ms'] for r in rr)
 return dict(total=len(rr),correct=sum(r['correct'] for r in rr),answerable=len(pos),correct_cited=sum(r['correct'] for r in pos),incorrect_answerable=sum(not r['correct'] and r['answer'] is not None for r in pos),unanswerable=len(neg),unsupported=sum(r['answer'] is not None for r in neg),new_proofs=sum(r['reason']=='clause-local event ownership proof' for r in rr),typed_projection=sum(bool(r.get('typed_projection')) for r in rr),new_revocations=sum(r['reason']=='clause-local event ownership revoked' for r in rr),mean_ms=round(statistics.mean(t),4),p95_ms=round(t[max(0,int(.95*len(t)+.999)-1)],4))
def compare(rr):
 pairs={(r['family'],r['id']):r for r in rr};b=[r for r in base if (r['family'],str(r['id'])) in pairs]
 return dict(total=len(b),correct=sum(r['baseline_correct'] for r in b),correct_cited=sum(r['baseline_correct'] and r['baseline_answer'] is not None for r in b),unsupported=sum(r['baseline_answer'] is not None and pairs[r['family'],str(r['id'])]['expected'] is None for r in b),wrong_positive=sum(r['baseline_answer'] is not None and not r['baseline_correct'] and pairs[r['family'],str(r['id'])]['expected'] is not None for r in b))
out=dict(all=summ(rows),prior=summ(old),inherited=summ([idx[r['family'],r['id']] for r in old]))
for k,f in [('controls','ownership-'),('opec','opec'),('role_swaps','role-swap-'),('v54_development','external-v54'),('fresh','external-v55')]:
 g=[r for r in rows if r['family'].startswith(f)];out[k]=summ(g)
 if k in ('controls','fresh'):out[k]['parent_comparator']=compare(g)
for kind,sense in [('lost',True),('gained',False)]:
 out['inherited_'+kind]=[dict(family=r['family'],id=r['id'],q=r['question'],old=r['answer'],new=idx[r['family'],r['id']]['answer']) for r in old if r['correct']==sense and idx[r['family'],r['id']]['correct']!=sense]
out['fresh_stage']={}
for v in (54,55):
 ds=[r for r in d if r['version']==v and r['answerable']]
 out['fresh_stage'][v]=dict(total=len(ds),literal_visible=sum(x['relational_visibility_rank'] is not None for x in ds),prior_plan=sum(bool(x['normalization_plans'] or x['operator_plans'] or x['clause_plans'] or x['alignment_plans']) for x in ds),ownership_planned=sum(bool(x['ownership_plans']) for x in ds),ownership_compounds=sum(bool(x['ownership_compounds']) for x in ds),union_planned=sum(bool(x['ownership_plans'] or x['alignment_plans'] or x['normalization_plans'] or x['operator_plans'] or x['clause_plans']) for x in ds),raw_matches=sum(bool(x['ownership_raw_matches']) for x in ds),raw_gold=sum(x['ownership_raw_gold'] for x in ds),admitted_matches=sum(bool(x['ownership_matches']) for x in ds),admitted_gold=sum(x['ownership_gold_match'] for x in ds),proofs=sum(x['ownership_proof'] for x in ds))
inv={f.name:read(f.name) for f in P.glob('*invariants_v55.json')};out['invariants']=dict(total=sum(map(len,inv.values())),passed=sum(sum(bool(x) for x in d.values()) for d in inv.values()),failed=[(f,k) for f,d in inv.items() for k,v in d.items() if not v])
model=read('induced_rules_v55.json');out['learning']=model['clause_event_ownership_learning'];out['rulebook']=model['clause_event_ownership_rules'];out['rejected']=model['clause_event_ownership_rejected'];out['runtime']=read('runtime_v55.json');out['fresh_positive_answers']=[dict(id=r['id'],question=r['question'],answer=r['answer'],expected=r['expected'],citation=r['citation'],correct=r['correct'],reason=r['reason']) for r in rows if r['family'].startswith('external-v55') and r['answer'] is not None]
g=read('external_manifest_v55.json')['gate'];fresh=out['fresh'];out['gate']=dict(literal_recall=out['fresh_stage'][55]['literal_visible']/fresh['answerable']>=g['candidate_recall_min'],correct_cited=fresh['correct_cited']>=g['correct_cited_min'],net_improvement=fresh['correct_cited']-fresh['parent_comparator']['correct_cited']>=g['fresh_net_improvement_min'],zero_unsupported=fresh['unsupported']==0,zero_inherited_losses=not out['inherited_lost'],controls=out['controls']['total']==out['controls']['correct'],invariants=not out['invariants']['failed'])
out['incorrect_answered_positive']=[dict(id=r['id'],family=r['family'],question=r['question'],answer=r['answer'],expected=r['expected'],citation=r['citation'],reason=r['reason']) for r in rows if r['expected'] is not None and r['answer'] is not None and not r['correct']]
# Original frozen file contained only positives because a list copy was made
# before appending constructed negatives. Keep the first execution distinct.
out['frozen_positive_only']=dict(out['fresh'])
out['negative_recovery']=read('negative_recovery_summary_v55.json')
out['natural_challenge']=read('natural_challenge_summary_v55.json')
neg=out['negative_recovery'];out['fresh_combined']=dict(total=out['fresh']['total']+neg['total'],answerable=out['fresh']['answerable'],unanswerable=neg['unanswerable'],correct_cited=out['fresh']['correct_cited'],correct_abstentions=neg['correct'],unsupported=neg['unsupported'],baseline_correct_cited=out['fresh']['parent_comparator']['correct_cited'],baseline_unsupported=neg['parent_unsupported'])
out['combined_main_plus_recovery']=dict(total=out['all']['total']+neg['total'],correct=out['all']['correct']+neg['correct'],answerable=out['all']['answerable'],correct_cited=out['all']['correct_cited'],unanswerable=out['all']['unanswerable']+neg['unanswerable'],unsupported=out['all']['unsupported']+neg['unsupported'],incorrect_answerable=out['all']['incorrect_answerable'])
out['gate']['zero_unsupported_on_original_frozen_positives']=None
out['gate']['zero_unsupported']=neg['unanswerable']>0 and neg['unsupported']==0
out['gate']['negative_recovery_after_positive_scoring']=True
out['receipt_audit']=dict(main=read('receipt_verification_v55.json'),recovered_negative=neg['receipts_replayed'],natural_challenge=out['natural_challenge']['receipts_replayed'])
out['atomic_delimiter_pilot']=read('atomic_delimiter_pilot_v56.json')['summary']
print(json.dumps(out,indent=2))
