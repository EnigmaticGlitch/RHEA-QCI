"""Verify all archived decision receipts, code snapshots, model and source scores."""
from pathlib import Path
import sys,os,json,hashlib,contextlib,collections
P=Path(__file__).resolve().parent
for d in ('v56','v61','v62'):sys.path.insert(0,str(P.parent/d))
import audit_v56 as A
from evaluate_v62 import check,data_for,sha
FINAL=('regression_final','development_final','audit_final','legacy_final','prospective_final','controls_final','stress_recursive','fresh_final')
def read(p):return json.loads(p.read_text())
def run():
 from probe_v63 import configure
 configure()
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 from typed_structure_v62 import canonical,load_authenticated
 from cryptography.exceptions import InvalidTag
 from semantic_investigation import core
 old=RHEACryptoMethod();old._root=(P.parent/'RHEA_v62_Receipt_Key.bin').read_bytes()
 frozen=read(P/'freeze_v63.json');model=load_authenticated(P.parent/'v62/model_v62.json',old,expected_id=frozen['model_id']);old.close()
 assert sha(P.parent/'v62/model_v62.json')==frozen['model_sha256']
 assert sha(P/'prospective_v63.json')==frozen['prospective_sha256']==(P/'prospective_v63.sha256').read_text().strip()
 assert all(sha(P/n)==h for n,h in frozen['code_sha256'].items())
 crypto=RHEACryptoMethod();crypto._root=(P.parent/'RHEA_v63_Receipt_Key.bin').read_bytes()
 results={};all_records=0;sample=None;chain_checks=0;combined=collections.Counter()
 parent_runs={'regression':'regression_final','development':'development_final','audit':'audit_final','legacy':'legacy_final','prospective':'prospective_final'}
 cache={}
 for d in sorted((P/'runs_v63').iterdir()):
  if not (d/'summary.json').exists():continue
  meta=read(d/'summary.json');rows=read(d/'records.json');packets=read(d/'receipts.sealed.json')
  start,stop=meta['range'];assert len(rows)==len(packets)==stop-start==meta['records']
  choices=[P,P/'development_history/pilot',P/'development_history/refined']
  assert any(all(sha(p/n)==h for n,h in meta['code_sha256'].items()) for p in choices),d.name
  if d.name in FINAL:assert meta['code_sha256']==frozen['code_sha256'],d.name
  mode=meta['mode']
  if mode not in cache:
   cache[mode]=read(P/'controls_v63.json') if mode=='controls' else read(P/'stress_v63.json') if mode=='stress' else read(P/'prospective_v63.json') if mode=='fresh' else data_for(mode)
  data=cache[mode]
  prior_arch=read(P.parent/'v62/runs_v62'/parent_runs[mode]/'records.json') if mode in parent_runs else None
  totals=collections.Counter()
  for i,(row,packet) in enumerate(zip(rows,packets),start):
   c=data[i];assert row['index']==i and row['id']==c['id']
   assert row['code_sha256']==meta['code_sha256'] and row['model_id']==model['model_id']
   ss,q=c['sentences'],c['question']
   if c.get('prompt'):
    try:ss,q=core.split_prompt(c['prompt'])
    except ValueError:pass
   assert row['source_hashes']==[hashlib.sha256(s.encode()).hexdigest() for s in ss] and row['question_hash']==hashlib.sha256(q.encode()).hexdigest()
   ctx=f'v63/{d.name}/{i}';raw=bytes.fromhex(packet)
   assert crypto.open(raw,context=ctx,purpose='semantic-audit')==canonical(row),(d.name,i)
   if sample is None:sample=(raw,ctx)
   if prior_arch:
    assert row['parent']==prior_arch[i]['parent'],(d.name,i,'v61 drift')
    assert all(row['v62'][k]==prior_arch[i]['methods']['typed'][k] for k in ('answer','citation','correct')),(d.name,i,'v62 drift')
   for name,r in [('parent',row['parent']),('v62',row['v62'])]+list(row['methods'].items()):
    assert r['correct']==check(c,r),(d.name,i,name)
   a,b,o=row['parent'],row['v62'],row['methods']['dependency']
   diag=row['diagnostics']['dependency']
   if 'native_trace' in diag:
    tr=diag['native_trace'];assert len(tr)>=2
    assert all(t['local_roots'] and t['local_roots']==t['parent_roots'] for t in tr)
    assert len({tuple(t['local_roots']) for t in tr})==len(tr)
    assert tr[-1]['support']==[o['citation']] and tr[-1]['values'][0]==o['answer']
    chain_checks+=1
   positive=row['positive']
   totals.update(records=1,positives=int(positive),negatives=int(not positive),parent_correct=int(a['correct']),v62_correct=int(b['correct']),selected_correct=int(o['correct']),parent_cited_correct=int(positive and a['correct']),v62_cited_correct=int(positive and b['correct']),selected_cited_correct=int(positive and o['correct']),parent_unsupported=int(not positive and a['answer'] is not None),v62_unsupported=int(not positive and b['answer'] is not None),selected_unsupported=int(not positive and o['answer'] is not None),selected_wrong_positive=int(positive and o['answer'] is not None and not o['correct']),new_correct=int(not a['correct'] and o['correct']),lost_correct=int(a['correct'] and not o['correct']),lost_vs_v62=int(b['correct'] and not o['correct']),newly_wrong_emissions=int((a['answer'],a['citation'])!=(o['answer'],o['citation']) and o['answer'] is not None and not o['correct']))
  assert totals['selected_correct']==meta['methods']['dependency']['correct']
  assert totals['parent_correct']==meta['methods']['parent']['correct']
  assert totals['v62_correct']==meta['methods']['v62']['correct']
  results[d.name]=dict(totals);all_records+=len(rows)
  if d.name in FINAL:combined.update(totals)
 assert set(FINAL)<=results.keys()
 assert results['regression_final']['records']==4518
 loc=read(P/'failure_localization_v63.json')
 assert crypto.open((P/'failure_localization_v63.sealed.bin').read_bytes(),context='v63/localization',purpose='semantic-audit')==canonical(loc)
 controller=read(P/'controller_v63.json')
 assert controller['ledger_verified'] and len(controller['records'])==5
 assert crypto.open((P/'controller_v63.sealed.bin').read_bytes(),context='v63/controller-demo',purpose='semantic-audit')==canonical(controller)
 prev=None
 for r in controller['records']:
  state=dict(r['state']);digest=state.pop('digest')
  assert state['previous_digest']==prev and hashlib.sha256(canonical(state)).hexdigest()==digest
  prev=digest
 packet,ctx=sample;tampered=bytearray(packet);tampered[-1]^=1;checks=0
 for blob,context,purpose in ((bytes(tampered),ctx,'semantic-audit'),(packet,ctx+'-bad','semantic-audit'),(packet,ctx,'wrong-purpose')):
  try:crypto.open(blob,context=context,purpose=purpose)
  except InvalidTag:checks+=1
  else:raise AssertionError('receipt tamper bypass')
 crypto.close()
 result=dict(status='verified',frozen_model_id=model['model_id'],final_runs=list(FINAL),final_decisions=dict(combined),all_authenticated_decision_receipts=all_records,final_authenticated_decision_receipts=combined['records'],superseded_pilot_receipts=all_records-combined['records'],native_revision_chain_trace_checks=chain_checks,controller_bundle_authenticated=True,localization_bundle_authenticated=True,controller_steps=5,receipt_tamper_context_purpose_rejections=checks,runs=results,freeze_code_sha256=frozen['code_sha256'],prospective_sha256=frozen['prospective_sha256'])
 (P/'verification_v63.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2),file=sys.__stdout__,flush=True)
if __name__=='__main__':
 A.A.verify_receipts=run;sys.argv.append('--verify')
 with open(os.devnull,'w') as sink:
  with contextlib.redirect_stdout(sink):A.A.main()
