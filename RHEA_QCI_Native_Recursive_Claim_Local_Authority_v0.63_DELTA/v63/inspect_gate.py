import pathlib,sys,contextlib,os,inspect
P=pathlib.Path(__file__).resolve().parent
for d in ('v56','v61','v62'):sys.path.insert(0,str(P.parent/d))
import audit_v56 as A
def main():
 from probe_v61 import configure
 configure()
 from semantic_investigation import core
 print(inspect.getsource(core.gate),file=sys.__stdout__)
A.A.verify_receipts=main;sys.argv.append('--verify')
with open(os.devnull,'w') as s:
 with contextlib.redirect_stdout(s):A.A.main()
