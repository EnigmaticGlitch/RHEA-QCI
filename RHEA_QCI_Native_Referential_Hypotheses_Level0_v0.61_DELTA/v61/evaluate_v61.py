"""RHEA-QCI v0.61 reproducible evaluation; parent source read-only.

Run only in restored archive hierarchy via original audit_v56 bootstrap.
The v60 holdout was previously exposed; never label it new independent data.
"""
from __future__ import annotations
import sys,pathlib,os,json,hashlib,time,statistics,resource,contextlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
from hashlib import sha256

def readj(p):return json.loads(p.read_text())
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(p):return sha256(p.read_bytes()).hexdigest()
def cases(mode):
 if mode=='development':return readj(P/'development_v61.json')
 if mode=='regression':return [r['case'] for r in A.read('replay_v56.json')]
 if mode=='exposed_holdout':return readj(P.parent/'v60/holdout_v60.json')['cases']
 if mode=='exposed_natural':return readj(P.parent/'v58/natural_holdout_v59.json')['cases']
 raise ValueError(mode)
def check(c,r):
 acc=c.get('accepted')
 if acc is not None:return [r.get('answer'),r.get('citation')] in acc if acc else r.get('answer') is None
 return r.get('answer')==c.get('expected') and (c.get('gold') is None or r.get('citation') in c['gold'])

