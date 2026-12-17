import json,statistics,glob,zipfile
def read(p):
 with open(p) as f:return json.load(f)
rows=read('results_v49.json')['results'];base=read('baseline_v49.json');diags=read('candidate_diagnostics_v49.json')
prior=json.loads(zipfile.ZipFile(glob.glob('*0.48.zip')[0]).read('results_v48.json'))['results']
index={(r['family'],r['id']):r for r in rows}
assert len(index)==len(rows)
def summarize(g):
 pos=[r for r in g if r['expected'] is not None];t=sorted(r['latency_ms'] for r in g)
 return dict(total=len(g),correct=sum(r["correct"] for r in g),answerable=len(pos),correct_cited=sum(r["correct"] for r in pos),wrong_positive=sum(not r["correct"] and r["answer"] is not None for r in pos),unsupported=sum(r["expected"] is None and r["answer"] is not None for r in g),evidence_proofs=sum(r["reason"]=="scoped evidence proof" for r in g),evidence_trace=sum('evidence_trace' in r for r in g),mean_ms=round(statistics.mean(t),4),p95_ms=round(t[max(0,int(.95*len(t)+.999)-1)],4))
out={'all':summarize(rows),'inherited':summarize([index[r['family'],r['id']] for r in prior])}
for family in ['evidence-','evidence-prompt','external-v48','external-v49','role-swap-','opec']:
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
for version in [45,46,47,48,49]:
 d=[r for r in diags if r['version']==version and r['answerable']]
 if d:out['recall'][version]=dict(total=len(d),old=sum(r['rank'] is not None for r in d),new=sum(r['visibility_rank'] is not None for r in d),old_top32=sum(r['rank'] is not None and r['rank']<=32 for r in d),new_top32=sum(r['visibility_rank'] is not None and r['visibility_rank']<=32 for r in d))
out['checks']=sum(len(read(p)) for p in glob.glob('*invariants_v49.json'))
out['inherited_lost']=sum(r['correct'] and not index[r['family'],r['id']]['correct'] for r in prior)
print(json.dumps(out,indent=2))
