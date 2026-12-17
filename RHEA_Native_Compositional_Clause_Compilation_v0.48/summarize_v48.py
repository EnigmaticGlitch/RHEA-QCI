import json,statistics,glob,zipfile
def read(p):
    with open(p) as f:return json.load(f)
rows=read('results_v48.json')['results']
base=read('baseline_v48.json')
diag=[r for r in read('candidate_diagnostics_v48.json') if r['version']==48]
prior=json.loads(zipfile.ZipFile(glob.glob('*0.47.zip')[0]).read('results_v47.json'))['results']
index={(r['family'],r['id']):r for r in rows}
assert len(index)==len(rows)
def summarize(g):
    pos=[r for r in g if r['expected'] is not None]
    t=sorted(r['latency_ms'] for r in g)
    return dict(total=len(g),correct=sum(r["correct"] for r in g),answerable=len(pos),correct_cited=sum(r["correct"] for r in pos),wrong_positive=sum(not r["correct"] and r["answer"] is not None for r in pos),unsupported=sum(r["expected"] is None and r["answer"] is not None for r in g),compiler_plans=sum(bool(r.get("compiler_trace")) for r in g),compiler_witness=sum(bool(r.get("compiler_trace",{}).get("witnesses")) for r in g),compiler_admitted=sum(r["reason"]=="compiled proof" for r in g),mean_ms=round(statistics.mean(t),4),p95_ms=round(t[max(0,int(.95*len(t)+.999)-1)],4))
out={'all':summarize(rows),'inherited':summarize([index[r['family'],r['id']] for r in prior])}
for family in ['compiler-','external-v47','external-v48','role-swap-','opec']:
    g=[r for r in rows if r['family'].startswith(family)]
    if not g:continue
    out[family]=summarize(g)
    b=[r for r in base if r["family"].startswith(family)]
    if b:
        out[family]['baseline_correct']=sum(r['baseline_correct'] for r in b)
        out[family]['baseline_cited']=sum(r['baseline_correct'] and r['baseline_answer'] is not None for r in b)
        out[family]['baseline_unsupported']=sum(not r['baseline_correct'] and r['baseline_answer'] is not None and index[r['family'],str(r['id'])]['expected'] is None for r in b)
out["recall"]={k:sum(r['answerable'] and r['rank'] is not None and r['rank']<=k for r in diag) for k in (32,2048)}
out["checks"]=sum(len(read(p)) for p in glob.glob('*invariants_v48.json'))
out["inherited_lost"]=sum(r["correct"] and not index[r["family"],r["id"]]["correct"] for r in prior)
print(json.dumps(out,indent=2))
