"""Development-only method comparison; archived holdout not opened here."""
from __future__ import annotations
import json,pathlib,sys,collections,time,statistics
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from probe_v60 import configure,answer
import audit_v56 as A

def evaluate():
    ctx=configure();rows=[]
    cases=json.loads((P/'controlled_v60.json').read_text())
    for i,c in enumerate(cases):
        ss,q=c['sentences'],c['question']
        start=time.perf_counter_ns()
        base,sel,r58,r59,r60,tr=answer(ss,q,ctx)
        elapsed=(time.perf_counter_ns()-start)/1e6
        acc=c['accepted']
        rows.append(dict(id=c['id'],group=c['group'],expected=acc,parent=[r59['answer'],r59['citation']],out=[r60['answer'],r60['citation']],parent_ok=[r59['answer'],r59['citation']] in acc if acc else r59['answer'] is None,ok=[r60['answer'],r60['citation']] in acc if acc else r60['answer'] is None,state=tr['v60']['state'],n_propositions=len(tr['v60'].get('candidates',[])),n_aliases=len(tr['v60'].get('aliases',[])),ms=round(elapsed,4)))
        if (i+1)%30==0:print('PROGRESS',i+1,len(cases),flush=True)
    by={}
    for k in sorted({x['group'] for x in rows}):
        r=[x for x in rows if x['group']==k]
        by[k]=dict(total=len(r),parent=sum(x['parent_ok'] for x in r),after=sum(x['ok'] for x in r),fail_ids=[x['id'] for x in r if not x['ok']])
    summary=dict(total=len(rows),parent=sum(x['parent_ok'] for x in rows),after=sum(x['ok'] for x in rows),gained=sum(not x['parent_ok'] and x['ok'] for x in rows),lost=sum(x['parent_ok'] and not x['ok'] for x in rows),new_unsupported=[x['id'] for x in rows if not x['expected'] and x['out'][0] is not None and x['parent'][0] is None],mean_ms=statistics.mean(x['ms'] for x in rows),groups=by)
    (P/'development_v60.json').write_text(json.dumps(rows,indent=2));(P/'development_summary_v60.json').write_text(json.dumps(summary,indent=2))
    print('SUMMARY',json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':
    A.A.verify_receipts=evaluate
    sys.argv.append('--verify')
    A.A.main()
