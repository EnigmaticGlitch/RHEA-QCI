import pathlib,sys,contextlib,os,json
P=pathlib.Path(__file__).resolve().parent
for d in ('v56','v61','v62'):sys.path.insert(0,str(P.parent/d))
import audit_v56 as A
def main():
 from probe_v61 import configure
 E=configure()[4]
 for s in ['Cedar Hall opened in 1902.','The opening year of Maple Hall was corrected from 1902 to 1904.','The Perkin-Elmer mirror was completed in 1981, but the entire optical assembly was not put together until 1984.','A was open in 1957; B was closed in 1978.','In 1957, The Elm Civic Council had repainted the northern gallery. That assertion is fictional.','Maya said “The center opened in 1990.”']:
  print(s,json.dumps(E.graph(s,0),default=str),file=sys.__stdout__)
 print('bounds',E.bounds(['A'],'In what year did A open?'),file=sys.__stdout__)
A.A.verify_receipts=main;sys.argv.append('--verify')
with open(os.devnull,'w') as s:
 with contextlib.redirect_stdout(s):A.A.main()
