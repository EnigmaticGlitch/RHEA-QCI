import json,sys,pathlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v58'));sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
from probe_v58 import configure
from probe_v59 import answer
from compositional_span_v59 import compile_bounds

def run():
 ctx=configure();_,_,_,_,E,_,_=ctx
 cases=json.loads((P.parent/'v58/natural_holdout_v58.json').read_text())['cases']
 for i in (3,12,18):
  c=cases[i];_,sel,r58,r59,t=answer(c['sentences'],c['question'],ctx)
  print('DIAGNOSTIC',i,'bounds',E.bounds(c['sentences'],c['question']),'can',t['v58']['can_enter'],'v58 state',t['v58']['typed_after'],'v59',t['v59']['state'],'r59',r59['answer'])
  print('VIEW',str(compile_bounds(c['sentences'],c['question'],E.bounds))[:2000])
if __name__=='__main__':
 A.A.verify_receipts=run
 sys.argv.append('--verify');A.A.main()
