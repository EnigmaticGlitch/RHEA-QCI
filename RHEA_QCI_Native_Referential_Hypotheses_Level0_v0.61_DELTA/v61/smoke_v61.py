import sys,pathlib, json, time
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A

def main():
 from probe_v61 import answer,configure
 ctx=configure()
 data=json.loads((P/'development_v61.json').read_text())
 for j in [0,1,3,6,10,11,12,15,20,22,23,24]:
  c=data[j];t=time.perf_counter()
  old,new,tr=answer(c['sentences'],c['question'],ctx)
  print(j,c['family'],'prior',old['answer'],'new',new['answer'],'cite',new['citation'],'STATE',tr['v61']['state'],'wanted',c['accepted'],'secs',round(time.perf_counter()-t,3),flush=True)

if __name__=='__main__':
 A.A.verify_receipts=main
 sys.argv.append('--verify')
 A.A.main()
