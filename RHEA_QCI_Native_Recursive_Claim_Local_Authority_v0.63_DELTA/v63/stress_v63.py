import sys,contextlib,os
from pathlib import Path
P=Path(__file__).resolve().parent
import evaluate_v63 as E
from types import SimpleNamespace
orig=E.data_for
E.data_for=lambda mode:E.read(P/'stress_v63.json') if mode=='stress' else orig(mode)
args=SimpleNamespace(mode='stress',run=sys.argv[1] if len(sys.argv)>1 else 'stress_trial',method='dependency',compare=True,start=0,stop=None)
E.A.A.verify_receipts=lambda:E.main(args)
sys.argv.append('--verify')
with open(os.devnull,'w') as sink:
 with contextlib.redirect_stdout(sink):E.A.A.main()
