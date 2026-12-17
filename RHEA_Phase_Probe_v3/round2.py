"""Run with Python and NumPy. All event operations use the supplied RHEA harness."""
import json
import sys
import numpy as np
from RHEA_Hybrid_Reseal_Stability_Harness_v1 import apply_reseal_reset, compute_trigger_score

ANCHOR = (0.226667, 0.643333)
SCALE = 0.12
H = np.array([[1., 1.], [1., -1.]]) / np.sqrt(2)
I = np.eye(2)
DEFAULT = np.diag([0.45, 0.35])
EQUAL = 0.2 * I

def encode(states):
    # Adjacent amplitudes occupy E,T, independently in real and imaginary lanes.
    pairs = states.reshape(len(states), -1, 2)
    return np.stack((pairs.real, pairs.imag), axis=1) * SCALE + ANCHOR

def reset(encoded, matrix, natural=False):
    e, t = np.moveaxis(encoded, -1, 0)
    zero = np.zeros_like(e)
    score = compute_trigger_score(e, t, *ANCHOR, zero, zero, "radius", 1., 0.5)
    if natural == "shared":
        radius = np.sqrt(np.sum(score**2, axis=(1,2), keepdims=True))
        mask = np.broadcast_to(radius >= 0.08, e.shape)
    else:
        mask = score >= 0.08 if natural else np.ones_like(e, dtype=bool)
    a, b = matrix[0]
    c, d = matrix[1]
    new = apply_reseal_reset(e,t,mask,*ANCHOR,a,d,b,c,None)
    return np.stack(new, axis=-1), mask

def raw(encoded):
    v = encoded - ANCHOR
    return (v[:,0] + 1j*v[:,1]).reshape(len(v), -1)

def unit(v):
    return v / np.linalg.norm(v, axis=1, keepdims=True)

def fidelity(a,b):
    return np.abs(np.sum(unit(a).conj()*unit(b),axis=1))**2

def sweep():
    phi = 2*np.pi*np.arange(256)/256
    gamma = 2*np.pi*np.arange(32)/32
    equator = np.column_stack((np.ones_like(phi), np.exp(1j*phi)))/np.sqrt(2)
    states = (np.exp(1j*gamma[:,None,None])*equator).reshape(-1,2)
    results = {}
    for name,matrix in [('default',DEFAULT),('equal',EQUAL)]:
        for natural in (False,True,"shared"):
            out,mask = reset(encode(states),matrix,natural)
            decoded = unit(raw(out))
            xy = 2*decoded[:,0].conj()*decoded[:,1]
            angle_error = np.abs(np.angle(xy*np.exp(-1j*np.tile(phi,32))))
            f = fidelity(states,decoded)
            gauge = decoded.reshape(32,256,2)
            same = np.abs(np.sum(gauge[0].conj()*gauge,axis=-1))**2
            results[name+{False:'_forced', True:'_radius', 'shared':'_shared'}[natural]] = {
                'min_fidelity':float(f.min()), 'max_phase_error_deg':float(np.rad2deg(angle_error.max())),
                'min_global_phase_equivalence_fidelity':float(same.min()),
                'triggered_lanes':int(mask.sum()),'total_lanes':int(mask.size)}
            if not natural:
                assert np.allclose(f, (np.trace(matrix)**2)/(2*np.sum(matrix**2)))
    return results

def bell():
    # Bell labels are used only by the scorer. CNOT is a probe-supplied wire permutation.
    # Big-endian ordering. Pair across the FIRST qubit for the native Hadamard.
    states = np.array([[1,0,0,1],[1,0,0,-1],[0,1,1,0],[0,1,-1,0]])/np.sqrt(2)
    target = [0,2,1,3]
    results = {}
    for name, matrix in [('default',DEFAULT),('equal',EQUAL)]:
        post,_ = reset(encode(states),matrix)
        cnot = raw(post)[:,[0,1,3,2]]
        routed = cnot[:,[0,2,1,3]]
        gated,_ = reset(encode(routed),0.5*H)
        output = unit(raw(gated)[:,[0,2,1,3]])
        weights = np.abs(output)**2
        assert np.array_equal(weights.argmax(axis=1),target)
        results[name] = weights[np.arange(4),target].tolist()
    return results

def register_sweep():
    rng = np.random.default_rng(20261206)
    results = {}
    for qubits in (1,2,4,8,12):
        shape = (64, 2**qubits)
        states = unit(rng.normal(size=shape) + 1j*rng.normal(size=shape))
        enc, mask = reset(encode(states),EQUAL,"shared")
        assert mask.all()
        out = raw(enc)
        f = fidelity(states,out)
        assert f.min() > 1-1e-12
        # Subthreshold control ensures that sharing the trigger is conditional.
        untouched, quiet = reset(encode(0.5*states),EQUAL,"shared")
        assert not quiet.any() and np.array_equal(untouched, encode(0.5*states))
        results[qubits] = float(f.min())
    return results

def lifetime():
    states = np.array([[1.,1.],[1.,-1.]])/np.sqrt(2)
    results = {}
    for name,matrix in [('default',DEFAULT),('equal',EQUAL)]:
        enc = encode(states)
        first_low = first_identical = first_zero = None
        for k in range(1,129):
            enc,_ = reset(enc,matrix)
            v = raw(enc)
            if first_identical is None and np.array_equal(v[0],v[1]):
                first_identical = k
            if np.any(np.linalg.norm(v,axis=1)==0):
                first_zero = k
                break
            if first_low is None and fidelity(states,v).min()<0.9:
                first_low = k
        enc = encode(states)
        natural_counts = []
        for _ in range(3):
            enc,mask = reset(enc,matrix,True)
            natural_counts.append(int(mask.sum()))
        results[name] = dict(first_below_90pct=first_low,first_identical=first_identical,
                             first_zero_norm=first_zero,natural_counts=natural_counts)
    return results

if __name__ == '__main__':
    print(json.dumps(dict(python=sys.version.split()[0],numpy=np.__version__,
                          phase_sweep=sweep(),shared_register_min_fidelity=register_sweep(),bell=bell(),lifetime=lifetime()),indent=2))
