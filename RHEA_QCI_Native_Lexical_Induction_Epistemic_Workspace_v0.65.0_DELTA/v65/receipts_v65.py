"""AES-256-GCM authenticated sealed decision receipts; key stored separately.

Usage:
  python v65/receipts_v65.py create --key-file /secure/private/key.bin
  python v65/receipts_v65.py verify --key-file /secure/private/key.bin

The key authenticates records but is NOT a public signature. Protect it.
"""
from __future__ import annotations
from pathlib import Path
import argparse,base64,hashlib,hmac,json,secrets,sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
ROOT=Path(__file__).resolve().parent
ZERO='0'*64

def raw(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=False).encode()
def digest(data):return hashlib.sha256(data).hexdigest()
def sources():
  result={name:(ROOT/name).read_bytes() for name in ('replay_rows_v65.jsonl','constructed_results_v65.json','test_results_v65.json')}
  return result

def iter_receipts():
  for row in (json.loads(s) for s in (ROOT/'replay_rows_v65.jsonl').read_text().splitlines()):
    yield 'replay',row
  constructed=json.loads((ROOT/'constructed_results_v65.json').read_text())
  for row in constructed['rows']:yield 'constructed',row
  tests=json.loads((ROOT/'test_results_v65.json').read_text())
  for row in tests['results']:yield 'invariant',row

def derived(key):
  if len(key)!=32:raise ValueError('Receipt secret must be exactly 32 bytes')
  payload=HKDF(algorithm=hashes.SHA256(),length=64,salt=b'RHEA-QCI-receipts-v65-public-salt',
               info=b'RHEA-QCI-v65-replay-sealed-records').derive(key)
  return AESGCM(payload[:32]),payload[32:]

def aad(seq,prior,family):return raw(['RHEA-QCI','v0.65.0','sealed-evaluation',seq,prior,family])

def create(key):
  aead,mac=derived(key)
  manifest=dict(version='0.65.0',schema='authenticated-evaluation-receipts-v1',
      source_sha256={name:digest(data) for name,data in sources().items()},
      key_location='separate, never packaged',receipt_format='base64 AESGCM with AAD and chained digests',
      signature='none; symmetric authentication only')
  prior=ZERO;lines=[];family_counts={};count=0
  for family,event in iter_receipts():
    count+=1;family_counts[family]=family_counts.get(family,0)+1
    nonce=secrets.token_bytes(12)
    ciphertext=aead.encrypt(nonce,raw(event),aad(count,prior,family))
    chain=digest(aad(count,prior,family)+nonce+ciphertext)
    lines.append(raw(dict(seq=count,prior=prior,family=family,nonce=base64.b64encode(nonce).decode(),
                          ciphertext=base64.b64encode(ciphertext).decode(),head=chain)).decode()+'\n')
    prior=chain
  manifest.update(receipt_count=count,counts=family_counts,final_head=prior)
  manifest['manifest_hmac_sha256']=hmac.new(mac,raw(manifest),hashlib.sha256).hexdigest()
  receipt_bytes=''.join(lines).encode()
  (ROOT/'decision_receipts_v65.sealed.jsonl').write_bytes(receipt_bytes)
  manifest['sealed_sha256']=digest(receipt_bytes)
  # sealed digest included in a separate MAC after all fields finalized
  manifest.pop('manifest_hmac_sha256')
  manifest['manifest_hmac_sha256']=hmac.new(mac,raw(manifest),hashlib.sha256).hexdigest()
  (ROOT/'receipt_manifest_v65.json').write_text(json.dumps(manifest,indent=2)+'\n')
  return verify(key)

def verify(key):
  aead,mac=derived(key)
  m=json.loads((ROOT/'receipt_manifest_v65.json').read_text())
  tag=m.pop('manifest_hmac_sha256')
  if not hmac.compare_digest(hmac.new(mac,raw(m),hashlib.sha256).hexdigest(),tag):raise ValueError('Receipt manifest MAC mismatch')
  if m['source_sha256']!={name:digest(data) for name,data in sources().items()}:
    raise ValueError('Raw source changed')
  b=(ROOT/'decision_receipts_v65.sealed.jsonl').read_bytes()
  if digest(b)!=m['sealed_sha256']:raise ValueError('Sealed data digest changed')
  events=list(iter_receipts())
  if len(events)!=m['receipt_count']:raise ValueError('Source row count mismatch')
  head=ZERO;counts={}
  for i,line in enumerate(b.splitlines(),1):
    e=json.loads(line)
    family,row=events[i-1]
    if e['seq']!=i or e['family']!=family or e['prior']!=head:raise ValueError('Sequence/order/family drift')
    nonce=base64.b64decode(e['nonce'],validate=True);ct=base64.b64decode(e['ciphertext'],validate=True)
    if len(nonce)!=12 or digest(aad(i,head,family)+nonce+ct)!=e['head']:raise ValueError('Record chain mismatch')
    decrypted=aead.decrypt(nonce,ct,aad(i,head,family))
    if decrypted!=raw(row):raise ValueError('Receipt content mismatch')
    head=e['head'];counts[family]=counts.get(family,0)+1
  if head!=m['final_head'] or counts!=m['counts']:raise ValueError('Manifest truncation or count mismatch')
  return {'authenticated':len(events),'counts':counts,'head':head,'source_verified':True,
          'keyed_authentication_not_signature':True}

if __name__=='__main__':
  p=argparse.ArgumentParser();p.add_argument('action',choices=('create','verify'))
  p.add_argument('--key-file',required=True)
  args=p.parse_args();print(json.dumps((create if args.action=='create' else verify)(Path(args.key_file).read_bytes()),indent=2))
