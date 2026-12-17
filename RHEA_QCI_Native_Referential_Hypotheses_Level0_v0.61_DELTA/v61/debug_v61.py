import sys,pathlib,json
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A

def main():
 from probe_v61 import configure
 from referential_hypotheses_v61 import compile_hypotheses,_defined,_safe,DEFINITION,_source_plain,SIMPLE_EVENT
 from compositional_span_v59 import expanded_query_plans
 ctx=configure();E=ctx[4]
 cs=json.loads((P/'development_v61.json').read_text())
 for j in [0,10,11,15]:
  c=cs[j];ss,q=c['sentences'],c['question'];bd=E.bounds(ss,q)
  print('J',j,'BD',bd,'SAFE',_safe(ss,len(ss)),'Q',expanded_query_plans(q))
  for i,s in enumerate(ss):
   print('SRC',i,repr(s),'DEFINITION',DEFINITION.fullmatch(s),'EVENT',SIMPLE_EVENT.fullmatch(s),'GRAPH',E.graph(s,i),'PLAIN',_source_plain(s,i,bd[0],E.graph))
  print('DEFINED',_defined(ss,bd[0],bd[2],E.graph),'COMPILED',compile_hypotheses(ss,q,bounds=E.bounds,graph=E.graph))
if __name__=='__main__':
 A.A.verify_receipts=main;sys.argv.append('--verify');A.A.main()
