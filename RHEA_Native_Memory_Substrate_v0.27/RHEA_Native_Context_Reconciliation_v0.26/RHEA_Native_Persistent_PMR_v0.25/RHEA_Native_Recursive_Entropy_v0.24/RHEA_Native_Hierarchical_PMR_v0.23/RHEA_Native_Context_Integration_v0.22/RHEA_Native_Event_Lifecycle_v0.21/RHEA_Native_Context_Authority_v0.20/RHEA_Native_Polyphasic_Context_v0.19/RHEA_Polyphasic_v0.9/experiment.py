import ast, pathlib, numpy as np, json, time
from scipy.ndimage import label
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
p=pathlib.Path(__file__).with_name('polyphasic_cellular_federation.py'); ns={'np':np,'label':label}
for n in ast.parse(p.read_text()).body:
 if (isinstance(n,ast.Assign) and n.lineno<40) or (isinstance(n,ast.Assign) and any(isinstance(t,ast.Tuple) and any(isinstance(v,ast.Name) and v.id=='CHAOTIC' for v in t.elts) for t in n.targets)) or (isinstance(n,ast.FunctionDef) and n.name in ('laplacian','detect_clusters','apply_federation','classify_regime','step')): exec(compile(ast.Module(body=[n],type_ignores=[]),str(p),'exec'),ns)
original=ns['detect_clusters']; classify=ns['classify_regime']
def phase_clusters(phase,trust):
 ids=np.arange(phase.size).reshape(phase.shape); good=trust>ns['trust_min']; a=[]; b=[]
 for u,v in [(np.s_[:-1,:],np.s_[1:,:]),(np.s_[:,:-1],np.s_[:,1:])]:
  mask=good[u]&good[v]&(np.abs(np.angle(np.exp(1j*(phase[u]-phase[v]))))<=ns['phase_tol']); a.extend(ids[u][mask]); b.extend(ids[v][mask])
 graph=coo_matrix((np.ones(len(a)),(a,b)),shape=(phase.size,phase.size)).tocsr(); _,labels=connected_components(graph,directed=False); labels=labels.reshape(phase.shape); out={}
 for k in np.flatnonzero(np.bincount(labels[good], minlength=phase.size)>=20):
  idx=np.where((labels==k)&good)
  if len(idx[0])>=20: out[int(k)]={'cells':idx,'mean_phase':np.angle(np.mean(np.exp(1j*phase[idx]))),'mean_trust':np.mean(trust[idx]),'size':len(idx[0])}
 return out
def corrected_classify(p,f,s,t):
 r=classify(p,f,s,t); r[s>ns['ENTROPY_HIGH']]=ns['CHAOTIC']; return r
z=np.zeros((8,8)); ph=z.copy(); ph[:,4:]=np.pi
assert len(original(ph,z+.8))==1 and sorted(c['size'] for c in phase_clusters(ph,z+.8).values())==[32,32]
assert np.all(corrected_classify(z,z,z+1.2,z+.8)==0)
rows=[]
for seed in range(5):
 for mode in ('original','phase_only','phase_plus_damping'):
  rng=np.random.RandomState(seed); n=48; ns.update(Psi=.3*rng.randn(n,n),Phi=np.zeros((n,n)),S=abs(.2*rng.randn(n,n)),T=.5+.05*rng.randn(n,n),detect_clusters=original if mode=='original' else phase_clusters,lambda_S=.08)
  start=time.perf_counter(); high=0; trustsum=0
  for i in range(200):
   if mode=='phase_plus_damping': ns['lambda_S']=.08+min(.8,2*max(0,float(ns['S'].mean())-.2))
   ns['step'](); high+=int((ns['S']>.9).sum()); trustsum+=float(ns['T'].mean())
  rows.append(dict(seed=seed,mode=mode,entropy=float(ns['S'].mean()),trust=float(ns['T'].mean()),mean_trust=trustsum/200,high=high,seconds=time.perf_counter()-start))
print(json.dumps(rows,indent=2)); pathlib.Path(__file__).with_name('results.json').write_text(json.dumps(rows,indent=2))
for mode in ('original','phase_only','phase_plus_damping'):
 r=[x for x in rows if x['mode']==mode]; print(mode,{k:float(np.mean([x[k] for x in r])) for k in ('entropy','trust','mean_trust','high','seconds')})
