"""Single-subprocess cgroup governor with authenticated resumable v0.66 replay.

Uses unchanged v0.65.1 resource policy. Never allows SRE proxy to raise
memory budget. All source modules and historical checkpoints stay read-only.
"""
from __future__ import annotations
from pathlib import Path
import argparse,hashlib,json,os,secrets,sys,time
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('RHEA_RESTORED_ROOT',str(P.parent))).resolve()
sys.path.insert(0,str(ROOT/'v65_1'))
from runtime_governor_v651 import RuntimeGovernor,EncryptedRunJournal,exclusive_lock,run_child,ResourceVeto
P=Path(__file__).resolve().parent
OUT=P/'replay_segments';OUT.mkdir(exist_ok=True)

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def atomic(path,data):
 p=Path(path);tmp=p.with_name(p.name+'.tmp')
 with tmp.open('w') as f:json.dump(data,f,indent=2,sort_keys=True);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def derive_journal_key(master):
 return HKDF(algorithm=hashes.SHA256(),length=32,salt=None,info=b'RHEA-v66-resource-journal-only').derive(master)
def verify_resume(state,journal):
 if state['head']!=journal.head:raise ResourceVeto('Journal disagrees with resume manifest')
 n=state['start']
 for entry in state['segments']:
  if entry['start']!=n or entry['end']<=n:raise ResourceVeto('Noncontiguous segment window')
  suffix=f"{entry['start']}-{entry['end']}"
  for field,prefix,extension in [('summary_sha256','summary','json'),('rows_sha256','rows','jsonl'),('receipts_sha256','receipts','jsonl')]:
   file=OUT/f'{prefix}_v66_{suffix}.{extension}'
   if not file.is_file() or sha(file)!=entry[field]:raise ResourceVeto('Archived segment drift: '+str(file))
  n=entry['end']
 if state['next']!=n:raise ResourceVeto('Resume next has gap/overlap')

def discard_uncommitted(state):
 """Remove only uncommitted segment output after authenticated journal continuity.

 Called under the singleton worker lock, after verifying committed hashes;
 partial output from an interrupted child is never treated as a receipt.
 """
 next_offset=state['next']
 for prefix,ext in (('rows','jsonl'),('receipts','jsonl'),('summary','json')):
  for file in OUT.glob(f'{prefix}_v66_*.{ext}'):
   bounds=file.stem.removeprefix(prefix+'_v66_').split('-')
   if len(bounds)!=2 or not all(v.isdecimal() for v in bounds):
    raise ResourceVeto('Unexpected replay file name: '+str(file))
   a,b=map(int,bounds)
   if a>=next_offset and b>a:
    file.unlink()
   elif a<next_offset and not any(z['start']==a and z['end']==b for z in state['segments']):
    raise ResourceVeto('Uncommitted overlap with verified replay: '+str(file))
 for log in OUT.glob('.worker_*.log.tmp'):
  log.unlink()

def run(args):
 audit=Path(args.audit_key_file).read_bytes();model=Path(args.model_key_file).read_bytes()
 if len(audit)!=32 or len(model)!=32:raise ValueError('32-byte keys required')
 if args.total<1 or args.start<0 or args.start+args.total>5688:raise ValueError('Invalid total')
 with exclusive_lock(OUT/'.single_worker.lock'):
  journal=EncryptedRunJournal(OUT/'resource_journal_v66.sealed.jsonl',derive_journal_key(audit),'rhea-v66-replay')
  statefile=OUT/'resume_state_v66.json'
  if statefile.exists():
   state=json.loads(statefile.read_text())
   if (state['start'],state['total'])!=(args.start,args.total):raise ResourceVeto('Resume boundaries changed')
   verify_resume(state,journal)
   discard_uncommitted(state)
  else:
   if journal.count:raise ResourceVeto('Journal without resume manifest')
   state=dict(version='0.66-experimental',start=args.start,total=args.total,next=args.start,
              segments=[],head=journal.head,status='INCOMPLETE')
   atomic(statefile,state)
  gov=RuntimeGovernor(reserve_mib=args.reserve_mib,initial_worker_mib=args.worker_mib,
                       chunk_max=args.chunk_max,chunk_min=1)
  done=0
  while state['next']<state['start']+state['total']:
   if args.max_chunks and done>=args.max_chunks:break
   remaining=state['start']+state['total']-state['next']
   admission=gov.plan(remaining)
   if not admission.admit:raise ResourceVeto('Host memory admission veto: '+admission.reason)
   lo=state['next'];hi=lo+admission.chunk;suffix=f'{lo}-{hi}'
   log=OUT/f'.worker_{suffix}.log.tmp'
   argv=[sys.executable,str(P/'replay_worker_v66.py'),'--offset',str(lo),'--limit',str(hi-lo),
         '--model-key-file',args.model_key_file,'--audit-key-file',args.audit_key_file]
   try:
    measured=run_child(argv,governor=gov,log_path=log,timeout_s=args.timeout_s,poll_s=.07)
    filenames=[OUT/f'{prefix}_v66_{suffix}.{ext}' for prefix,ext in [('summary','json'),('rows','jsonl'),('receipts','jsonl')]]
    if not all(x.is_file() for x in filenames):raise ResourceVeto('Child output absent')
    summ=json.loads(filenames[0].read_text())
    if summ['records']!=hi-lo or summ['offset']!=lo or any(summ[k] for k in ('lost_correct','new_wrong_emissions')):
     raise ResourceVeto('Replay output failed semantic gate')
    if sum(1 for _ in filenames[1].open('rb'))!=hi-lo or sum(1 for _ in filenames[2].open('rb'))!=hi-lo:
     raise ResourceVeto('Incomplete decision/receipt rows')
    entry=dict(start=lo,end=hi,summary_sha256=sha(filenames[0]),rows_sha256=sha(filenames[1]),
               receipts_sha256=sha(filenames[2]),rss_mib=measured['peak_rss_mib'],
               child_seconds=measured['elapsed_s'],changed=summ['changed_outputs'],
               correct=summ['correct'])
    receipt=journal.append(dict(kind='COMPLETED_SEGMENT',entry=entry,log_hash=sha(log),measured=measured))
    state['segments'].append(entry);state['next']=hi;state['head']=receipt['head'];done+=1
    state['status']='COMPLETE' if hi==state['start']+state['total'] else 'INCOMPLETE'
    atomic(statefile,state)
    print('SEGMENT',lo,hi,'RSS_MiB',round(entry['rss_mib'],1),'correct',entry['correct'],'changed',entry['changed'],flush=True)
   finally:
    if log.exists():log.unlink()
  print(json.dumps(dict(next=state['next'],total=state['total'],segments=len(state['segments']),
        journal_head=state['head'],peak_rss_mib=max((v['rss_mib'] for v in state['segments']),default=0),
        total_worker_seconds=round(sum(v['child_seconds'] for v in state['segments']),3),
        status=state['status']),indent=2),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--model-key-file',required=True);ap.add_argument('--audit-key-file',required=True)
 ap.add_argument('--start',type=int,default=0);ap.add_argument('--total',type=int,default=5688)
 ap.add_argument('--chunk-max',type=int,default=512);ap.add_argument('--worker-mib',type=int,default=1536)
 ap.add_argument('--reserve-mib',type=int,default=640);ap.add_argument('--timeout-s',type=float,default=180)
 ap.add_argument('--max-chunks',type=int,default=0)
 run(ap.parse_args())
