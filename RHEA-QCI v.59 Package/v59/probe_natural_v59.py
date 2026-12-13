"""Read-only development probe using previously scored v58 natural inputs."""
import sys,pathlib,json,collections,time
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v58'));sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
from probe_v59 import answer
from probe_v58 import configure

def run():
  ctx=configure()
  cases=json.loads((P.parent/'v58/natural_holdout_v58.json').read_text())['cases']
  for i,c in enumerate(cases):
   _,sel,r58,r59,tr=answer(c['sentences'],c['question'],ctx)
   gold=c['accepted'];ok58=([r58['answer'],r58['citation']] in gold if gold else r58['answer'] is None)
   ok59=([r59['answer'],r59['citation']] in gold if gold else r59['answer'] is None)
   print(i,'GOOD',ok58,'->',ok59,repr(r59['answer']), 'v59-state',tr['v59']['state'],len(tr['v59'].get('proposals',[])),flush=True)

if __name__=='__main__':
 A.A.verify_receipts=run
 sys.argv.append('--verify')
 A.A.main()
