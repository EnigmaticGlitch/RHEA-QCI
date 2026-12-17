import json
import platform
import time
import numpy as np
from mps import BondLimit
from online import CountedChain,Online
from round3 import BACKEND

def bell(m,direct,online=True,cap=64):
    n=2*m
    r=Online(n,cap) if online else CountedChain(n,cap)
    def gate(*g):
        r.gate(*g)
        if not online:
            assert r.reseal() and not r.reseal()
            r.drive(5)
    start=time.perf_counter()
    for i in range(m):
        left=i if direct else 2*i
        right=m+i if direct else left+1
        gate('H',left)
        gate('CX',right,left)
    if not direct:
        for i in range(m):
            for pos in range(2*i,i,-1):
                try:
                    gate('SWAP',pos,pos-1)
                except BondLimit as exc:
                    return dict(rejected_rank=exc.rank,svds_attempted=r.svds,seconds=time.perf_counter()-start)
    # A phase on the last logical right partner must transfer to the
    # corresponding left partner when decoding the Bell states.
    if online:
        gate('T',n-1)
        for i in range(m):
            gate('CX',m+i,i)
            gate('H',i)
        a=r.amplitude([0]*n)
        bits=[0]*n
        bits[m-1]=1
        b=r.amplitude(bits)
        expected=np.array([1+np.exp(1j*np.pi/4),1-np.exp(1j*np.pi/4)])/2
        err=float(abs(expected-[a,b]).max())
        assert err<1e-11
        return dict(**r.stats(),amplitude_error=err,seconds=time.perf_counter()-start)
    return dict(max_bond=r.max_bond,svds_attempted=r.svds,seconds=time.perf_counter()-start)

def dense_tests():
    rng=np.random.default_rng(744)
    worst=0.
    checkpoints=0
    routes=0
    for n in (4,6,8):
        for trial in range(4):
            r=Online(n)
            ids=np.arange(2**n)
            v=np.zeros(len(ids),complex)
            v[0]=1
            bits=[[(i>>j)&1 for j in range(n)] for i in ids]
            for _ in range(48):
                t,c=map(int,rng.choice(n,2,replace=False))
                name=str(rng.choice(['H','T','CX','SWAP']))
                r.gate(name,t,c if name in ('CX','SWAP') else None)
                if name=='H':
                    v=(np.where((ids>>t)&1,-v,v)+v[ids^(1<<t)])/np.sqrt(2)
                elif name=='T':
                    v[(ids&(1<<t))!=0]*=np.exp(1j*np.pi/4)
                elif name=='CX':
                    v=v[ids^(((ids>>c)&1)<<t)]
                else:
                    flip=((ids>>c)^(ids>>t))&1
                    v=v[ids^(flip<<c)^(flip<<t)]
                e=max(abs(r.amplitude(b)-x) for b,x in zip(bits,v))
                worst=max(worst,float(e))
                checkpoints+=1
            routes+=r.routes
    assert worst<1e-12 and routes>0
    return dict(checkpoints=checkpoints,max_error=worst,routing_swaps=routes)

def graph_test():
    # Fixed graph, chosen before evaluating cuts. Enumerate every balanced cut.
    n=14
    rng=np.random.default_rng(701)
    edges=[(i,j) for i in range(n) for j in range(i+1,n) if rng.random()<.5]
    rows=[0]*n
    for i,j in edges:
        rows[i]|=1<<j
        rows[j]|=1<<i
    full=(1<<n)-1
    ranks=[0]*(full+1)
    best=[0]*(full+1)
    parent=[0]*(full+1)
    hist={}
    for mask in range(1,full+1):
        outside=full^mask
        pivots={}
        qubits=[q for q in range(n) if mask & (1<<q)]
        for q in qubits:
            v=rows[q]&outside
            while v:
                p=v.bit_length()-1
                if p not in pivots:
                    pivots[p]=v
                    break
                v^=pivots[p]
        rank=ranks[mask]=len(pivots)
        if len(qubits)==n//2:
            hist[rank]=hist.get(rank,0)+1
        q=min(qubits,key=lambda j:best[mask^(1<<j)])
        parent[mask]=q
        best[mask]=max(rank,best[mask^(1<<q)])
    mask=full
    order=[]
    while mask:
        q=parent[mask]
        order.append(q)
        mask^=1<<q
    order.reverse()
    needed=2**min(hist)
    r=Online(n,needed//2)
    for q in range(n):
        r.gate('H',q)
    try:
        for i,j in edges:
            r.gate('H',j)
            r.gate('CX',j,i)
            r.gate('H',j)
    except BondLimit as exc:
        failed=exc.rank
    else:
        raise AssertionError("mandatory rank failure missing")
    # Independent complex-valued SVD for one fixed balanced cut.
    ids=np.arange(1<<n)
    signs=np.zeros(len(ids),dtype=int)
    for i,j in edges:
        signs^=((ids>>i)&(ids>>j)&1)
    v=(1-2*signs)/np.sqrt(len(ids))
    crosscheck=int(np.linalg.matrix_rank(v.reshape(128,128)))
    ordered=v.reshape((2,)*n).transpose([n-1-q for q in order])
    witness=[int(np.linalg.matrix_rank(ordered.reshape(1<<j,-1))) for j in range(1,n)]
    assert max(witness)==2**best[full] and crosscheck==2**ranks[(1<<(n//2))-1]
    r=Online(n,128)
    for q in range(n):
        r.gate('H',q)
    for i,j in edges:
        r.gate('H',j)
        r.gate('CX',j,i)
        r.gate('H',j)
    # Contract all physical amplitudes in tensor order, then permute into logical order.
    state=np.ones((1,1),complex)
    for site in r.chain.a:
        a=site.cpu().numpy() if hasattr(site,'cpu') else site
        state=np.tensordot(state,a,axes=(-1,0)).reshape(-1,a.shape[-1])
    physical=sum(((ids>>q)&1)<<(n-1-i) for i,q in enumerate(r.at))
    err=float(abs(state[:,0][physical]-v).max())
    assert err<1e-11 and sum(hist.values())==3432
    return dict(edges=edges,cut_rank_histogram=hist,minimum_balanced_bond=needed,
                fixed_cut_svd_rank=crosscheck,optimal_final_bond=2**best[full],
                witness_order=order,witness_dense_ranks=witness,rejected_at_cap=needed//2,rejected_rank=failed,
                high_cap=r.stats(),all_amplitudes_error=err)

if __name__=='__main__':
    out=dict(backend=BACKEND,python=platform.python_version(),numpy=np.__version__,
             fixed_cap64=bell(7,False,False),fixed_cap128=bell(7,False,False,128),
             rearranged=[bell(m,False) for m in (7,32,128)],
             direct=[bell(m,True) for m in (7,32,128)],dense=dense_tests(),graph=graph_test())
    print(json.dumps(out,indent=2))
