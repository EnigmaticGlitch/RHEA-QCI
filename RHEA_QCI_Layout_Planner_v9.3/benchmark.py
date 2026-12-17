import json
import random
import time
import tracemalloc
from collections import Counter
from qci import plan_update,plan
from planner import toggle

def circuit(n,seed,kind):
    wires=list(range(n))
    rng=random.Random(seed)
    rng.shuffle(wires)
    end=n//2
    prefix=list(zip(wires[:end],wires[1:end+1]))
    tail=list(zip(wires[end:-1],wires[end+1:]))
    if kind=='path':
        edges=prefix+tail
        rng.shuffle(edges)
        return edges
    endpoints={'branch':(end//2,n-1),'cycle':(0,end),'chord':(1,end-1)}
    i,j=endpoints[kind]
    extra=(wires[i],wires[j])
    return prefix+[extra]+tail[:2]+[extra]+tail[2:]

def check(rows,order,cap):
    # Independent binary elimination with sets of column labels.
    assert sorted(order)==list(range(len(rows)))
    for k in range(1,len(order)):
        right=order[k:]
        piv={}
        for q in order[:k]:
            v={j for j in right if rows[q]>>j&1}
            while v:
                j=min(v)
                if j not in piv:
                    piv[j]=v
                    break
                v=v^piv[j]
        assert (1<<len(piv))<=cap

def run(n,seed,kind,old=False,cap=4,limit=256,verify=True):
    rows=[0]*n
    order=list(range(n))
    times=[]; methods=[]; evaluations=0
    for a,b in circuit(n,seed,kind):
        t=time.perf_counter_ns()
        toggle(rows,a,b)
        s=(plan if old else plan_update)(rows,order,cap,limit)
        times.append(time.perf_counter_ns()-t)
        methods.append(s.get('method','search'))
        evaluations+=s['rank_evaluations']
        if s['order'] is None:
            break
        order=s['order']
        if verify:
            check(rows,order,cap)
    return dict(n=n,seed=seed,kind=kind,old=old,status=s['status'],methods=methods,
                evaluations=evaluations,total_ms=sum(times)/1e6,worst_ms=max(times)/1e6)

if __name__=='__main__':
    results=[run(n,seed,kind,old,2 if kind=='path' else 4)
             for n in (32,64) for seed in range(1,4)
             for kind in ('path','branch','cycle','chord') for old in (False,True)]
    # Large path witnesses checked by counting crossing edges instead of elimination.
    for n in (128,256):
        for seed in range(1,4):
            rec=run(n,seed,'path',cap=2,verify=False)
            rows=[0]*n; order=list(range(n))
            for a,b in circuit(n,seed,'path'):
                toggle(rows,a,b)
                order=plan_update(rows,order,2,256)['order']
                assert sorted(order)==list(range(n))
                seen=0;cross=0
                for q in order:
                    cross+=rows[q].bit_count()-2*(rows[q]&seen).bit_count()
                    assert 0<=cross<=1
                    seen|=1<<q
            results.append(rec)
    for rec in results:
        tracemalloc.start()
        run(rec['n'],rec['seed'],rec['kind'],rec['old'],2 if rec['kind']=='path' else 4,verify=False)
        rec['peak_python_bytes']=tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
    print(json.dumps(results,indent=2))
