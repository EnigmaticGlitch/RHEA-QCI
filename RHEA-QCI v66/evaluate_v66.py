from pathlib import Path
import sys,os,json,contextlib,time,tempfile,secrets,hashlib,statistics,resource
P=Path(__file__).resolve().parent;ROOT=Path(os.environ.get('RHEA_RESTORED_ROOT',str(P.parent))).resolve()
sys.path[:0]=[str(P),str(ROOT/'v65_1'),str(ROOT/'v65'),str(ROOT/'v64')]
import evaluate_v64 as E

def run():
 from probe_v651 import answer as parent_answer
 from probe_v66 import answer as ext_answer
 from code_optimization_v66 import install,stats,clear
 from workspace_v651 import EpistemicWorkspace
 from compositional_induction_v66 import verify_model
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 ctx,old,model,crypto=E.setup()
 learned=json.loads((P/'model_v66.json').read_text());assert verify_model(learned)
 ck=RHEACryptoMethod();ck._root=Path(os.environ.get('RHEA_V66_MODEL_KEY_FILE',str(P.parent/'RHEA_v66_Model_Key.bin'))).read_bytes()
 from typed_structure_v62 import canonical
 assert ck.open((P/'model_v66.sealed.bin').read_bytes(),context='v66/model/'+learned['model_id'],purpose='semantic-model')==canonical(learned)
 ck.close()
 cases=[]
 for name in ('heldout','negatives','unseen'):
  path=P/f'{name}_v66.json';mark=json.loads((P/f'{name}_v66.freeze.json').read_text())
  assert hashlib.sha256(path.read_bytes()).hexdigest()==mark['sha256']
  cases += json.loads(path.read_text())
 if '--sample' in sys.argv:cases=cases[:4]+cases[32:36]
 if '--inherited' in sys.argv:cases=E.cases('regression')[:48]+E.cases('fresh')[:16]
 out=[];time_parent=[];time_ext=[]
 with tempfile.TemporaryDirectory(prefix='rhea_v66_eval_',dir=os.environ.get('RHEA_TEMP_DIR',None)) as tmp,open(os.devnull,'w') as sink:
  for j,c in enumerate(cases):
   ws_key=secrets.token_bytes(32)
   with EpistemicWorkspace(Path(tmp)/f'c{j}.db',ws_key,c['id']) as ws:
    t=time.perf_counter_ns()
    with contextlib.redirect_stdout(sink):vbase,dbase=parent_answer(c['sentences'],c['question'],ctx,old,model,ws,prompt=c.get('prompt'))
    time_parent.append((time.perf_counter_ns()-t)/1e6)
    if j==0:install()
    t=time.perf_counter_ns()
    with contextlib.redirect_stdout(sink):vnew,dnew=ext_answer(c['sentences'],c['question'],ctx,old,model,ws,composition_model=learned,prompt=c.get('prompt'))
    time_ext.append((time.perf_counter_ns()-t)/1e6)
    y=c['expected'];gold=c['gold'];base_ok=E.check(c,vbase);new_ok=E.check(c,vnew)
    row=dict(id=c['id'],question=c['question'],expected=y,
      baseline=dict(answer=vbase.get('answer'),citation=vbase.get('citation'),correct=bool(base_ok)),
      candidate=dict(answer=vnew.get('answer'),citation=vnew.get('citation'),correct=bool(new_ok)),
      changed=(vbase.get('answer'),vbase.get('citation'))!=(vnew.get('answer'),vnew.get('citation')),
      native=dnew.get('compositional'),why=dnew.get('composition_reason'),
      state=dnew.get('parent_state'),ms_parent=round(time_parent[-1],3),ms_opt=round(time_ext[-1],3))
    out.append(row)
    if j<12 or row['changed'] and j<40:print('ROW',row['id'],row['baseline']['answer'],'->',row['candidate']['answer'],row['why'],file=sys.__stdout__,flush=True)
    if (j+1)%50==0:print('PROGRESS',j+1,'correct',sum(x['candidate']['correct'] for x in out),'regressions',sum(x['baseline']['correct'] and not x['candidate']['correct'] for x in out),file=sys.__stdout__,flush=True)
 crypto.close()
 summary={'cases':len(out),'baseline_correct':sum(x['baseline']['correct'] for x in out),
          'candidate_correct':sum(x['candidate']['correct'] for x in out),
          'gain':sum(not x['baseline']['correct'] and x['candidate']['correct'] for x in out),
          'loss':sum(x['baseline']['correct'] and not x['candidate']['correct'] for x in out),
          'new_wrong':sum(x['changed'] and x['candidate']['answer'] is not None and not x['candidate']['correct'] for x in out),
          'changed':sum(x['changed'] for x in out),
          'median_parent_ms':statistics.median(time_parent),'median_candidate_ms':statistics.median(time_ext),
          'mean_parent_ms':statistics.mean(time_parent),'mean_candidate_ms':statistics.mean(time_ext),
          'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'cache':stats()}
 name='inherited' if '--inherited' in sys.argv else 'sample' if '--sample' in sys.argv else 'constructed'
 (P/f'evaluation_{name}_v66.json').write_text(json.dumps(dict(summary=summary,rows=out),indent=2)+'\n')
 print('SUMMARY',json.dumps(summary,indent=2),file=sys.__stdout__,flush=True)
 if summary['loss'] or summary['new_wrong']:raise AssertionError('REGRESSION GATE FAILED')
E.A.A.verify_receipts=run
sys.argv.append('--verify')
with open(os.devnull,'w') as sink:
 with contextlib.redirect_stdout(sink):E.A.A.main()
