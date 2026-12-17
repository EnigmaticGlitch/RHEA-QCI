"""Exact frozen v0.64.1 replay, gated through v0.65.1 + v0.66 candidate.

Run only under the resource governor. Writes one finite, non-overwriting segment
with separate authenticated encrypted receipts and raw reproducible decisions.
"""
from __future__ import annotations
from pathlib import Path
import contextlib,hashlib,json,os,resource,secrets,statistics,sys,tempfile,time,argparse
P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('RHEA_RESTORED_ROOT', str(P.parent))).resolve()
sys.path[:0]=[str(P),str(ROOT/'v65_1'),str(ROOT/'v65'),str(ROOT/'v64')]
import evaluate_v64 as E
SETS=[('regression_scheduler','regression'),('development_scheduler','development'),
      ('audit_scheduler','audit'),('legacy_scheduler','legacy'),
      ('prospective_scheduler','prospective'),('v63_controls_scheduler','v63_controls'),
      ('v63_stress_scheduler','v63_stress'),('v63_fresh_scheduler','v63_fresh'),
      ('controls_scheduler','controls'),('stress_scheduler','stress'),
      ('fresh_scheduler','fresh'),('fresh_scheduler_scheduler','fresh_scheduler')]

def sha(x):return hashlib.sha256(x.encode('utf-8')).hexdigest()
def read_model(key):
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 from typed_structure_v62 import canonical
 from compositional_induction_v66 import verify_model
 x=json.loads((P/'model_v66.json').read_text())
 crypto=RHEACryptoMethod();crypto._root=key
 try:
  raw=crypto.open((P/'model_v66.sealed.bin').read_bytes(),context='v66/model/'+x['model_id'],purpose='semantic-model')
  if raw!=canonical(x):raise ValueError('Model ciphertext/payload disagreement')
  verify_model(x)
 finally:crypto.close()
 return x