def run():
 from probe_v61 import configure,answer
 from referential_hypotheses_v61 import from_selected
 from level_zero_controller_v61 import LevelZeroController
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 from cryptography.exceptions import InvalidTag
 mode=sys.argv[sys.argv.index('--mode')+1]
 start=int(sys.argv[sys.argv.index('--start')+1]) if '--start' in sys.argv else 0
 data=cases(mode)
 stop=int(sys.argv[sys.argv.index('--stop')+1]) if '--stop' in sys.argv else len(data)
 assert 0<=start<stop<=len(data)
 check_hash=sha(P/'development_v61.json')
 assert (P/'development_v61.sha256').read_text().strip()==check_hash
 hashes={name:sha(P/name) for name in ('referential_hypotheses_v61.py','probe_v61.py','level_zero_controller_v61.py')}
 parenthashes={name:sha(P.parent/name) for name in ('v60/referent_proposition_v60.py','v59/compositional_span_v59.py','v58/native_meaning_graph_v58.py')}
 v60_rows={}
 if mode=='regression':
  for x,y in ((0,1200),(1200,2400),(2400,3500),(3500,4518)):
   for row in readj(P.parent/f'v60/runs_v60/regression_{x:04d}_{y:04d}.json'):v60_rows[row['index']]=row
  assert len(v60_rows)==4518
 elif mode=='exposed_holdout':
  for row in readj(P.parent/'v60/runs_v60/frozen_holdout_0000_0037.json'):v60_rows[row['index']]=row
 elif mode=='exposed_natural':
  for row in readj(P.parent/'v60/runs_v60/exposed_natural_0000_0025.json'):v60_rows[row['index']]=row
 crypto=RHEACryptoMethod();key=P.parent/'RHEA_v61_Receipt_Key.bin'
 if not key.exists():
  fd=os.open(key,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  with os.fdopen(fd,'wb') as f:f.write(crypto._root)
 else:crypto._root=key.read_bytes()
 assert key.stat().st_size==32
 with open(os.devnull,'w') as silence:
  with contextlib.redirect_stdout(silence):ctx=configure()
 rows=[];receipts=[];times=[];ablation={}
 if mode=='development':ablation={'parent':0,'coref_only':0,'definitions_only':0,'combined':0}
 for i in range(start,stop):
  c=data[i];ss,q=c['sentences'],c['question']
  # Reuse exact prompt ingress for v56 historical Context:/Question: cases.
  prompt=c.get('prompt')
  if prompt:
   from semantic_investigation import core
   try:ss,q=core.split_prompt(prompt)
   except ValueError:pass
  t=time.perf_counter_ns()
  with open(os.devnull,'w') as silence:
   with contextlib.redirect_stdout(silence):prior,after,tr=answer(ss,q,ctx,prompt=prompt)
  dur=(time.perf_counter_ns()-t)/1e6
  times.append(dur)
  if i in v60_rows:
   archived=v60_rows[i]
   assert (prior['answer'],prior['citation'])==(archived['answer'],archived['citation']),('parent drift',i,prior,archived)
  before,afterok=check(c,prior),check(c,after)
  changed=(prior.get('answer'),prior.get('citation'))!=(after.get('answer'),after.get('citation'))
  if changed:
   assert prior['answer'] is None and after['answer'] is not None,('forbidden parent mutation',i)
   assert after['answer'] in ss[after['citation']],('no source witness',i)
   trace=after.get('trace') or []
   assert trace and trace[-1].get('local_roots') and trace[-1].get('local_roots')==trace[-1].get('parent_roots'),('PMR gate missing',i)
  # Measure method ablations using EXACT same parent output and PMR gate.
  if mode=='development':
   from semantic_investigation import core
   N,M,m,root,E,T,R=ctx
   allow=tr['allowed']
   for method,args in [('coref_only',dict(with_coref=True,with_definitions=False)),('definitions_only',dict(with_coref=False,with_definitions=True))]:
    with open(os.devnull,'w') as silence:
     with contextlib.redirect_stdout(silence): r,_=from_selected(root,ss,q,prior,bounds=E.bounds,graph=E.graph,gate=core.gate,can_enter=allow,**args)
    ablation[method]+=int(check(c,r))
   ablation['parent']+=int(before);ablation['combined']+=int(afterok)
  row=dict(index=i,id=c['id'],family=c.get('family',c.get('origin','regression')),
   question_sha256=sha256(q.encode()).hexdigest(),source_sha256=[sha256(s.encode()).hexdigest() for s in ss],
   before_answer=prior.get('answer'),before_citation=prior.get('citation'),after_answer=after.get('answer'),after_citation=after.get('citation'),
   before_correct=bool(before),after_correct=bool(afterok),changed=changed,state=tr['v61']['state'],
   hypotheses=len(tr['v61'].get('hypotheses',[])),ambiguities=len(tr['v61'].get('ambiguities',[])),
   elapsed_ms=round(dur,5),source_code_sha256=hashes)
  raw=canonical(row);b=crypto.seal(raw,context=f'v61/{mode}/{i}',purpose='semantic-audit')
  assert crypto.open(b,context=f'v61/{mode}/{i}',purpose='semantic-audit')==raw
  rows.append(row);receipts.append(b.hex())
  if (i-start+1)%250==0:print('PROGRESS',mode,i+1,'/',stop,flush=True)
 crypto.close()
 folder=P/'runs_v61';folder.mkdir(exist_ok=True)
 name=f'{mode}_{start:04d}_{stop:04d}'
 (folder/(name+'.json')).write_text(json.dumps(rows,indent=2,ensure_ascii=False,allow_nan=False))
 (folder/(name+'.sealed.json')).write_text(json.dumps(receipts,indent=None))
 summary=dict(mode=mode,range=[start,stop],records=len(rows),before_correct=sum(r['before_correct'] for r in rows),after_correct=sum(r['after_correct'] for r in rows),
  new_correct=sum(not r['before_correct'] and r['after_correct'] for r in rows),lost_correct=sum(r['before_correct'] and not r['after_correct'] for r in rows),
  newly_wrong=[r['index'] for r in rows if r['changed'] and not r['after_correct']],changed=sum(r['changed'] for r in rows),
  new_unsupported=[r['index'] for r in rows if r['changed'] and r['after_answer'] is not None and not r['after_correct']],
  median_ms=round(statistics.median(times),5),mean_ms=round(statistics.mean(times),5),p95_ms=round(sorted(times)[int(.95*(len(times)-1))],5),
  peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,codehashes=hashes,parenthashes=parenthashes,ablation=ablation)
 (folder/(name+'.summary.json')).write_text(json.dumps(summary,indent=2,ensure_ascii=False))
 print('SUMMARY',json.dumps({k:v for k,v in summary.items() if k not in ('codehashes','parenthashes')},indent=2),flush=True)

if __name__=='__main__':
 A.A.verify_receipts=run
 sys.argv.append('--verify')
 A.A.main()
