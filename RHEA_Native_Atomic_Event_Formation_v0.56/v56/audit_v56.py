"""Compare native event formation variants and verify the selected frozen build."""
import sys,os,pathlib,json,hashlib,time,collections,statistics,contextlib,io
P=pathlib.Path(__file__).resolve().parent;F=P.parent/'v55'
sys.path.insert(0,str(F))
import audit_v55 as A
from capture_cases import capture
read=lambda n:json.loads((P/n).read_text())
old=lambda n:json.loads((F/n).read_text())
def dump(n,x): (P/n).write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def load_books():
 import clause_event_ownership as M,temporal_alignment as T,semantic_normalization as N,operator_induction as O,clause_anchoring as C,relational_induction as R,semantic_induction as I
 model=old('induced_rules_v55.json')
 I.BOOK=tuple(I.Rule(**dict(r,q=tuple(r['q']),s=tuple(r['s']),evidence=tuple(r['evidence']))) for r in model['rules'])
 R.BOOK=tuple(R.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model['relational_rules'])
 C.BOOK=tuple(C.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model['clause_rules'])
 O.BOOK=tuple(O.Learned(**dict(r,supports=tuple(r['supports']))) for r in model['operator_rules'])
 N.BOOK=tuple(N.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model['normalization_rules'])
 T.BOOK=tuple(T.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model['temporal_alignment_rules'])
 M.BOOK=tuple(M.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model['clause_event_ownership_rules'])
 return M
def normalize(e,family):
 return dict(family=family,id=e['id'],sentences=e['sentences'],question=e['question'],expected=e['accepted'][0][0] if e['accepted'] else None,gold=sorted({j for _,j in e['accepted']}) if e['accepted'] else None,accepted=e['accepted'],prompt=None)
def correct(c,r):
 a=c['accepted']
 if a is not None:return [r['answer'],r['citation']] in a if a else r['answer'] is None
 return r['answer']==c['expected'] and (c['gold'] is None or r['citation'] in c['gold'])
def summary(rows,which):
 pos=[r for r in rows if r['case']['expected'] is not None];neg=[r for r in rows if r['case']['expected'] is None]
 times=[r[which]['ms'] for r in rows]
 return dict(total=len(rows),positive=len(pos),negative=len(neg),correct=sum(r[which]['correct'] for r in rows),cited=sum(r[which]['correct'] for r in pos),wrong_positive=sum(r[which]['answer'] is not None and not r[which]['correct'] for r in pos),unsupported=sum(r[which]['answer'] is not None for r in neg),lost=sum(r['base']['correct'] and not r[which]['correct'] for r in rows),gained=sum(not r['base']['correct'] and r[which]['correct'] for r in rows),mean_ms=round(statistics.mean(times),4) if times else 0,p95_ms=round(sorted(times)[min(len(times)-1,int(.95*len(times)))],4) if times else 0)
def result(c,r,ms):
 return dict(answer=r['answer'],citation=r['citation'],reason=r['reason'],correct=correct(c,r),ms=ms,native=r.get('native'),roots=[dict(values=t.get('values'),roots=t.get('roots'),local_roots=t.get('local_roots'),parent_roots=t.get('parent_roots')) for t in r.get('trace',[])],withheld=r.get('withheld'),atomic_route_state=r.get('atomic_route_state'),atomic_proof=bool(r.get('atomic_event_trace')),proof=(r.get('atomic_event_trace') or {}).get('history',[{}])[-1].get('selected') if (r.get('atomic_event_trace') or {}).get('history') else None)
def setup():
 import atomic_event_formation as N
 from dataclasses import asdict
 from segmented_substrate import canonical
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 M=load_books();root=pathlib.Path.cwd()
 # Verify exact frozen parent model using separately stored v55 key, if present.
 if (F/'RHEA_v55_Receipt_Key.bin').exists():
  crypto=RHEACryptoMethod();crypto._root=(F/'RHEA_v55_Receipt_Key.bin').read_bytes()
  assert crypto.open((F/'induced_model_v55.bin').read_bytes(),context='v55/model',purpose='semantic-model')==canonical(old('induced_rules_v55.json'));crypto.close()
 modes={}
 for mode in N.MODES:
  m=N.make(mode);modes[mode]=m
 return N,M,modes,root

