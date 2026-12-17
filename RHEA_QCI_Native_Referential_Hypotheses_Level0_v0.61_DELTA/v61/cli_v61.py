"""Level 0 RHEA-QCI v0.61 JSONL responder (read-only inherited hierarchy).

Input on stdin: one JSON object per line:
  {"sentences":["The bridge was inspected.","It was restored in 1946."],
   "question":"When was the bridge restored?"}

Outputs are PMR-authorized extractive answers or controller actions. No
transformer, external model, arbitrary tool execution or parent code changes.
"""
from __future__ import annotations
import os,sys,json,pathlib,contextlib,hashlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A

def main():
 from probe_v61 import configure,answer
 from level_zero_controller_v61 import LevelZeroController
 with open(os.devnull,'w') as silence:
  with contextlib.redirect_stdout(silence):context=configure()
 ctrl=LevelZeroController()
 cases=[
  dict(sentences=['The bridge was inspected.','It was restored in 1946.'],question='When was the bridge restored?'),
  dict(sentences=['The bridge was inspected.','It was restored in 1946.','That date was wrong.'],question='When was the bridge restored?'),
  dict(sentences=['The bridge was inspected.','It was restored in 1946.'],question='When was the bridge restored?'),
  dict(sentences=['The bridge and the gallery were inspected.','It was restored in 1946.'],question='When was the bridge restored?'),
 ] if '--demo' in sys.argv else None
 source=map(json.dumps,cases) if cases is not None else sys.stdin
 for j,line in enumerate(source):
  if j>=128:break
  try:
   if len(line)>60000:raise ValueError('input byte limit')
   req=json.loads(line)
   ss,q=req['sentences'],req['question']
   if not isinstance(ss,list) or not all(isinstance(z,str) for z in ss) or not isinstance(q,str):raise ValueError('invalid input types')
   if len(q)>3000:raise ValueError('question cap')
   with open(os.devnull,'w') as silence:
    with contextlib.redirect_stdout(silence):parent,out,tr=answer(ss,q,context)
   decision=ctrl.step(ss,q,parent,out,tr)
   reply=dict(turn=decision.turn,action=decision.action,answer=decision.answer,citation=decision.citation,
        reason=decision.reason,authority=decision.authority,entropy=decision.entropy,
        entropy_delta=decision.entropy_delta,entropy_anomaly=decision.anomalous,
        state_hash=decision.digest)
  except (ValueError,TypeError,KeyError,json.JSONDecodeError) as e:
   reply=dict(turn=j,action='REJECT_INPUT',error=type(e).__name__,message=str(e)[:160])
  sys.__stdout__.write(json.dumps(reply,ensure_ascii=False,allow_nan=False)+'\n')
  sys.__stdout__.flush()
 assert ctrl.verify(),'journal integrity failed'

if __name__=='__main__':
 A.A.verify_receipts=main
 sys.argv.append('--verify')
 with open(os.devnull,'w') as sink:
  with contextlib.redirect_stdout(sink):A.A.main()
