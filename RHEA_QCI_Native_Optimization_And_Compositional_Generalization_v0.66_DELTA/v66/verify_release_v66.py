"""Independent offline verification of raw v66 observations and encrypted receipts.

Requires archived v64 original fixtures and original RHEA runtime from parent.
No inferred performance/semantic claims: compares exact recorded case identities,
answer spans, original comparator outputs, ciphertext contexts and run continuity.
"""
from __future__ import annotations
from pathlib import Path
import argparse,os,sys,json,hashlib,statistics
P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('RHEA_RESTORED_ROOT',str(P.parent))).resolve()
sys.path[:0]=[str(P),str(ROOT/'v65_1'),str(ROOT/'v65'),str(ROOT/'v64')]
from governed_replay_v66 import verify_resume,derive_journal_key
from runtime_governor_v651 import EncryptedRunJournal,ResourceVeto
import evaluate_v64 as E
SETS=[('regression_scheduler','regression'),('development_scheduler','development'),
      ('audit_scheduler','audit'),('legacy_scheduler','legacy'),
      ('prospective_scheduler','prospective'),('v63_controls_scheduler','v63_controls'),
      ('v63_stress_scheduler','v63_stress'),('v63_fresh_scheduler','v63_fresh'),
      ('controls_scheduler','controls'),('stress_scheduler','stress'),
      ('fresh_scheduler','fresh'),('fresh_scheduler_scheduler','fresh_scheduler')]
