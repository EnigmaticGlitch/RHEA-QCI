"""Authenticated v0.57 delta verification. --seal seals existing rows; no rescore.

Invoke from the extracted v0.56 root with its exact `v55/` and `v56/`.
Key is external to the v0.57 zip and kept at mode 0600.
"""
import sys,pathlib,json,hashlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
from authority_state_v57 import sha

DIAGNOSTICS=('REPORT_v57.md','README.md','authority_state_v57.py',
 'evaluate_v57.py','screen_v57.py','sessions_v57.py','verify_v57.py',
 'controls_v57.json','curated_v57.json','screen_v57.json',
 'summary_v57.json','session_results_v57.json')

def checksum(path):
 with open(path,'rb') as f:
  h=hashlib.sha256()
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b)
 return h.hexdigest()

def run():
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 from segmented_substrate import canonical
 from cryptography.exceptions import InvalidTag
 k=P.parent/'RHEA_v57_Receipt_Key.bin'
 if not k.exists():raise FileNotFoundError('Separate receipt key missing')
 assert k.stat().st_size==32
 crypto=RHEACryptoMethod();crypto._root=k.read_bytes()
 old=A.read('replay_v56.json');rows=json.loads((P/'replay_v57.json').read_text())
 packets=json.loads((P/'receipts_v57.json').read_text())
 assert len(rows)==len(packets)==261
 for i,(r,pkt) in enumerate(zip(rows,packets)):
  assert 0<=r['index']<len(old)
  previous=old[r['index']]['selected']
  assert r['id']==old[r['index']]['case']['id']
  assert (r['answer'],r['citation'])==(previous['answer'],previous['citation'])
  assert crypto.open(bytes.fromhex(pkt),context=f"v57/{r['index']}",purpose='semantic-audit')==canonical(r)
 bundle_path=P/'diagnostic_packets_v57.json'
 bundle={} if '--seal' in sys.argv else json.loads(bundle_path.read_text())
 for name in DIAGNOSTICS:
  raw=(P/name).read_bytes();dig=hashlib.sha256(raw).hexdigest()
  chunks=[raw[i:i+262144] for i in range(0,len(raw),262144)]
  def ctx(i):return f'v57/diagnostic/{name}/{dig}/{i}/{len(chunks)}'
  if '--seal' in sys.argv:
   bundle[name]=dict(sha256=dig,length=len(raw),packets=[crypto.seal(chunk,context=ctx(i),purpose='semantic-diagnostics').hex() for i,chunk in enumerate(chunks)])
  entry=bundle[name]
  assert entry['sha256']==dig and entry['length']==len(raw) and len(entry['packets'])==len(chunks)
  rebuilt=b''.join(crypto.open(bytes.fromhex(packet),context=ctx(i),purpose='semantic-diagnostics') for i,packet in enumerate(entry['packets']))
  assert rebuilt==raw
 if '--seal' in sys.argv:bundle_path.write_text(json.dumps(bundle,indent=2))
 # Session chain integrity is explicit, separately bound to diagnostic packets.
 sessions=json.loads((P/'session_results_v57.json').read_text())
 assert len(sessions)==7
 steps=0
 for sc in sessions:
  previous=None
  for item in sc['ledger']:
   d=dict(item['decision']);assert d['ledger_prev']==previous
   assert d['ledger_hash']==item['digest']
   d['ledger_hash']=None
   assert sha({'previous':previous,'decision':d})==item['digest']
   previous=item['digest'];steps+=1
 assert steps==15
 # Context and ciphertext tampering must fail cryptographic authentication.
 a=bytearray(bytes.fromhex(packets[0]));a[-1]^=1
 for packet,ctx in ((bytes(a),f"v57/{rows[0]['index']}"),(bytes.fromhex(packets[0]),'v57/WRONG-CONTEXT')):
  try:crypto.open(packet,context=ctx,purpose='semantic-audit')
  except InvalidTag:pass
  else:raise AssertionError('tampered or wrong-context receipt accepted')
 crypto.close()
 print(json.dumps(dict(decision_receipts_authenticated=len(rows),diagnostic_files_authenticated=len(bundle),diagnostic_chunks_authenticated=sum(len(v['packets']) for v in bundle.values()),session_scenarios_verified=len(sessions),session_transitions_verified=steps,tamper_wrong_context_rejected=2)),flush=True)

if __name__=='__main__':
 A.A.verify_receipts=run
 sys.argv.append('--verify')
 A.A.main()
