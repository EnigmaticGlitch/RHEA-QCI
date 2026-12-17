import json
import time
from pathlib import Path
import numpy as np
from compiled import GraphRegister
from online import Online
from round3 import BACKEND
from planner import toggle,cut_table,layout

def oracle_step(v,ids,g,t,c):
    if g=='H':
        return (np.where((ids>>t)&1,-v,v)+v[ids^(1<<t)])/np.sqrt(2)
    return v[ids^(((ids>>c)&1)<<t)]

def vector(sites,order,ids):
    state=np.ones((1,1),complex)
    for a in sites:
        if hasattr(a,'cpu'):
            a=a.cpu().numpy()
        state=np.tensordot(state,a,axes=(-1,0)).reshape(-1,a.shape[-1])
    indices=sum(((ids>>q)&1)<<(len(order)-1-j) for j,q in enumerate(order))
    return state[:,0][indices]

def certify(n,edges):
    start=time.perf_counter()
    rows=[0]*n
    envelope=np.zeros(1<<n,dtype=np.uint8)
    for c,t in edges:
        toggle(rows,c,t)
        ranks=cut_table(rows)
        envelope=np.maximum(envelope,np.frombuffer(ranks,dtype=np.uint8))
    fixed,cost=layout(envelope,n)
    final,final_cost=layout(ranks,n)
    return fixed,final,dict(optimal_fixed_prefix_peak=cost,optimal_final=final_cost,
            subsets=1<<n,prefixes=len(edges),cut_rank_evaluations=len(edges)*(1<<(n-1)),
            planning_seconds=time.perf_counter()-start,fixed_witness=fixed,final_witness=final)

def run_case(n,edges,baseline=False):
    fixed,final,cert=certify(n,edges)
    gates=[('H',q,None) for q in range(n)]
    for c,t in edges:
        gates.extend([('H',t,None),('CX',t,c),('H',t,None)])
    ids=np.arange(1<<n)
    out=dict(certificate=cert)
    modes=['offline','online','local','final_only','identity']
    if baseline:
        modes.append('round7')
    for mode in modes:
        if mode=='round7':
            r=Online(n,128)
        else:
            order={'offline':fixed,'online':None,'local':None,'identity':range(n),'final_only':final}[mode]
            r=GraphRegister(n,order,local=(mode=="local"))
        worst=0.
        peak=[]
        v=np.zeros(len(ids),complex)
        v[0]=1
        gate_seconds=0.
        for g,t,c in gates:
            start=time.perf_counter()
            r.gate(g,t,c)
            gate_seconds+=time.perf_counter()-start
            v=oracle_step(v,ids,g,t,c)
            if mode=='round7':
                measured=vector(r.chain.a,r.at,ids)
            else:
                measured=vector(r.sites,r.order,ids)
                peak.append(max(a.shape[-1] for a in r.sites))
            worst=max(worst,float(np.max(abs(v-measured))))
        assert worst<1e-11
        if mode=='round7':
            rec=r.stats()
        else:
            rec=dict(max_bond=max(peak),peak_entries=r.peak_entries,peak_trace=peak,
                     rank_evaluations=r.rank_evaluations,plans=r.plans,changed_layouts=r.replans_changed,rebuilds=r.rebuilds)
        rec.update(checkpoints=len(gates),amplitudes_per_checkpoint=len(ids),
                   max_amplitude_error=worst,gate_seconds=gate_seconds)
        out[mode]=rec
    assert out['offline']['max_bond']==cert['optimal_fixed_prefix_peak']
    assert cert['optimal_final']<=out['online']['max_bond']<=out['offline']['max_bond']
    return out

if __name__=='__main__':
    edges=json.loads(Path(__file__).with_name('edges.json').read_text())
    out=dict(backend=BACKEND,numpy=np.__version__,primary=run_case(14,edges,True))
    # Independent brute-force fixed-order verification on seven wires.
    from itertools import permutations
    n=7
    small=[(i,j) for i,j in edges if i<n and j<n]
    _,_,cert=certify(n,small)
    ids=np.arange(1<<n)
    phases=np.ones(len(ids))/np.sqrt(len(ids))
    measured={}
    for i,j in small:
        phases*=1-2*(((ids>>i)&1)*((ids>>j)&1))
        for mask in range(1,(1<<n)-1):
            left=[q for q in range(n) if mask>>q&1]
            right=[q for q in range(n) if not mask>>q&1]
            a=phases.reshape((2,)*n).transpose([n-1-q for q in left+right])
            rank=int(np.linalg.matrix_rank(a.reshape(1<<len(left),-1)))
            measured[mask]=max(measured.get(mask,1),rank)
    best=1<<n
    for order in permutations(range(n)):
        mask=0
        peak=1
        for q in order[:-1]:
            mask|=1<<q
            peak=max(peak,measured[mask])
        best=min(best,peak)
    assert best==cert['optimal_fixed_prefix_peak']
    out['brute_force_control']=dict(permutations=5040,peak=best)
    out['controls']={}
    for seed in (801,802,803):
        rng=np.random.default_rng(seed)
        e=[(i,j) for i in range(10) for j in range(i+1,10) if rng.random()<.5]
        rng.shuffle(e)
        out['controls'][str(seed)]=run_case(10,e)
    print(json.dumps(out,indent=2))
