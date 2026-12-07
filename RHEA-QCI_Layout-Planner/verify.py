"""Exhaustive five-vertex check using a permutation oracle."""
import itertools
from planner import toggle
from qci import plan_update

n=5
edges=list(itertools.combinations(range(n),2))
orders=list(itertools.permutations(range(n)))
def peak(rows,order):
    mask=0
    largest=1
    for q in order[:-1]:
        mask |= 1<<q
        # Count distinct GF(2) row sums without Gaussian elimination.
        span={0}
        for j in range(n):
            if mask>>j&1:
                row=rows[j]&~mask
                span |= {x^row for x in span}
        largest=max(largest,len(span))
    return largest

for bits in range(1<<len(edges)):
    rows=[0]*n
    for i,(a,b) in enumerate(edges):
        if bits>>i&1: toggle(rows,a,b)
    optimum=min(peak(rows,o) for o in orders)
    for cap in (1,2,3,4):
        r=plan_update(rows,list(range(n)),cap,256)
        assert (r['status']=='feasible')==(optimum<=cap)
        if r['order'] is not None:
            assert sorted(r['order'])==list(range(n)) and peak(rows,r['order'])<=cap
print('1024 graphs; 4096 budget decisions verified')
