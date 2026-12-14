"""Equal-case ABBA timed test: inference only; initialization excluded."""
from pathlib import Path
import sys,os,contextlib,time,random,statistics,json,tempfile,secrets,resource
P=Path(__file__).resolve().parent;ROOT=Path(os.environ.get('RHEA_RESTORED_ROOT',str(P.parent))).resolve()
sys.path[:0]=[str(P),str(ROOT/'v65_1'),str(ROOT/'v65'),str(ROOT/'v64')]
import evaluate_v64 as E

def run():
 from code_optimization_v66 import install,uninstall,clear,stats
 from probe_v651 import answer
 from workspace_v651 import EpistemicWorkspace
 ctx,old,model,crypto=E.setup()
 cases=E.cases('regression')[:35]+E.cases('legacy')[:15]+E.cases('fresh')[:16]+E.cases('controls')[:14]
 assert len(cases)==80
 data={'baseline':[],'optimized':[]};changed=0
 with tempfile.TemporaryDirectory(dir=os.environ.get('RHEA_TEMP_DIR',None)) as tmp,open(os.devnull,'w') as sink:
  workspaces=[]
  for i,c in enumerate(cases):
   ws=EpistemicWorkspace(Path(tmp)/f'c{i}.db',secrets.token_bytes(32),f'c{i}')
   workspaces.append(ws)
  try:
   # Warmup and enable lazy imports before measurement, same case for both.
   with contextlib.redirect_stdout(sink):answer(cases[0]['sentences'],cases[0]['question'],ctx,old,model,workspaces[0])
   ref={}
   # Four complete passes, balanced A-B-B-A order; no cache retained between calls.
   for phase,kind in enumerate(('baseline','optimized','optimized','baseline')):
    if kind=='optimized':install()
    else:uninstall()
    sequence=list(range(len(cases)));random.Random(566+phase).shuffle(sequence)
    for i in sequence:
     c=cases[i];t=time.perf_counter_ns()
     with contextlib.redirect_stdout(sink):o,d=answer(c['sentences'],c['question'],ctx,old,model,workspaces[i],prompt=c.get('prompt'))
     elapsed=(time.perf_counter_ns()-t)/1e6
     if kind=='optimized':clear()
     data[kind].append(elapsed)
     k=(o.get('answer'),o.get('citation'))
     if i in ref and ref[i]!=k:raise AssertionError(('OUTPUT_PARITY',c['id']))
     ref[i]=k
    print('PHASE',phase,kind,'mean',round(statistics.mean(data[kind][-80:]),4),'median',round(statistics.median(data[kind][-80:]),4),file=sys.__stdout__,flush=True)
  finally:
   uninstall()
   for ws in workspaces:ws.close()
 crypto.close()
 def summarize(x):return {'n':len(x),'mean_ms':round(statistics.mean(x),4),
             'median_ms':round(statistics.median(x),4),
             'p95_ms':round(sorted(x)[int(.95*(len(x)-1))],4)}
 result={'experimental':'same-process ABBA, warm interpreter, randomized per phase, 80 cases x4',
   'baseline':summarize(data['baseline']),'optimized':summarize(data['optimized']),
   'output_mismatches':changed,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
   'hardware_backend':'CPU; no CUDA/Torch semantic kernels'}
 result['mean_speedup_percent']=round(100*(1-result['optimized']['mean_ms']/result['baseline']['mean_ms']),3)
 (P/'performance_v66.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2),file=sys.__stdout__,flush=True)
E.A.A.verify_receipts=run;sys.argv.append('--verify')
with open(os.devnull,'w') as sink:
 with contextlib.redirect_stdout(sink):E.A.A.main()
