import ast, pathlib, math, random, json, time, contextlib, os
import numpy as np
import torch
from rhea_ucm.utils.trust_logic import QuantumAdversarialBayesianTrust
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
P=pathlib.Path(__file__).parent
src=P/'sentinel_hybrid_lattice_experiment.py'
ns={'np':np,'torch':torch}
for node in ast.parse(src.read_text()).body:
    if isinstance(node,ast.FunctionDef) and node.name in ('laplacian_np','laplacian_torch','safe_clip','shannon_entropy_from_hist'):
        exec(compile(ast.Module(body=[node],type_ignores=[]),str(src),'exec'),ns)
    if isinstance(node,ast.ClassDef) and node.name=='SentinelHybridLatticeExperiment':
        for f in node.body:
            if isinstance(f,ast.FunctionDef) and f.name=='lattice_step':
                exec(compile(ast.Module(body=[f],type_ignores=[]),str(src),'exec'),ns)
from types import SimpleNamespace

def entropy(x):
    h=np.histogram(x,bins=64)[0]; p=h[h>0]/h.sum(); return float(-np.sum(p*np.log2(p)))

def run():
    rows=[]; crypto=RHEACryptoMethod(); receipts=[]
    torch.set_num_threads(1)
    for seed in range(10):
        for mode in ('open','fixed','sentinel','adaptive','adaptive_only'):
            random.seed(seed); rng=np.random.RandomState(seed); n=32
            q=SimpleNamespace(dt=.04,a=1.2,b=1.,c=.9,epsilon=.04,eta=.15,lambda_S=.08,trust_gain=.35,diffusion_gain=.35,entropy_inject=.15,torch_ok=True)
            device='cuda' if torch.cuda.is_available() else 'cpu'
            q.Psi=torch.tensor(.3*rng.randn(n,n),dtype=torch.float64,device=device); q.Phi=torch.zeros_like(q.Psi); q.S=torch.tensor(abs(.2*rng.randn(n,n)),dtype=torch.float64,device=device)
            auth=QuantumAdversarialBayesianTrust(); trust=.5; errors=[]; ent=[]; ts=[]; local=.5; start=time.perf_counter()
            for i in range(300):
                if i==100: q.Psi=q.Psi+.6
                d=float((q.Psi-q.Phi).abs().mean()); s=float(q.S.mean())
                trust=auth.update('lattice',float(q.Psi.mean()),d,float(q.Phi.mean()))
                if mode in ('adaptive','adaptive_only'): q.epsilon=.04+.36*min(1.,d)
                ns['lattice_step'](q,trust if mode in ('sentinel','adaptive') else .5 if mode=='fixed' else 0.)
                d=float((q.Psi-q.Phi).abs().mean()); s=float(q.S.mean()); local=max(0,min(1,local+.04*(.25*(.4-d)-.35*s-.05*(local-.6))))
                errors.append(d); ent.append(s); ts.append(trust)
                assert torch.isfinite(q.Psi).all() and torch.isfinite(q.S).all()
                payload=json.dumps([seed,mode,i,d,s,trust,local,q.epsilon],allow_nan=False).encode(); rec=crypto.seal(payload,context='v10',purpose='step'); assert crypto.open(rec,context='v10',purpose='step')==payload; receipts.append(rec)
            rows.append(dict(seed=seed,mode=mode,discrepancy=np.mean(errors),post=np.mean(errors[100:]),entropy=np.mean(ent),final_entropy=ent[-1],native_trust=np.mean(ts),local_trust=local,seconds=time.perf_counter()-start,device=device))
    crypto.close(); return rows,len(receipts)
if __name__=='__main__':
    with open(os.devnull,'w') as sink, contextlib.redirect_stdout(sink): rows,count=run()
    (P/'results.json').write_text(json.dumps(rows,indent=2))
    print('authenticated',count)
    for mode in ('open','fixed','sentinel','adaptive','adaptive_only'):
        a=[r for r in rows if r['mode']==mode]; print(mode,{k:round(float(np.mean([r[k] for r in a])),6) for k in ('discrepancy','post','entropy','final_entropy','native_trust','local_trust','seconds')})
    x=np.linspace(0,.1,64); print('entropy diagnostic',ns['shannon_entropy_from_hist'](x),entropy(x))
