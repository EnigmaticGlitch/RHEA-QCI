"""Complete/verify audit sealing in bounded chunks.
The original scoring audit emitted all rows/receipts before the aggregate
seal exceeded the CryptoMethod payload limit. Do not rerun/re-score them.
"""
import sys,json,hashlib,pathlib
import audit_v56 as A
P=A.P
NAMES=('variant_comparison_initial_v56.json','variant_comparison_type_v56.json','variant_comparison_v56.json','output_trace_v56.json','selected_manifest_v56.json','summary_v56.json','variant_rulebooks_v56.json','fresh_manifest_v56.json','initial_atomic_event_formation.py','type_atomic_event_formation.py','atomic_event_formation.py','cli_output_v56.txt')
def run():
 from segmented_substrate import canonical
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 from cryptography.exceptions import InvalidTag
 key=(P/'RHEA_v56_Receipt_Key.bin').read_bytes();crypto=RHEACryptoMethod();crypto._root=key
 archive=A.read('selected_manifest_v56.json')
 for name,h in archive['hashes'].items():assert A.sha(P/name)==h,name
 assert A.sha(P.parent/'RHEA_Native_Recursive_Clause_Local_Event_Ownership_v0.55.zip')==archive['parent_sha256']
 rows=A.read('replay_v56.json');packets=A.read('receipts_v56.json');assert len(rows)==len(packets)==4518
 for i,(r,b) in enumerate(zip(rows,packets)):
  assert canonical(r)==crypto.open(bytes.fromhex(b),context=f'v56/{i}',purpose='semantic-audit')
 bundle={}
 if '--seal' not in sys.argv:bundle=A.read('diagnostic_packets_v56.json')
 for name in NAMES:
  raw=(P/name).read_bytes();dig=hashlib.sha256(raw).hexdigest();chunks=[raw[i:i+262144] for i in range(0,len(raw),262144)]
  def ctx(i):return f'v56/diagnostic/{name}/{dig}/{i}/{len(chunks)}'
  if '--seal' in sys.argv:bundle[name]=dict(sha256=dig,length=len(raw),packets=[crypto.seal(c,context=ctx(i),purpose='semantic-diagnostics').hex() for i,c in enumerate(chunks)])
  entry=bundle[name];assert entry['sha256']==dig and entry['length']==len(raw) and len(entry['packets'])==len(chunks)
  rebuilt=b''.join(crypto.open(bytes.fromhex(b),context=ctx(i),purpose='semantic-diagnostics') for i,b in enumerate(entry['packets']))
  assert rebuilt==raw
 if '--seal' in sys.argv:A.dump('diagnostic_packets_v56.json',bundle)
 bad=bytearray(bytes.fromhex(packets[0]));bad[-1]^=1
 checks=0
 for b,ctx in [(bytes(bad),'v56/0'),(bytes.fromhex(packets[0]),'v56/wrong')]:
  try:crypto.open(b,context=ctx,purpose='semantic-audit')
  except InvalidTag:checks+=1
  else:raise ValueError('tamper accepted')
 # Recalculate totals independently from authenticated per-case records.
 base=A.old('results_v55.json')['results'];assert len(base)==4236
 for r,z in zip(rows,base):
  assert (r['base']['answer'],r['base']['citation'],r['base']['correct'])==(z['answer'],z['citation'],z['correct'])
  assert (r['selected']['answer'],r['selected']['citation'],r['selected']['correct'])==(z['answer'],z['citation'],z['correct'])
 for r in rows:
  for k in ('base','selected'):assert A.correct(r['case'],r[k])==r[k]['correct']
 summ=A.read('summary_v56.json')
 assert A.summary(rows,'selected')==summ['groups']['all']['selected'] and A.summary(rows,'base')==summ['groups']['all']['base']
 nwrong=[r['case']['id'] for r in rows if r['selected']['answer'] is not None and not r['selected']['correct'] and r['base']['answer'] is None]
 assert not nwrong
 assert not any(r['base']['correct'] and not r['selected']['correct'] for r in rows)
 assert not any(r['selected']['answer'] is not None for r in rows if r['case']['expected'] is None)
 crypto.close()
 result=dict(decision_receipts_authenticated=len(rows),diagnostic_files_authenticated=len(bundle),diagnostic_chunks_authenticated=sum(len(v['packets']) for v in bundle.values()),tamper_and_wrong_context_rejected=checks,inherited_exact_outputs_preserved=len(base),new_wrong_positive=0,fresh_generalization_gate_passed=False)
 if '--seal' in sys.argv:A.dump('receipt_verification_v56.json',result)
 else:assert result==A.read('receipt_verification_v56.json')
 print(json.dumps(result))
if __name__=='__main__':
 A.A.verify_receipts=run
 if '--verify' not in sys.argv:sys.argv.append('--verify')
 A.A.main()
