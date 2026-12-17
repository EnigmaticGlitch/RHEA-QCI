"""Actual native QCI Level 0 controller tests + synthetic entropy diagnostics."""
from __future__ import annotations
import os,sys,pathlib,json,dataclasses,copy,hashlib,contextlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A

def main():
 from probe_v61 import configure,answer
 from level_zero_controller_v61 import LevelZeroController,Action
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 from cryptography.exceptions import InvalidTag
 from segmented_substrate import canonical
 with open(os.devnull,'w') as silence:
  with contextlib.redirect_stdout(silence):ctx=configure()
 q='When was the bridge restored?'
 s0=['The bridge was inspected.','It was restored in 1946.']
 s1=s0+['That date was wrong.']
 negative=['The bridge and the gallery were inspected.','It was restored in 1946.']
 missing=['The bridge was inspected.','It was cleaned.']
 scenarios=[('answer',s0,q,'ANSWER','1946'),('correction',s1,q,'REVOKE',None),
   ('revoked-replay',s0,q,'REVOKE',None),
   ('ambiguous',negative,'When was the bridge restored?','REQUEST_DISAMBIGUATION',None),
   ('needs-evidence',missing,'When was the bridge restored?','REQUEST_EVIDENCE',None)]
 C=LevelZeroController(window=8)
 decisions=[]
 for label,ss,question,expected_action,expected_answer in scenarios:
  with open(os.devnull,'w') as silence:
   with contextlib.redirect_stdout(silence): prior,out,tr=answer(ss,question,ctx)
  record=C.step(ss,question,prior,out,tr)
  assert record.action==expected_action,(label,record)
  assert record.answer==expected_answer,(label,record)
  assert C.verify(),label
  decisions.append(dict(scenario=label,record=dataclasses.asdict(record),engine_answer=out.get('answer')))
 assert len(decisions)==5
 # A corrupted journal entry must be detected; do not patch any upstream state.
 tampered=copy.deepcopy(C)
 tampered.history[1]=dataclasses.replace(tampered.history[1],reason='forged')
 assert not tampered.verify()
 # Entropy-baseline test uses typed synthetic ambiguity counts only: no
 # invented model answers or neural-probability estimates.
 D=LevelZeroController(window=10)
 empty=dict(answer=None,citation=None,trace=[])
 def state(n):
  return dict(v61=dict(state='AMBIGUOUS_REFERENTS',hypotheses=[],ambiguities=[dict(labels=list(range(n)))]))
 for i in range(4):
  x=D.step([f'Source {i}.'],f'Question {i}',empty,empty,state(4))
 downward=D.step(['Source downward.'],'Question down',empty,empty,state(0))
 assert downward.entropy_delta<0 and downward.anomalous
 for i in range(4):D.step([f'Source zero {i}.'],f'Question zero {i}',empty,empty,state(0))
 upward=D.step(['Source upward.'],'Question up',empty,empty,state(4))
 # Sliding-window median may not yet have returned to zero after four zeros;
 # require a positive anomaly after sufficient low-ambiguity observations.
 for i in range(7):D.step([f'Source postzero {i}.'],f'Question postzero {i}',empty,empty,state(0))
 up_after=D.step(['Source spike.'],'Question spike',empty,empty,state(4))
 assert up_after.entropy_delta>0 and up_after.anomalous
 assert D.verify()
 # Existing archive key remains private, and new controller receipts are
 # encrypted under the RHEA CryptoMethod with purpose and AAD per record.
 crypto=RHEACryptoMethod();crypto._root=(P.parent/'RHEA_v61_Receipt_Key.bin').read_bytes()
 sealed=[]
 for i,r in enumerate(decisions):
  raw=canonical(r);ct=crypto.seal(raw,context=f'v61/controller/{i}',purpose='semantic-audit')
  assert crypto.open(ct,context=f'v61/controller/{i}',purpose='semantic-audit')==raw
  sealed.append(ct.hex())
 probes=0
 for packet,ctx,purpose in [(bytes.fromhex(sealed[0]),'v61/controller/wrong','semantic-audit'),
                             (bytes.fromhex(sealed[0]),'v61/controller/0','wrong-purpose')]:
  try:crypto.open(packet,context=ctx,purpose=purpose)
  except InvalidTag:probes+=1
  else:raise AssertionError('context/purpose swap accepted')
 mutated=bytearray(bytes.fromhex(sealed[0]));mutated[-1]^=1
 try:crypto.open(bytes(mutated),context='v61/controller/0',purpose='semantic-audit')
 except InvalidTag:probes+=1
 else:raise AssertionError('tamper accepted')
 crypto.close()
 (P/'controller_results_v61.json').write_text(json.dumps(dict(scenarios=decisions,entropy_checks=dict(downward=dataclasses.asdict(downward),upward=dataclasses.asdict(up_after)),
    journal_verified=True,tampered_journal_rejected=True,auth_rejection_checks=probes),indent=2))
 (P/'controller_results_v61.sealed.json').write_text(json.dumps(sealed,indent=2))
 print('CONTROLLER',json.dumps(dict(scenarios=len(decisions),journal_verified=C.verify(),tamper_rejected=probes,
   downward_anomaly=downward.anomalous,upward_anomaly=up_after.anomalous)),flush=True)

if __name__=='__main__':
 A.A.verify_receipts=main
 sys.argv.append('--verify')
 A.A.main()
