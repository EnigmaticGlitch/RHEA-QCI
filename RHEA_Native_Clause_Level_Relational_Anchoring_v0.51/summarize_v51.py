import json,statistics,glob,zipfile,collections
from pathlib import Path
def read(p):
 with open(p) as f:return json.load(f)
rows=read('results_v51.json')['results'];base=read('baseline_v51.json');diags=read('candidate_diagnostics_v51.json')
prior=json.loads(zipfile.ZipFile(glob.glob('*0.50.zip')[0]).read('results_v50.json'))['results']
index={(r['family'],r['id']):r for r in rows};assert len(index)==len(rows)
def summarize(g):
 pos=[r for r in g if r['expected'] is not None];t=sorted(r['latency_ms'] for r in g)
 return dict(total=len(g),correct=sum(r['correct'] for r in g),answerable=len(pos),correct_cited=sum(r['correct'] for r in pos),wrong_positive=sum(not r['correct'] and r['answer'] is not None for r in pos),unanswerable=len(g)-len(pos),unsupported=sum(r['expected'] is None and r['answer'] is not None for r in g),clause_proofs=sum(r.get('reason')=='clause anchored proof' for r in g),clause_revocations=sum(r.get('reason')=='clause anchored revoked' for r in g),mean_ms=round(statistics.mean(t),4),p95_ms=round(t[max(0,int(.95*len(t)+.999)-1)],4)) if g else {}
def addcomparisons(d,b):
 d.update(baseline_comparison_count=len(b),baseline_correct=sum(x['baseline_correct'] for x in b),baseline_cited=sum(x['baseline_correct'] and x['baseline_answer'] is not None for x in b),baseline_unsupported=sum(x['baseline_answer'] is not None and index[x['family'],str(x['id'])]['expected'] is None for x in b),baseline_wrong_positive=sum(not x['baseline_correct'] and x['baseline_answer'] is not None and index[x['family'],str(x['id'])]['expected'] is not None for x in b))
out={'all':summarize(rows),'inherited':summarize([index[r['family'],r['id']] for r in prior])}
for family in ['clause-','external-v45','external-v46','external-v47','external-v48','external-v49','external-v50','external-v51','role-swap-','opec']:
 g=[r for r in rows if r['family'].startswith(family)]
 if not g:continue
 d=out[family]=summarize(g);b=[r for r in base if r['family'].startswith(family)]
 if b:addcomparisons(d,b)
fresh=read('external_holdout_v51.json')
out['fresh_origins']={}
for origin in sorted({x['origin'] for x in fresh}):
 ids={x['id'] for x in fresh if x['origin']==origin}
 g=[r for r in rows if r['family'].startswith('external-v51') and r['id'] in ids]
 d=out['fresh_origins'][origin]=summarize(g)
 b=[r for r in base if r['family'].startswith('external-v51') and r['id'] in ids]
 if b:addcomparisons(d,b)
 d['literal_recall']=sum(c['relational_visibility_rank'] is not None for c in diags if c['version']==51 and c['id'] in ids and c['answerable'])
 d['query_planned']=sum(c['clause_plans']>0 for c in diags if c['version']==51 and c['id'] in ids and c['answerable'])
 d['source_frames']=sum(c['clause_frames']>0 for c in diags if c['version']==51 and c['id'] in ids and c['answerable'])
 d['bound']=sum(c['clause_matches']>0 for c in diags if c['version']==51 and c['id'] in ids and c['answerable'])
 d['gold_bound']=sum(c['clause_gold_match'] for c in diags if c['version']==51 and c['id'] in ids and c['answerable'])
out['recall']={}
for version in range(45,52):
 d=[r for r in diags if r['version']==version and r['answerable']]
 if d:out['recall'][version]=dict(total=len(d),visibility=sum(r['relational_visibility_rank'] is not None for r in d),v50_planned=sum(r['relational_plans']>0 for r in d),v50_matches=sum(r['relational_matches']>0 for r in d),v51_planned=sum(r['clause_plans']>0 for r in d),v51_frames=sum(r['clause_frames']>0 for r in d),v51_matches=sum(r['clause_matches']>0 for r in d),v51_gold=sum(r['clause_gold_match'] for r in d))
inv={p:read(p) for p in glob.glob('*invariants_v51.json')}
out['checks']=sum(len(c) for c in inv.values());out['checks_passed']=sum(sum(bool(x) for x in c.values()) for c in inv.values())
out['failed_checks']=[(p,k) for p,checks in inv.items() for k,v in checks.items() if not v]
out['inherited_lost']=sum(r['correct'] and not index[r['family'],r['id']]['correct'] for r in prior)
out['inherited_gained']=sum(not r['correct'] and index[r['family'],r['id']]['correct'] for r in prior)
out['improved_prior']=[dict(family=r['family'],id=r['id'],question=r['question'],old=r['answer'],new=index[r['family'],r['id']]['answer']) for r in prior if not r['correct'] and index[r['family'],r['id']]['correct']]
out['regressions']=[dict(family=r['family'],id=r['id'],question=r['question'],old=r['answer'],new=index[r['family'],r['id']]['answer']) for r in prior if r['correct'] and not index[r['family'],r['id']]['correct']]
out['fresh_errors']=[dict(id=r['id'],question=r['question'],answer=r['answer'],expected=r['expected'],reason=r['reason']) for r in rows if r['family'].startswith('external-v51') and not r['correct'] and r['answer'] is not None]
out['control_errors']=[dict(family=r['family'],question=r['question'],answer=r['answer'],expected=r['expected'],reason=r['reason']) for r in rows if r['family'].startswith('clause-') and not r['correct']]
out['runtime']=read('runtime_v51.json')
m=read('induced_rules_v51.json');out['learning']=m['clause_learning'];out['rules']=m['clause_rules'];out['quarantine']=m['clause_quarantine']
f=out['fresh_origins']['squad1.1-human-answerable']
out['target']=dict(coverage=f['literal_recall']/f['answerable']>=.8,correct_cited=f['correct_cited']>=6,unsupported=out['external-v51']['unsupported']==0,inherited_losses=out['inherited_lost']==0,controls=not out['control_errors'])
print(json.dumps(out,indent=2))
