"""Independent verifier for v61 research receipts, hashes and coverage.

Do not re-run inference to verify archived encrypted records. This checker
requires the original restored hierarchy's RHEACryptoMethod implementation.
The private RHEA_v61_Receipt_Key.bin is not packaged with public source.
"""
from __future__ import annotations
import os,sys,pathlib,hashlib,json,collections
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
from hashlib import sha256

def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()

def verify():
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 from cryptography.exceptions import InvalidTag
 key=P.parent/'RHEA_v61_Receipt_Key.bin'
 assert key.stat().st_size==32
 crypto=RHEACryptoMethod();crypto._root=key.read_bytes()
 modes={'development':[(0,138)],'regression':[(0,500),(500,1500),(1500,2400),(2400,2500),(2500,2800),(2800,3500),(3500,4518)],
         'exposed_holdout':[(0,37)],'exposed_natural':[(0,25)]}
 total=0;summaries={};codes=collections.defaultdict(set);sample=None
 for mode,parts in modes.items():
  indices=[];agg=collections.Counter()
  for lo,hi in parts:
   f=P/f'runs_v61/{mode}_{lo:04d}_{hi:04d}'
   rows=json.loads(f.with_suffix('.json').read_text())
   rec=json.loads(pathlib.Path(str(f)+'.sealed.json').read_text())
   meta=json.loads(pathlib.Path(str(f)+'.summary.json').read_text())
   assert len(rows)==len(rec)==hi-lo==meta['records']
   for row,blob in zip(rows,rec):
    i=row['index'];assert lo<=i<hi
    raw=canonical(row)
    assert crypto.open(bytes.fromhex(blob),context=f'v61/{mode}/{i}',purpose='semantic-audit')==raw
    if sample is None:sample=(bytes.fromhex(blob),f'v61/{mode}/{i}')
    assert hashlib.sha256((P/'referential_hypotheses_v61.py').read_bytes()).hexdigest()==row['source_code_sha256']['referential_hypotheses_v61.py']
    assert hashlib.sha256((P/'probe_v61.py').read_bytes()).hexdigest()==row['source_code_sha256']['probe_v61.py']
    assert hashlib.sha256((P/'level_zero_controller_v61.py').read_bytes()).hexdigest()==row['source_code_sha256']['level_zero_controller_v61.py']
    codes['semantic'].add(row['source_code_sha256']['referential_hypotheses_v61.py'])
    indices.append(i);total+=1
    agg['before_correct']+=row['before_correct'];agg['after_correct']+=row['after_correct']
    agg['changed']+=row['changed'];agg['new_unsupported']+=row['changed'] and not row['after_correct'] and row['after_answer'] is not None
   assert meta['newly_wrong']==[] and meta['new_unsupported']==[]
  assert indices==list(range(sum(hi-lo for lo,hi in parts))) if mode!='regression' else indices==list(range(4518)),(mode,len(indices))
  summaries[mode]=dict(records=len(indices),**agg)
 assert total==4718 and len(codes['semantic'])==1
 controller=json.loads((P/'controller_results_v61.json').read_text())
 sealed=json.loads((P/'controller_results_v61.sealed.json').read_text())
 assert len(sealed)==len(controller['scenarios'])==5
 for i,(row,packet) in enumerate(zip(controller['scenarios'],sealed)):
  assert crypto.open(bytes.fromhex(packet),context=f'v61/controller/{i}',purpose='semantic-audit')==canonical(row)
 tamper=0
 packet,ctx=sample
 tests=[(packet,ctx+'-bad','semantic-audit'),(packet,ctx,'wrong-purpose')]
 bad=bytearray(packet);bad[-1]^=1;tests.append((bytes(bad),ctx,'semantic-audit'))
 for blob,context,purpose in tests:
  try:crypto.open(blob,context=context,purpose=purpose)
  except InvalidTag:tamper+=1
  else:raise ValueError('authentication bypass')
 crypto.close()
 out=dict(total_audit_decision_receipts=total,controller_receipts=5,verified_receipts=total+5,
  tamper_and_associated_data_rejections=tamper,modes=summaries,semantic_code_sha256=next(iter(codes['semantic'])),
  inherited_coverage=4518,inherited_new_unsupported=summaries['regression']['new_unsupported'],status='verified')
 (P/'verification_v61.json').write_text(json.dumps(out,indent=2))
 print(json.dumps(out,indent=2),flush=True)

if __name__=='__main__':
 A.A.verify_receipts=verify
 sys.argv.append('--verify')
 A.A.main()
