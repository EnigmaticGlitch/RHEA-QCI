import json
import random
import time
from collections import Counter
from benchmark import check
from baseline92 import analyze as old
from qci import analyze,signature_certificate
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

def run(n,seed,family,cap):
    graph=sample(n,seed,family)
    out=dict(n=n,seed=seed,family=family,cap=cap)
    for name,func in [('v92',old),('v93',analyze)]:
        t=time.perf_counter()
        r=func(graph,cap,256)
        elapsed=time.perf_counter()-t
        out[name]=dict(status=r['status'],evaluations=r['rank_evaluations'],seconds=elapsed,
                       processed=len(r['steps']),methods=dict(Counter(s['method'] for s in r['steps'])))
        if name=='v93':
            rows=[0]*n
            for (a,b),step in zip(graph['edges'],r['steps']):
                toggle(rows,a,b)
                if step['order'] is not None:
                    assert sorted(step['order'])==list(range(n))
                    check(rows,step['order'],step.get('certified_bond_upper',cap))
    return out

if __name__=='__main__':
    print(json.dumps([run(n,s,f,c) for n in (16,32,64) for s in range(1,5)
                      for f in ('fan','separated','crossing') for c in (4,8)],indent=2))
