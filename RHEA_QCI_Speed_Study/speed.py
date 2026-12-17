import json, platform, random, statistics, time
from collections import Counter
import numpy as np
import qci, baseline92
from round3 import BACKEND, DEVICE, torch
from compiled import GraphRegister
from planner import toggle
def sample(n,seed,family):
    wires=list(range(n))
    random.Random(seed).shuffle(wires)
    path=list(zip(wires,wires[1:]))
    mids=list(range(3,n-1,4))
    if family=='fan':
        chords=[(wires[0],wires[k]) for k in mids]
    elif family=='separated':
        chords=[(wires[k-3],wires[k]) for k in mids]
    else:
        chords=[(wires[k],wires[k+n//2]) for k in range(0,n//2,2)]
    # Build, perturb, then remove in reverse order. Planner receives edges in sequence.
    return dict(qubits=n,edges=[list(x) for x in path+chords+chords[::-1]])


def simulation(module,g,cap):
    n=g['qubits']
    r=GraphRegister(n,list(range(n)))
    for i in range(n):
        r.gate('H',i)
    for a,b in g['edges']:
        r.gate('H',b)
        rows=r.rows.copy()
        toggle(rows,a,b)
        result=module.plan_update(rows,r.order,cap,256)
        if result['status']!='feasible':
            return result['status']
        r.order=result['order']
        r.gate('CX',b,a)
        r.gate('H',b)
    # Read amplitudes on two extreme strings. Paired chord toggles leave a path.
    for bit in (0,1):
        v=np.ones(1,complex)
        for tensor in r.sites:
            a=tensor.cpu().numpy() if hasattr(tensor,'cpu') else tensor
            v=v@a[:,bit,:]
        assert abs(v.item()*2**(n/2)-(-1)**(bit*(n-1)))<1e-10
    return 'feasible'

def batch(mode,n,family,trial):
    times=[0.,0.]
    counts=Counter()
    pairs=[]
    for seed in range(1,5):
        g=sample(n,seed,family)
        for cap in ((4,8) if mode=='planner' else (8,)):
            statuses=[None,None]
            elapsed=[0.,0.]
            for i in ([0,1] if (seed+trial)%2 else [1,0]):
                module=[baseline92,qci][i]
                if DEVICE=='cuda': torch.cuda.synchronize()
                t=time.perf_counter_ns()
                status=(module.analyze(g,cap,256)['status'] if mode=='planner' else simulation(module,g,cap))
                if DEVICE=='cuda': torch.cuda.synchronize()
                elapsed[i]=(time.perf_counter_ns()-t)/1e6
                statuses[i]=status
            counts[tuple(statuses)]+=1
            pairs.append(dict(seed=seed,cap=cap,status=statuses,ms=elapsed))
            if statuses==['feasible','feasible']:
                times=[a+b for a,b in zip(times,elapsed)]
    return dict(ms=times,pairs=pairs)

if __name__=='__main__':
    records=[]
    for mode in ('planner','simulation'):
        for n in ((16,32,64) if mode=='planner' else (32,64)):
            for family in ('fan','separated','crossing'):
                batch(mode,n,family,0)
                runs=[batch(mode,n,family,t) for t in range(1,6)]
                med=[statistics.median(x['ms'][i] for x in runs) for i in (0,1)]
                records.append(dict(mode=mode,n=n,family=family,med=med,runs=runs))
                print(mode,n,family,[round(v,2) for v in med],flush=True)
    with open('timings.json','w') as f:
        json.dump(dict(python=platform.python_version(),numpy=np.__version__,backend=BACKEND,records=records),f)
