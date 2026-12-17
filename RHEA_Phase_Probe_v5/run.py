import json
import numpy as np
from adaptive import Adaptive,step
from round3 import Register,BACKEND

def experiment(n,k,split=True):
    a=Adaptive(n,split)
    for q in range(n):
        step(a,'H',q)
    step(a,'CX',n-1,0)
    for _ in range(k):
        step(a,'T',n-1)
    step(a,'CX',n-1,0)
    for q in range(n):
        step(a,'H',q)
    # CX - T^k - CX imprints a phase on odd endpoint parity. H readout
    # yields only all zeros or both endpoints set.
    expect=np.sin(k*np.pi/8)**2
    err=max(abs(a.p_one(q)-(expect if q in (0,n-1) else 0)) for q in range(n))
    b=a.block(0)
    assert b is a.block(n-1) or k==0
    keys,values=b.state.arrays()
    if b is not a.block(n-1):
        leakage=a.p_one(0)+a.p_one(n-1)
    else:
        mismatch=((keys>>b.wires.index(0))^(keys>>b.wires.index(n-1)))&1
        leakage=float(np.sum(abs(values[mismatch==1])**2))
    assert max(err,leakage)<1e-12
    return dict(peak=a.peak_terms,splits=a.splits,merges=a.merges,
                max_marginal_error=float(err),endpoint_mismatch=leakage)

out=dict(backend=BACKEND,seed=20261207)
for n in [8,16,32,63]:
    out[str(n)]=[experiment(n,k) for k in range(8)]
out['disabled_16']=experiment(16,1,False)
rng=np.random.default_rng(out['seed'])
worst=0.
checkpoints=splits=merges=0
for n in [4,8,12]:
    for trial in range(8):
        a=Adaptive(n)
        v=np.zeros(1<<n)
        v[0]=1
        ref=Register(v)
        for j in range(n+64):
            q,c=map(int,rng.choice(n,2,replace=False))
            name=rng.choice(['H','T','CX'])
            if j<n:
                q,name=j,'H'
            gate=(name,q,c if name=='CX' else None)
            step(a,*gate)
            step(ref,*gate)
            worst=max(worst,float(np.max(abs(a.dense_for_test()-ref.direction()))))
            checkpoints+=1
        splits+=a.splits
        merges+=a.merges
assert worst<1e-12
out['random']=dict(checkpoints=checkpoints,max_error=worst,splits=splits,merges=merges)
# CX chain leaves |+>^n invariant, but the conservative merge rule grows blocks.
a=Adaptive(32,limit=4096,skip_plus=False)
for q in range(32):
    step(a,'H',q)
for target in range(1,32):
    try:
        step(a,'CX',target,target-1)
    except MemoryError:
        out['boundary']=dict(blocked_target=target,candidate_limit=a.limit,
                             requested=len(a.block(target).state.keys)*len(a.block(target-1).state.keys))
        break
else:
    raise AssertionError("expected finite-budget failure")
for phased in [False,True]:
    a=Adaptive(32,limit=4096)
    for q in range(32):
        step(a,'H',q)
        if phased:
            step(a,'T',q)
    for target in range(1,32):
        try:
            step(a,'CX',target,target-1)
        except MemoryError:
            assert phased
            out['phased_chain_limit']=dict(target=target,proposed=len(a.block(target).state.keys)*len(a.block(target-1).state.keys))
            break
    else:
        assert not phased
        for q in range(32):
            step(a,'H',q)
        assert max(a.p_one(q) for q in range(32))<1e-12
        out['plus_chain_fixed']=dict(skipped=a.skips,peak=a.peak_terms,max_output_one=max(a.p_one(q) for q in range(32)))
print(json.dumps(out,indent=2))