def sha_bytes(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sha_text(s):return hashlib.sha256(s.encode()).hexdigest()

def verify(args):
 ctx,old,parent_model,bootstrap_crypto=E.setup()
 bootstrap_crypto.close()
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 from typed_structure_v62 import canonical
 from compositional_induction_v66 import verify_model
 from cryptography.exceptions import InvalidTag
 model=json.loads((P/'model_v66.json').read_text());assert verify_model(model)
 mk=Path(args.model_key_file).read_bytes();ak=Path(args.audit_key_file).read_bytes()
 if len(mk)!=32 or len(ak)!=32:raise ValueError('Invalid secret sizes')
 m=RHEACryptoMethod();m._root=mk
 packet=(P/'model_v66.sealed.bin').read_bytes()
 assert m.open(packet,context='v66/model/'+model['model_id'],purpose='semantic-model')==canonical(model)
 # Wrong model authentication context and forged ciphertext both must fail.
 for bad,ctx in ((packet,'v66/model/wrong'),(packet[:-1]+bytes([packet[-1]^1]),'v66/model/'+model['model_id'])):
  try:m.open(bad,context=ctx,purpose='semantic-model')
  except Exception:pass
  else:raise AssertionError('Tampered model accepted')
 m.close()
 for name in ('training','heldout','negatives','unseen'):
  f=P/f'{name}_v66.json';frozen=json.loads((P/f'{name}_v66.freeze.json').read_text())
  if sha_bytes(f)!=frozen['sha256'] or len(json.loads(f.read_text()))!=frozen['count']:
   raise AssertionError('Experiment fixture freeze failed')
 out=P/'replay_segments';state=json.loads((out/'resume_state_v66.json').read_text())
 journal=EncryptedRunJournal(out/'resource_journal_v66.sealed.jsonl',derive_journal_key(ak),'rhea-v66-replay')
 verify_resume(state,journal)
 if state['status']!='COMPLETE' or state['next']!=state['start']+state['total']:
  raise AssertionError('Replay not complete')
 reference=[]
 for frozen_name,mode in SETS:
  examples=E.cases(mode)
  prev=json.loads((ROOT/'v64'/'runs_v64'/frozen_name/'records.json').read_text())
  if len(examples)!=len(prev):raise AssertionError('Archive cardinality drift')
  reference.extend((mode,example,old) for example,old in zip(examples,prev))
 if len(reference)!=5688:raise AssertionError('Reference row count drift')
 crypto=RHEACryptoMethod();crypto._root=ak
 n=changed=lost=newwrong=correct=0;perf=[];rss=[]
 for seg in state['segments']:
  a,b=seg['start'],seg['end'];suffix=f'{a}-{b}'
  summ=json.loads((out/f'summary_v66_{suffix}.json').read_text())
  if summ['records']!=b-a or summ['offset']!=a:raise AssertionError('Segment record window mismatch')
  expected_code={name:sha_bytes(P/name) for name in ('probe_v66.py','compositional_induction_v66.py','code_optimization_v66.py')}
  if summ.get('code_sha256')!=expected_code:raise AssertionError('Executed code SHA changed')
  with (out/f'rows_v66_{suffix}.jsonl').open() as f, (out/f'receipts_v66_{suffix}.jsonl').open() as g:
   for idx,(raw,encrypted) in enumerate(zip(f,g,strict=True),a):
    row=json.loads(raw);ct=bytes.fromhex(json.loads(encrypted))
    plaintext=crypto.open(ct,context=f'v66/replay/{idx}',purpose='semantic-audit')
    if plaintext!=canonical(row):raise AssertionError('Receipt differs from raw row')
    mode,case,old=reference[idx]
    if (row.get('code_sha256')!=expected_code or row['global_index']!=idx or row['set']!=mode or row['id']!=case['id'] or
      row['source_sha']!=[sha_text(s) for s in case['sentences']] or
      row['question_sha']!=sha_text(case['question']) or
      (row['original_answer'],row['original_citation'])!=(old['methods']['native']['answer'],old['methods']['native']['citation'])):
     raise AssertionError('Receipt evidence/provenance mismatch '+str(idx))
    now={'answer':row['answer'],'citation':row['citation']}
    correct_now=bool(E.check(case,now));was=bool(old['methods']['native']['correct'])
    if correct_now!=row['candidate_correct'] or was!=row['original_correct']:
     raise AssertionError('Receipt label mismatch')
    delta=((row['answer'],row['citation'])!=(row['original_answer'],row['original_citation']))
    if delta!=row['changed']:raise AssertionError('Receipt change flag mismatch')
    changed+=delta;lost+=was and not correct_now
    newwrong+=delta and now['answer'] is not None and not correct_now
    correct+=correct_now;n+=1;perf.append(row['elapsed_ms'])
  rss.append(seg['rss_mib'])
 if n!=state['total']:raise AssertionError('Gap in authenticated replay')
 # Active tamper and wrong context checks on first receipt.
 f=next(out.glob('receipts_v66_*.jsonl'))
 first=bytes.fromhex(json.loads(f.open().readline()))
 for bad,context in ((first,'v66/replay/wrong'),(first[:-1]+bytes([first[-1]^1]),'v66/replay/0')):
  try:crypto.open(bad,context=context,purpose='semantic-audit')
  except Exception:pass
  else:raise AssertionError('Receipt accepted wrong context or tamper')
 crypto.close()
 result={'version':'0.66-experimental','inherited_rows':n,'inherited_correct':correct,
         'answer_citation_changes':changed,'lost_correct':lost,'new_wrong_emissions':newwrong,
         'authenticated_row_receipts':n,'authenticated_segment_journal_entries':journal.count,
         'max_observed_worker_rss_mib':max(rss),'mean_inference_ms':round(statistics.mean(perf),4),
         'median_inference_ms':round(statistics.median(perf),4),'model_authenticated':True,
         'model_tamper_rejected':True,'row_tamper_and_wrong_context_rejected':True,
         'status':'PASS' if changed==lost==newwrong==0 else 'INVESTIGATE'}
 path=P/'verified_replay_v66.json';path.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2),file=sys.__stdout__)
 if changed or lost or newwrong:raise AssertionError('Regression gate failed')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--model-key-file',required=True)
 ap.add_argument('--audit-key-file',required=True);args=ap.parse_args()
 E.A.A.verify_receipts=lambda:verify(args)
 sys.argv.append('--verify')
 import contextlib
 with open(os.devnull,'w') as sink:
  with contextlib.redirect_stdout(sink):E.A.A.main()
if __name__=='__main__':main()
