import json,statistics,glob,zipfile,collections,hashlib
def read(p):
 with open(p) as f:return json.load(f)
rows=read('results_v50.json')['results'];base=read('baseline_v50.json');diags=read('candidate_diagnostics_v50.json')
prior=json.loads(zipfile.ZipFile(glob.glob('*0.49.zip')[0]).read('results_v49.json'))['results']
index={(r['family'],r['id']):r for r in rows}
assert len(index)==len(rows)
def summarize(g):
 pos=[r for r in g if r['expected'] is not None];t=sorted(r['latency_ms'] for r in g)
 return dict(total=len(g),correct=sum(r["correct"] for r in g),answerable=len(pos),correct_cited=sum(r["correct"] for r in pos),wrong_positive=sum(not r["correct"] and r["answer"] is not None for r in pos),unsupported=sum(r["expected"] is None and r["answer"] is not None for r in g),relational_proofs=sum(r["reason"]=="induced relational proof" for r in g),recursive_proofs=sum(r["reason"]=="induced recursive proof" for r in g),mean_ms=round(statistics.mean(t),4),p95_ms=round(t[max(0,int(.95*len(t)+.999)-1)],4))
out={'all':summarize(rows),'inherited':summarize([index[r['family'],r['id']] for r in prior])}
for family in ['relational-','relational-join-','external-v45','external-v46','external-v47','external-v48','external-v49','external-v50','role-swap-','opec']:
 g=[r for r in rows if r['family'].startswith(family)]
 if not g:continue
 out[family]=summarize(g)
 b=[r for r in base if r["family"].startswith(family)]
 if b:
  out[family]['baseline_comparison_count']=len(b)
  out[family]['baseline_correct']=sum(r['baseline_correct'] for r in b)
  out[family]['baseline_cited']=sum(r['baseline_correct'] and r['baseline_answer'] is not None for r in b)
  out[family]['baseline_unsupported']=sum(not r['baseline_correct'] and r['baseline_answer'] is not None and index[r['family'],str(r['id'])]['expected'] is None for r in b)
out['recall']={}
for version in [45,46,47,48,49,50]:
 d=[r for r in diags if r['version']==version and r['answerable']]
 if d:out['recall'][version]=dict(total=len(d),old=sum(r['rank'] is not None for r in d),v49=sum(r['visibility_rank'] is not None for r in d),v50=sum(r['relational_visibility_rank'] is not None for r in d),planned=sum(r['relational_plans']>0 for r in d),matched=sum(r['relational_matches']>0 for r in d),bound=sum(r['relational_bound']>0 for r in d),gold_bound=sum(r['relational_gold_match'] for r in d))
inv={p:read(p) for p in glob.glob('*invariants_v50.json')}
out['checks']=sum(len(c) for c in inv.values());out['checks_passed']=sum(sum(bool(x) for x in c.values()) for c in inv.values())
out['inherited_lost']=sum(r['correct'] and not index[r['family'],r['id']]['correct'] for r in prior)
out['inherited_gained']=sum(not r['correct'] and index[r['family'],r['id']]['correct'] for r in prior)
out['improved_prior']=[dict(family=r['family'],id=r['id'],question=r['question'],old=r['answer'],new=index[r['family'],r['id']]['answer']) for r in prior if not r['correct'] and index[r['family'],r['id']]['correct']]
out['fresh_errors']=[dict(id=r['id'],question=r['question'],answer=r['answer'],expected=r['expected'],reason=r['reason']) for r in rows if r['family'].startswith('external-v50') and not r['correct'] and r['answer'] is not None]
out['control_errors']=[dict(family=r['family'],question=r['question'],answer=r['answer'],expected=r['expected'],reason=r['reason']) for r in rows if r['family'].startswith('relational-') and not r['correct']]
out['runtime']=read('runtime_v50.json')
m=read('induced_rules_v50.json');out['learning']=m['relational_learning'];out['rules']=dict(total=len(m['relational_rules']),with_corpus_support=sum(r['corpus_support']>0 for r in m['relational_rules']),corpus_only=sum(r['corpus_support']==len(r['supports']) for r in m['relational_rules']),quarantine=len(m['relational_quarantine']))
out['target']=dict(coverage=out['recall'][50]['v50']/60>=0.8,correct_cited=out['external-v50']['correct_cited']>=6,unsupported=out['external-v50']['unsupported']==0,inherited_losses=out['inherited_lost']==0,controls=not out['control_errors'])
print(json.dumps(out,indent=2))
