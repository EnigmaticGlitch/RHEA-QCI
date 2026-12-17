"""Bounded native Level 0 JSONL adapter. No external tool execution."""
from pathlib import Path
import os,sys,json,contextlib
from dataclasses import asdict
P=Path(__file__).resolve().parent
for d in ('v56','v61','v62'):sys.path.insert(0,str(P.parent/d))
import audit_v56 as A

def run():
 from probe_v63 import configure,answer
 from typed_structure_v62 import load_authenticated,canonical
 from level_zero_controller_v61 import LevelZeroController
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 c=RHEACryptoMethod();c._root=(P.parent/'RHEA_v62_Receipt_Key.bin').read_bytes()
 model=load_authenticated(P.parent/'v62/model_v62.json',c,expected_id=json.loads((P/'freeze_v63.json').read_text())['model_id']);c.close()
 ctx=configure();ctrl=LevelZeroController()
 s='In 1941, The Fern Society had restored the western gallery.'
 q='When did The Fern Society restore the western gallery?'
 revised=[s,'Read 1941 as 1948.','Read 1948 as 1956.']
 examples=[dict(sentences=ss,question=q) for ss in ([s],revised,revised,[s],['The northern depot remained quiet.'])]
 demo='--demo' in sys.argv
 stream=map(json.dumps,examples) if demo else sys.stdin
 records=[]
 for n,line in enumerate(stream):
  if n>=128:break
  try:
   if len(line.encode())>60000:raise ValueError('input byte limit')
   req=json.loads(line);ss,q=req['sentences'],req['question']
   if not isinstance(ss,list) or not all(isinstance(x,str) for x in ss) or not isinstance(q,str):raise ValueError('input types')
   if len(q)>2048 or len(ss)>256 or sum(map(len,ss))>24000:raise ValueError('context bounds')
   a,b,out,tr=answer(ss,q,ctx,model)
   mapping={'COMPETING_PROPOSITIONS':'AMBIGUOUS_REFERENTS','UNRESOLVED_CONTEXT':'AMBIGUOUS_REFERENTS','NO_QUERY_LAYOUT':'NO_ADMISSIBLE_QUERY_PLAN'}
   tr1=dict(tr,state=mapping.get(tr['state'],tr['state']))
   # Hazards may carry budget messages; the inherited controller accepts dictionaries.
   tr1['ambiguities']=[x if isinstance(x,dict) else dict(message=x) for x in tr.get('ambiguities',[])]
   state=ctrl.step(ss,q,a,out,dict(v61=tr1))
   reply=dict(turn=state.turn,action=state.action,answer=state.answer,citation=state.citation,authority=state.authority,reason=state.reason,representation_state=tr['state'],state_hash=state.digest)
   if demo:records.append(dict(request=req,state=asdict(state),diagnostics=tr,authority_trace=out.get('trace')))
  except (ValueError,KeyError,TypeError,json.JSONDecodeError) as exc:reply=dict(action='REJECT_INPUT',error=type(exc).__name__,message=str(exc)[:160])
  print(json.dumps(reply),file=sys.__stdout__,flush=True)
 assert ctrl.verify()
 if demo:
  assert [x['state']['action'] for x in records]==['ANSWER','REVOKE','ANSWER','REVOKE','REQUEST_EVIDENCE'],records
  assert records[0]['state']['answer']=='1941' and records[2]['state']['answer']=='1956'
  c=RHEACryptoMethod();c._root=(P.parent/'RHEA_v63_Receipt_Key.bin').read_bytes()
  bundle=dict(records=records,ledger_verified=ctrl.verify(),scope='in-process, not cross-session durable')
  raw=canonical(bundle);packet=c.seal(raw,context='v63/controller-demo',purpose='semantic-audit')
  assert c.open(packet,context='v63/controller-demo',purpose='semantic-audit')==raw
  if '--record' in sys.argv:
   (P/'controller_v63.json').write_text(json.dumps(bundle,indent=2))
   (P/'controller_v63.sealed.bin').write_bytes(packet)
  c.close()
if __name__=='__main__':
 A.A.verify_receipts=run;sys.argv.append('--verify')
 with open(os.devnull,'w') as sink:
  with contextlib.redirect_stdout(sink):A.A.main()
