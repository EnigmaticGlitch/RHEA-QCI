"""Ablate bounded native methods against development-only synthetic controls."""
import json,pathlib,sys,collections,time,hashlib,statistics
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from probe_v60 import configure,answer
import audit_v56 as A
METHODS={'inherited':(False,False,False),'nominal_only':(False,True,False),'nominal_plus_alias':(True,True,False),'relative_only':(False,False,True),'all':(True,True,True)}
def main():
    ctx=configure();cases=json.loads((P/'controlled_v60.json').read_text());rows=[]
    for i,c in enumerate(cases):
        results={};ss,q=c['sentences'],c['question'];acc=c['accepted']
        for label,(a,n,r) in METHODS.items():
            t0=time.perf_counter_ns()
            b,sel,r58,r59,out,tr=answer(ss,q,ctx,with_alias=a,with_nominals=n,with_relatives=r)
            good=[out['answer'],out['citation']] in acc if acc else out['answer'] is None
            results[label]=dict(answer=out['answer'],citation=out['citation'],correct=good,state=tr['v60']['state'],elapsed_ms=round((time.perf_counter_ns()-t0)/1e6,4))
        rows.append(dict(index=i,id=c['id'],group=c['group'],methods=results))
    summ={k:dict(correct=sum(row['methods'][k]['correct'] for row in rows),wrong=sum(not row['methods'][k]['correct'] for row in rows),mean_ms=round(statistics.mean(row['methods'][k]['elapsed_ms'] for row in rows),4)) for k in METHODS}
    (P/'method_comparison_v60.json').write_text(json.dumps(dict(methods=METHODS,rows=rows,summary=summ),indent=2))
    print('METHODS',json.dumps(summ,indent=2),flush=True)
if __name__=='__main__':
    A.A.verify_receipts=main;sys.argv.append('--verify');A.A.main()