def run(args):
 from probe_v66 import answer
 from code_optimization_v66 import install,stats
 from workspace_v651 import EpistemicWorkspace
 from typed_structure_v62 import canonical
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 ctx,old,model,crypto=E.setup()
 model_key=Path(args.model_key_file).read_bytes();audit_key=Path(args.audit_key_file).read_bytes()
 if len(model_key)!=32 or len(audit_key)!=32:raise ValueError('Exact 32-byte keys required')
 learned=read_model(model_key)
 code_sha={name:hashlib.sha256((P/name).read_bytes()).hexdigest() for name in ('probe_v66.py','compositional_induction_v66.py','code_optimization_v66.py')}
 receipt_crypto=RHEACryptoMethod();receipt_crypto._root=audit_key
 install()
 root=ROOT/'v64'/'runs_v64'
 n=0;offset_count=0;changed=0;lost=0;newwrong=0;gained=0;correct=0;original_correct=0
 raw=[];sealed=[];timings=[];byset={}
 out_dir=P/'replay_segments';out_dir.mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='rhea-v66-inherited-') as tmp,open(os.devnull,'w') as sink:
  begun=time.perf_counter()
  for frozen_name,mode in SETS:
   cases=E.cases(mode)
   archived=json.loads((root/frozen_name/'records.json').read_text())
   if len(cases)!=len(archived):raise ValueError('Archived fixture cardinality drift')
   set_count=0
   for idx,(case,prev) in enumerate(zip(cases,archived)):
    if offset_count<args.offset:
     offset_count+=1
     continue
    if n==args.limit:break
    if prev['id']!=case['id'] or prev['index']!=idx:raise ValueError('Frozen fixture identity drift')
    key=secrets.token_bytes(32)
    with EpistemicWorkspace(Path(tmp)/f'c{n}.db',key,scope=f'v66-inherited-{args.offset+n}') as ws:
     t=time.perf_counter_ns()
     with contextlib.redirect_stdout(sink):got,diag=answer(case['sentences'],case['question'],ctx,old,model,ws,composition_model=learned,prompt=case.get('prompt'))
     elapsed=(time.perf_counter_ns()-t)/1e6
    expected=prev['methods']['native'];was=bool(expected['correct'])
    now=bool(E.check(case,got))
    a=(got.get('answer'),got.get('citation'));b=(expected['answer'],expected['citation'])
    changed+=a!=b;lost+=was and not now;newwrong+=a!=b and got.get('answer') is not None and not now
    gained+=not was and now;correct+=now;original_correct+=was
    record=dict(code_sha256=code_sha,global_index=args.offset+n,set=mode,id=case['id'],source_sha=[sha(s) for s in case['sentences']],
                question_sha=sha(case['question']),answer=got.get('answer'),citation=got.get('citation'),
                original_answer=expected['answer'],original_citation=expected['citation'],
                original_correct=was,candidate_correct=now,changed=bool(a!=b),
                composition=diag.get('compositional',False),reason=diag.get('composition_reason'),
                elapsed_ms=round(elapsed,4))
    packet=receipt_crypto.seal(canonical(record),context=f'v66/replay/{args.offset+n}',purpose='semantic-audit')
    if receipt_crypto.open(packet,context=f'v66/replay/{args.offset+n}',purpose='semantic-audit')!=canonical(record):
     raise ValueError('Receipt failed immediate verification')
    sealed.append(packet.hex());raw.append(record);timings.append(elapsed)
    set_count+=1;n+=1;offset_count+=1
    if n%100==0:print('PROGRESS',args.offset+n,'CHANGED',changed,'LOST',lost,'NEW_WRONG',newwrong,file=sys.__stdout__,flush=True)
   if set_count:byset[mode]=set_count
   if n==args.limit:break
 receipt_crypto.close();crypto.close()
 if n!=args.limit:raise ValueError('Requested range not populated')
 result=dict(version='0.66-experimental',code_sha256=code_sha,offset=args.offset,records=n,model_id=learned['model_id'],
    parent_reference='v0.64.1 archived native output, inherited replay previously verified at v0.65.1',
    changed_outputs=changed,lost_correct=lost,new_wrong_emissions=newwrong,gained_correct=gained,
    correct=correct,archived_correct=original_correct,by_set=byset,
    mean_ms=round(statistics.mean(timings),4),median_ms=round(statistics.median(timings),4),
    peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    elapsed_s=round(time.perf_counter()-begun,3),cache=stats(),
    interpretation='Frozen inherited reproducibility, not new independent semantic data')
 suffix=f'{args.offset}-{args.offset+n}'
 for fn,content in [(f'rows_v66_{suffix}.jsonl',''.join(json.dumps(v,separators=(',',':'))+'\n' for v in raw)),
                    (f'receipts_v66_{suffix}.jsonl',''.join(json.dumps(v)+'\n' for v in sealed)),
                    (f'summary_v66_{suffix}.json',json.dumps(result,indent=2)+'\n')]:
  path=out_dir/fn
  if path.exists():raise FileExistsError('Refusing to overwrite frozen segment: '+str(path))
  tmp=path.with_name(path.name+'.tmp');tmp.write_text(content);os.replace(tmp,path)
 print(json.dumps({k:v for k,v in result.items() if k!='cache'},indent=2),file=sys.__stdout__,flush=True)
 if lost or newwrong:raise AssertionError('Inherited correctness regression')

def entry():
 ap=argparse.ArgumentParser();ap.add_argument('--offset',type=int,required=True);ap.add_argument('--limit',type=int,required=True)
 ap.add_argument('--model-key-file',required=True);ap.add_argument('--audit-key-file',required=True)
 args=ap.parse_args()
 if not 0<=args.offset<5688 or not 1<=args.limit<=1024 or args.offset+args.limit>5688:raise ValueError('Invalid replay window')
 E.A.A.verify_receipts=lambda:run(args)
 sys.argv.append('--verify')
 with open(os.devnull,'w') as sink:
  with contextlib.redirect_stdout(sink):E.A.A.main()
if __name__=='__main__':entry()
