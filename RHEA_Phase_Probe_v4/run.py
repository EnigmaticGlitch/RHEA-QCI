import json
import time
import numpy as np
from sparse import SparseRegister
from round3 import Register, BACKEND

def step(r, gate):
    r.gate(*gate)
    assert r.reseal() and not r.reseal()
    r.drive(5)

rng = np.random.default_rng(20261207)
max_err = max_prob_err = 0.
decisions = ties = checked = 0
for n in (2,4,8,12):
    for _ in range(6):
        s = SparseRegister(n)
        zero = np.zeros(1<<n)
        zero[0] = 1
        d = Register(zero)
        for j in range(60):
            t,c = map(int,rng.choice(n,2,replace=False))
            name = rng.choice(['H','T','CX'])
            gate = (name,t,c if name=='CX' else None)
            step(s,gate)
            step(d,gate)
            ref = d.direction()
            idx, amp = s.arrays()
            decoded = np.zeros_like(ref)
            decoded[idx] = amp
            assert np.unique(idx).size == len(idx)
            max_err = max(max_err,float(np.abs(ref-decoded).max()))
            q = int(rng.integers(n))
            p = float((abs(ref[(np.arange(len(ref)) & (1<<q))!=0])**2).sum())
            pred = s.p_one(q)
            max_prob_err = max(max_prob_err,abs(p-pred))
            if abs(p-.5)>1e-10:
                assert (pred>.5) == (p>.5)
                decisions += 1
            else:
                ties += 1
            checked += 1
assert max(max_err,max_prob_err)<1e-12
print_data = dict(backend=BACKEND, seed=20261207, checkpoints=checked,decisions=decisions,
                  near_ties=ties,max_amplitude_error=max_err,max_probability_error=max_prob_err)

def cat_decision(n, phase_steps, events=True):
    s = SparseRegister(n)
    def apply(gate):
        if events:
            step(s,gate)
        else:
            s.gate(*gate)
    apply(('H',0))
    for q in range(1,n):
        apply(('CX',q,0))
    for _ in range(phase_steps):
        apply(('T',n-1))
    for q in reversed(range(1,n)):
        apply(('CX',q,0))
    apply(('H',0))
    return s.p_one(0),s.peak

cat = []
for n in (4,12,32,63):
    start = time.perf_counter()
    obs = [cat_decision(n,k) for k in range(8)]
    bare = [cat_decision(n,k,events=False) for k in range(8)]
    assert obs == bare
    expected = np.sin(np.arange(8)*np.pi/8)**2
    err = float(np.max(np.abs(np.array([p for p,_ in obs])-expected)))
    assert err<1e-12 and max(k for _,k in obs)==2
    cat.append(dict(qubits=n,probabilities=[p for p,_ in obs],peak_terms=2,
                    max_error=err,identical_without_reseal=(obs==bare),seconds=time.perf_counter()-start))
print_data['cat_phase']=cat

growth = []
for n in (4,8,12,16,20):
    s = SparseRegister(n)
    start = time.perf_counter()
    for q in range(n):
        step(s,('H',q))
    elapsed = time.perf_counter()-start
    assert s.peak==1<<n and abs(s.p_one(n-1)-.5)<1e-12
    growth.append(dict(qubits=n,terms=s.peak,persistent_array_bytes=24*s.peak,
                       max_candidate_terms=s.max_candidates,seconds=elapsed))
print_data['support_growth']=growth
print(json.dumps(print_data,indent=2))
