"""Constructed developer-visible, non-blind semantic-teaching evaluation."""
from pathlib import Path
import contextlib,hashlib,json,os,secrets,sys,tempfile,time,statistics
ROOT=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(ROOT/'v64'),str(ROOT/'v65')]
import evaluate_v64 as E

def run():
 from probe_v64 import answer as v64answer
 from probe_v65 import answer as v65answer
 from epistemic_workspace_v65 import EpistemicWorkspace
 fixture=ROOT/'v65'/'constructed_v65.json'
 assert hashlib.sha256(fixture.read_bytes()).hexdigest()==(fixture.parent/'constructed_v65.sha256').read_text().strip()
 cases=json.loads(fixture.read_text());ctx,old,model,crypto=E.setup()
 rows=[];dur=[];base_dur=[]
 with tempfile.TemporaryDirectory(prefix='rhea_v65_constructed_') as d:
  for j,c in enumerate(cases):
   db=Path(d)/f'case-{j}.db'
   with EpistemicWorkspace(db,secrets.token_bytes(32),c['id']) as ws:
    base_t=time.perf_counter_ns()
    with open(os.devnull,'w') as sink:
     with contextlib.redirect_stdout(sink):_,base,dbase=v64answer(c['sentences'],c['question'],ctx,old,model)
    base_dur.append((time.perf_counter_ns()-base_t)/1e6)
    t=time.perf_counter_ns()
    with open(os.devnull,'w') as sink:
     with contextlib.redirect_stdout(sink):new,diag=v65answer(c['sentences'],c['question'],ctx,old,model,ws)
    millis=(time.perf_counter_ns()-t)/1e6;dur.append(millis)
    ok_base=bool(E.check(c,base));ok_new=bool(E.check(c,new))
    rows.append(dict(id=c['id'],positive=c['expected'] is not None,
        base=dict(answer=base['answer'],citation=base['citation'],correct=ok_base),
        candidate=dict(answer=new['answer'],citation=new['citation'],correct=ok_new),
        learned=diag['learned'],action=diag['action'],parent_state=diag['parent_state'],
        baseline_elapsed_ms=round(base_dur[-1],4),elapsed_ms=round(millis,4)))
 crypto.close()
 stats=lambda getter:dict(correct=sum(getter(r)['correct'] for r in rows),positive_correct=sum(r['positive'] and getter(r)['correct'] for r in rows),negative_correct=sum(not r['positive'] and getter(r)['correct'] for r in rows),
 unsupported=sum(not r['positive'] and getter(r)['answer'] is not None for r in rows),wrong_positive=sum(r['positive'] and getter(r)['answer'] is not None and not getter(r)['correct'] for r in rows))
 result=dict(version='0.65.0-preliminary',fixture='explicit constructed lexical equivalence perturbations of exposed v64 development set',frozen_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),
    cases=len(rows),positives=sum(r['positive'] for r in rows),negatives=sum(not r['positive'] for r in rows),
    v64=stats(lambda r:r['base']),v65=stats(lambda r:r['candidate']),
    gains=sum(not r['base']['correct'] and r['candidate']['correct'] for r in rows),
    losses=sum(r['base']['correct'] and not r['candidate']['correct'] for r in rows),
    new_wrong=sum(r['candidate']['answer'] is not None and not r['candidate']['correct'] and r['candidate']['answer']!=r['base']['answer'] for r in rows),
    mean_v64_ms=round(statistics.mean(base_dur),3),mean_v65_ms=round(statistics.mean(dur),3),
    median_v64_ms=round(statistics.median(base_dur),3),median_v65_ms=round(statistics.median(dur),3),
    p95_v64_ms=round(sorted(base_dur)[int((len(base_dur)-1)*0.95)],3),
    p95_v65_ms=round(sorted(dur)[int((len(dur)-1)*0.95)],3),
    median_paired_overhead_ms=round(statistics.median([b-a for a,b in zip(base_dur,dur)]),3),
    rows=rows)
 (ROOT/'v65'/'reproduction_constructed_results_v65.json').write_text(json.dumps(result,indent=2))
 print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2),file=sys.__stdout__,flush=True)
 print('MISSES',json.dumps([r for r in rows if r['positive'] and not r['candidate']['correct']],indent=2),file=sys.__stdout__,flush=True)
 if result['losses'] or result['new_wrong']:raise AssertionError('candidate failed promotion guard')

if __name__=='__main__':
 E.A.A.verify_receipts=run
 sys.argv.append('--verify')
 with open(os.devnull,'w') as sink:
  with contextlib.redirect_stdout(sink):E.A.A.main()
