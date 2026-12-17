"""Exact inherited v0.64.1 decision replay against isolated v0.65 workspaces.

Each case reuses the original frozen input; compare exact answer/citation with
archived v0.64.1 'native' method. A replay is not an independent blind trial.
"""
from pathlib import Path
import argparse,contextlib,hashlib,json,os,resource,secrets,statistics,sys,tempfile,time
ROOT=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(ROOT/'v64'),str(ROOT/'v65')]
import evaluate_v64 as E

SETS=[('regression_scheduler','regression'),('development_scheduler','development'),
      ('audit_scheduler','audit'),('legacy_scheduler','legacy'),
      ('prospective_scheduler','prospective'),('v63_controls_scheduler','v63_controls'),
      ('v63_stress_scheduler','v63_stress'),('v63_fresh_scheduler','v63_fresh'),
      ('controls_scheduler','controls'),('stress_scheduler','stress'),
      ('fresh_scheduler','fresh'),('fresh_scheduler_scheduler','fresh_scheduler')]


def run(limit=0,offset=0):
 from epistemic_workspace_v65 import EpistemicWorkspace,sha_text
 from probe_v65 import answer
 ctx,old,model,crypto=E.setup()
 cases_count=0;seen_count=0;changed=0;lost=0;newcorrect=0;newwrong=0;errors=[];means=[];sums={};rows=[]
 key=secrets.token_bytes(32)
 with tempfile.TemporaryDirectory(prefix='rhea_v65_replay_') as tmp:
  db=Path(tmp)/'epistemic.sqlite'
  start=time.perf_counter()
  for archived_run,mode in SETS:
   data=E.cases(mode)
   archived=json.loads((ROOT/'v64'/'runs_v64'/archived_run/'records.json').read_text())
   if len(data)!=len(archived):raise AssertionError('Fixture length disagreement '+mode)
   local=0;correct=0;original_correct=0;errors_count=0
   for idx,(case,raw) in enumerate(zip(data,archived)):
    if case['id']!=raw['id'] or idx!=raw['index']:raise AssertionError('Fixture identity disagreement')
    if seen_count<offset:
     seen_count+=1
     continue
    if limit and cases_count>=limit:break
    if db.exists():db.unlink()
    with EpistemicWorkspace(db,key,scope='replay-'+str(cases_count)) as ws:
     t=time.perf_counter_ns()
     _,state=None,None
     with open(os.devnull,'w') as sink:
      with contextlib.redirect_stdout(sink):out,state=answer(case['sentences'],case['question'],ctx,old,model,ws,prompt=case.get('prompt'))
     elapsed=(time.perf_counter_ns()-t)/1e6
     base=raw['methods']['native']
     got=(out.get('answer'),out.get('citation'))
     expected=(base['answer'],base['citation'])
     same=got==expected
     is_ok=E.check(case,out)
     was_ok=bool(base['correct'])
     changed+=not same;lost+=was_ok and not is_ok;newcorrect+=not was_ok and is_ok
     newwrong+=not same and out.get('answer') is not None and not is_ok
     local+=1;correct+=is_ok;original_correct+=was_ok;errors_count+=not same
     means.append(elapsed)
     record=dict(set=mode,id=case['id'],index=idx,question_sha=sha_text(case['question']),
                 evidence_sha=[sha_text(s) for s in case['sentences']],base=base['answer'],
                 new=out.get('answer'),base_citation=base['citation'],new_citation=out.get('citation'),
                 same=same,baseline_correct=was_ok,extension_correct=bool(is_ok),
                 learned=state.get('learned'),action=state.get('action'),elapsed_ms=round(elapsed,4))
     rows.append(record)
     if not same:errors.append(record)
     cases_count+=1;seen_count+=1
     if cases_count%250==0:
      print('REPLAY',cases_count,'changed',changed,'lost',lost,'new_correct',newcorrect,file=sys.__stdout__,flush=True)
   if local:sums[mode]=dict(records=local,archived_correct=original_correct,new_correct=correct,changed=errors_count)
   if limit and cases_count>=limit:break
 crypto.close()
 summary=dict(version='0.65.0-preliminary',reference='v0.64.1 frozen native decision outputs',offset=offset,
     type='inherited exact decision replay; not new blind cases',records=cases_count,
     changed_outputs=changed,lost_correct=lost,gained_correct=newcorrect,
     new_wrong_emissions=newwrong,by_set=sums,
     mean_ms=round(statistics.mean(means),4) if means else None,
     peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
     elapsed_s=round(time.perf_counter()-start,3),mismatches=errors,
     interpretation='No generalization claim from unchanged inherited fixture replay.')
 out_dir=ROOT/'v65';out_dir.mkdir(exist_ok=True)
 (out_dir/f'replay_summary_v65_{offset}-{offset+cases_count}.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
 with (out_dir/f'replay_rows_v65_{offset}-{offset+cases_count}.jsonl').open('w') as f:
  for row in rows:f.write(json.dumps(row,separators=(',',':'),ensure_ascii=False)+'\n')
 print(json.dumps({k:v for k,v in summary.items() if k!='mismatches'},indent=2),file=sys.__stdout__,flush=True)
 if lost or newwrong:raise AssertionError('REGRESSION GATE FAILED')

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=0);ap.add_argument('--offset',type=int,default=0);args=ap.parse_args()
 E.A.A.verify_receipts=lambda:run(args.limit,args.offset)
 sys.argv.append('--verify')
 with open(os.devnull,'w') as sink:
  with contextlib.redirect_stdout(sink):E.A.A.main()