def run():
 from dataclasses import asdict
 from segmented_substrate import canonical
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 N,M,modes,root=setup()
 action='verify' if '--verify-only' in sys.argv else 'compare' if '--compare' in sys.argv else 'replay'
 base_cases=capture(A,root);print('CAPTURED',len(base_cases),flush=True)
 if action=='verify':
  crypto=RHEACryptoMethod();crypto._root=(P/'RHEA_v56_Receipt_Key.bin').read_bytes()
  from cryptography.exceptions import InvalidTag
  m=read('selected_manifest_v56.json')
  for n,h in m['hashes'].items():assert sha(P/n)==h,n
  records=read('replay_v56.json');packets=read('receipts_v56.json');assert len(records)==len(packets)
  for i,(r,b) in enumerate(zip(records,packets)):
   assert crypto.open(bytes.fromhex(b),context=f'v56/{i}',purpose='semantic-audit')==canonical(r)
  for n,ctx in [('variant_comparison_v56.json','variants'),('output_trace_v56.json','output-trace'),('selected_manifest_v56.json','selected-manifest'),('summary_v56.json','summary')]:
   assert crypto.open((P/(n.replace('.json','.bin'))).read_bytes(),context='v56/'+ctx,purpose='semantic-diagnostics')==canonical(read(n))
  bad=bytearray(bytes.fromhex(packets[0]));bad[-1]^=1
  for b,ctx in ((bytes(bad),'v56/0'),(bytes.fromhex(packets[0]),'v56/wrong')):
   try:crypto.open(b,context=ctx,purpose='semantic-audit')
   except InvalidTag:pass
   else:raise ValueError('integrity failure')
  crypto.close();print('VERIFIED',len(records), 'receipts',flush=True);return
 if action=='compare':
  train=old('training_v44.json')+old('ownership_seed_v55.json')+[z for z in read('seed_v56.json') if z['family'] not in ('late-contradiction','hard-block-related')]
  models={}
  for name,m in modes.items():
   if name=='delimiter':m.BOOK=tuple(m.Rule(**dict(asdict(r))) for r in M.BOOK);stats={'inherited':True};rejected=[]
   elif name=='typed-route':
    other=modes['hard-block'];m.BOOK=tuple(m.Rule(**dict(asdict(r))) for r in other.BOOK);stats=models['hard-block']['stats'];rejected=models['hard-block']['rejected']
   else:m.BOOK,stats,rejected=m.fit(root,train)
   models[name]=dict(rules=[asdict(r) for r in m.BOOK],stats=stats,rejected=rejected)
   print('FIT',name,stats,[(r.key,len(r.supports),r.human_support) for r in m.BOOK],flush=True)
  dump('variant_rulebooks_v56.json',models)
  cases=[normalize(z,'new-controls') for z in read('controls_v56.json')]+[normalize(z,'adversarial') for z in read('adversarial_v56.json')]
  cases+= [normalize(z,'natural-development') for z in old('natural_challenge_v55.json')]+[normalize(z,'exhausted-human') for z in old('external_holdout_v55.json')]+[normalize(z,'recovered-negatives') for z in old('recovered_negative_holdout_v55.json')]
  cases+= [dict(c,family='v55-controls') for c in base_cases if c['family'].startswith('ownership-')]
  # Explicit native-answer through exact public envelope, plus a nested
  # in-context delimiter and malformed negative. Independent of score tuning.
  checks=[('answer','Context:\nThe Aster Society built the gallery in 1931.\nQuestion: When did the Aster Society build the gallery?','1931',0),('actor-swap','Context:\nThe Aster Society built the gallery in 1931.\nQuestion: When did the gallery build the Aster Society?',None,None),('nested','Context:\nMaya reported “Owen said ‘Question: When did Iris hire Luca?’”\nIris hired Luca in 2002.\nQuestion: When did Iris hire Luca?','2002',1),('compound','Context:\nIn 1931, the Aster Society built the gallery; but in 1942, the Kiva Trust repaired the archive.\nQuestion: When did the Kiva Trust repair the archive?','1942',0)]
  traces=[]
  original=N.core.gate
  for label,prompt,val,idx in checks:
   calls=[]
   def gate(root,timeline,reason,sentences,question):
    r=original(root,timeline,reason,sentences,question);calls.append(dict(reason=reason,timeline=[[dict(value=x['value'],citation=x['citation']) for x in row] for row in timeline],answer=r['answer'],citation=r['citation'],native=r.get('native'),trace=r.get('trace')));return r
   N.core.gate=gate
   try:
    r=M.answer_prompt(root,prompt);calls0=list(calls);calls.clear()
    r1=N.answer_prompt(root,modes['delimiter'],prompt)
   finally:N.core.gate=original
   traces.append(dict(label=label,prompt=prompt,expected=val,expected_citation=idx,base=r,delimiter=r1,base_gate_calls=calls0,delimiter_gate_calls=calls))
  # Gate diagnostic: actual raw timeline for each previously unanswered item,
  # not a gold-forced artificial candidate. No trust threshold is changed.
  rows=[]
  for j,c in enumerate(cases):
   ss,q=c['sentences'],c['question'];start=time.perf_counter_ns();base=M.answer(root,ss,q);ms=(time.perf_counter_ns()-start)/1e6
   row=dict(case=c,base=result(c,base,ms),route=N.route_state(ss,q,base))
   row['output-contract']=result(c,N.output_contract(ss,q,base),ms)
   for name,m in modes.items():
    start=time.perf_counter_ns();r=N.apply(root,m,ss,q,base,name=='typed-route');extra=(time.perf_counter_ns()-start)/1e6
    row[name]=result(c,r,ms+extra)
   if c['family']=='exhausted-human':
    ps,ws,_,work=M.proposals(ss,q,None);tl,tr=M.solve(ss,q);row['base_shadow']=dict(plans=len(ps),raw=len(ws),compound=work['compounds'],candidate_timeline=[len(t) for t in tl])
   rows.append(row)
   if (j+1)%100==0:print('COMPARE',j+1,len(cases),flush=True)
  g={f:{m:summary([r for r in rows if r['case']['family']==f],m) for m in ('base','output-contract')+N.MODES} for f in sorted({c['family'] for c in cases})}
  dump('output_trace_v56.json',traces);dump('variant_comparison_v56.json',dict(groups=g,rows=rows))
  print(json.dumps(g,indent=2),flush=True);return
 selected=read('selected_manifest_v56.json');name=selected['mode'];m=modes[name]
 for n,h in selected['hashes'].items():assert sha(P/n)==h,n
 book=read('variant_rulebooks_v56.json')[name]['rules'];m.BOOK=tuple(m.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in book)
 # Full replay of all inherited cases plus recovered negatives and natural
 # challenge; then fresh held-out positives, as a distinct evaluation phase.
 ref=old('results_v55.json')['results'];cases=base_cases+[normalize(z,'recovered-negatives') for z in old('recovered_negative_holdout_v55.json')]+[normalize(z,'natural-development') for z in old('natural_challenge_v55.json')]+[normalize(z,'new-controls') for z in read('controls_v56.json')]+[normalize(z,'adversarial') for z in read('adversarial_v56.json')]
 fresh=read('fresh_v56.json');fm=read('fresh_manifest_v56.json')
 assert len(fresh)==fm['answerable']+fm['unanswerable'] and sha(P/'fresh_v56.json')==fm['cases_sha256']
 rows=[];crypto=RHEACryptoMethod();key=crypto._root
 (P/'RHEA_v56_Receipt_Key.bin').write_bytes(key);os.chmod(P/'RHEA_v56_Receipt_Key.bin',0o600)
 packets=[];changes=[]
 for j,c in enumerate(cases+[normalize(z,'fresh-human') for z in fresh]):
  if j==len(cases):
   # Independent fresh cases only executed once after all development gates.
   assert all(not r['base']['correct'] or r['selected']['correct'] for r in rows),'regression gate'
   assert all(r['selected']['answer'] is None for r in rows if r['case']['expected'] is None),'negative gate'
   print('DEVELOPMENT GATE PASSED',len(rows),flush=True)
  ss,q=c['sentences'],c['question'];start=time.perf_counter_ns()
  base=M.answer_prompt(root,c['prompt']) if c['prompt'] is not None else M.answer(root,ss,q)
  ms=(time.perf_counter_ns()-start)/1e6
  start=time.perf_counter_ns()
  if c['prompt'] is not None:
   try:ss2,q2=N.core.split_prompt(c['prompt']);r=N.apply(root,m,ss2,q2,base,name=='typed-route')
   except ValueError:r=base
  else:r=N.apply(root,m,ss,q,base,name=='typed-route')
  extra=(time.perf_counter_ns()-start)/1e6
  row=dict(case=c,base=result(c,base,ms),selected=result(c,r,ms+extra));rows.append(row)
  if j<len(ref):
   assert (base['answer'],base['citation'],row['base']['correct'])==(ref[j]['answer'],ref[j]['citation'],ref[j]['correct']),(j,c,base,ref[j])
  if row['base']['answer']!=row['selected']['answer'] or row['base']['citation']!=row['selected']['citation']:changes.append(j)
  if row['selected']['proof']:
   assert m.restore(row['selected']['proof'],ss if c['prompt'] is None else ss2,q if c['prompt'] is None else q2)==(ss if c['prompt'] is None else ss2)[r['citation']]
  raw=canonical(row);ct=crypto.seal(raw,context=f'v56/{j}',purpose='semantic-audit');assert crypto.open(ct,context=f'v56/{j}',purpose='semantic-audit')==raw;packets.append(ct.hex())
  if (j+1)%500==0:print('REPLAY',j+1,flush=True)
 g={f:{m:summary([r for r in rows if r['case']['family']==f],m) for m in ('base','selected')} for f in ('fresh-human','new-controls','adversarial','natural-development','recovered-negatives')}
 g['inherited']={k:summary(rows[:len(ref)],k) for k in ('base','selected')};g['all']={k:summary(rows,k) for k in ('base','selected')}
 import resource
 out=dict(mode=name,groups=g,changed=changes,receipt_count=len(rows),peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 dump('replay_v56.json',rows);dump('receipts_v56.json',packets);dump('summary_v56.json',out)
 for n,ctx in [('variant_comparison_v56.json','variants'),('output_trace_v56.json','output-trace'),('selected_manifest_v56.json','selected-manifest'),('summary_v56.json','summary')]:
  raw=canonical(read(n));ct=crypto.seal(raw,context='v56/'+ctx,purpose='semantic-diagnostics');assert crypto.open(ct,context='v56/'+ctx,purpose='semantic-diagnostics')==raw;(P/n.replace('.json','.bin')).write_bytes(ct)
 crypto.close();print(json.dumps(out,indent=2),flush=True)
if __name__=='__main__':
 A.verify_receipts=run
 if '--verify' not in sys.argv:sys.argv.append('--verify')
 A.main()
