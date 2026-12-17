"""Budget sensitivity on seeded graph CZ sequences, using exact prefix optima."""
import json
import random
from qci import analyze
from planner import cut_table,layout,toggle

def study():
    records=[]
    for n in (8,10,12):
        for seed in range(12):
            rng=random.Random(1000*n+seed)
            edges=[[i,j] for i in range(n) for j in range(i+1,n) if rng.random()<0.45]
            rng.shuffle(edges)
            rows=[0]*n
            optimal=1
            for a,b in edges:
                toggle(rows,a,b)
                optimal=max(optimal,layout(cut_table(rows),n)[1])
            data=dict(qubits=n,edges=edges)
            for multiplier in (1,2):
                for limit in (64,256,1024,4096):
                    result=analyze(data,optimal*multiplier,limit)
                    assert result['status']!='infeasible'
                    records.append(dict(n=n,seed=seed,optimal=optimal,multiplier=multiplier,
                                        limit=limit,status=result['status'],cost=result['rank_evaluations']))
    return records

if __name__=='__main__':
    print(json.dumps(study(),indent=2))
