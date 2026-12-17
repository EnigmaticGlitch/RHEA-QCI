"""Run Round 3 from this directory. No network or user data required."""
import json
import math
import platform
from decimal import Decimal, localcontext
import numpy as np
import round2 as legacy
from register import BACKEND, Register

rng = np.random.default_rng(20261207)
results = dict(seed=20261207, backend=BACKEND, python=platform.python_version(), numpy=np.__version__)
results["legacy_controls"] = dict(sweep=legacy.sweep(), lifetime=legacy.lifetime(), bell=legacy.bell())
assert results["legacy_controls"]["sweep"]["equal_radius"]["max_phase_error_deg"] > 80
assert results["legacy_controls"]["lifetime"]["equal"]["first_identical"] == 22

# Compare the new physical offsets with the original native operation while both
# are measurable. Include idle and active states, avoiding the rounding boundary.
max_offset_error = 0.
for n in [1,4,12]:
    for r in [.06,.12]:
        for _ in range(20):
            s = legacy.unit(rng.normal(size=(1,2**n))+1j*rng.normal(size=(1,2**n)))
            old, mask = legacy.reset(legacy.encode(s*r/legacy.SCALE),legacy.EQUAL,'shared')
            reg = Register(s[0],r)
            assert reg.reseal() == mask.all() == (r >= .08)
            actual = reg.direction()*math.ldexp(reg.mantissa,reg.exponent)
            max_offset_error = max(max_offset_error,float(np.max(abs(actual-legacy.raw(old)[0]))))
assert max_offset_error < 1e-14
results["native_offset_check"] = dict(cases=120,max_abs_error=max_offset_error)

# Sample the same equatorial grid as Round 2, cycling a physical drive and trigger.
angles = 2*np.pi*np.arange(256)/256
max_phase_error = 0.
for g in 2*np.pi*np.arange(32)/32:
    for phi in angles:
        source = np.exp(1j*g)*np.array([1,np.exp(1j*phi)])/np.sqrt(2)
        reg = Register(source)
        assert reg.reseal() and not reg.reseal()
        reg.drive(5)
        assert reg.reseal()
        a,b = reg.direction()
        err = abs(np.angle(a.conjugate()*b*np.exp(-1j*phi)))
        max_phase_error = max(max_phase_error,float(np.rad2deg(err)))
assert max_phase_error < 1e-10
results["phase_grid"] = dict(states=8192,events_per_state=2,max_error_degrees=max_phase_error)

# Check inclusive threshold behavior using adjacent representable radii.
radii = [np.nextafter(.08,0.),.08,np.nextafter(.08,1.)]
decisions = [Register([1,0],r).reseal() for r in radii]
assert decisions == [False,True,True]
results["threshold_below_equal_above"] = decisions

plus, minus = Register([1,1]), Register([1,-1])
for _ in range(10000):
    plus.reseal(forced=True)
    minus.reseal(forced=True)
with localcontext() as ctx:
    ctx.prec = 70
    radius_ref = Decimal.from_float(.12)*Decimal.from_float(.2)**10000
    radius = Decimal.from_float(plus.mantissa)*Decimal(2)**plus.exponent
    radius_rel_error = float(abs(radius/radius_ref-1))
assert radius_rel_error < 1e-12
assert not plus.reseal()
plus.gate('H',0)
minus.gate('H',0)
weights = [float(abs(plus.direction()[0])**2),float(abs(minus.direction()[1])**2)]
assert min(weights)>1-1e-12
results["forced_lifetime"] = dict(events=10000, exponent=plus.exponent,
    radius_log10=float(radius_ref.log10()),relative_radius_error=radius_rel_error,correct_weights=weights)

reg = Register([1,1j])
for _ in range(10000):
    assert reg.reseal() and not reg.reseal()
    reg.drive(5)
results["driven_cycles"] = dict(events=10000,idle_checks=10000,drive=5,
                                ending_radius=math.ldexp(reg.mantissa,reg.exponent))

# Independent dense Kronecker reference, least-significant qubit first.
I = np.eye(2)
P0,P1 = np.diag([1,0]),np.diag([0,1])
X = np.array([[0,1],[1,0]])
T = np.diag([1,np.exp(1j*np.pi/4)])
def tensor(n, ops):
    out = np.array([[1.]])
    for q in reversed(range(n)):
        out = np.kron(out,ops.get(q,I))
    return out

def dense(n,name,t,c):
    if name == 'CX':
        return tensor(n,{c:P0}) + tensor(n,{c:P1,t:X})
    return tensor(n,{t:legacy.H if name=='H' else T})

max_amp = max_tv = max_norm = 0.
for n in [2,3,5]:
    cache = {}
    for trial in range(8):
        source = rng.normal(size=2**n)+1j*rng.normal(size=2**n)
        ref = source/np.linalg.norm(source)
        reg = Register(source)
        for step in range(96):
            name = ['H','T','CX'][int(rng.integers(3))]
            t,c = map(int,rng.choice(n,size=2,replace=False))
            c = c if name=='CX' else None
            key = (name,t,c)
            if key not in cache:
                cache[key] = dense(n,*key)
            reg.gate(*key)
            ref = cache[key] @ ref
            assert reg.reseal() and not reg.reseal()
            reg.drive(5)
            v = reg.direction()
            max_amp = max(max_amp,float(np.max(abs(v-ref))))
            max_tv = max(max_tv,float(np.abs(abs(v)**2-abs(ref)**2).sum()/2))
            max_norm = max(max_norm,float(abs(np.linalg.norm(v)-1)))
assert max(max_amp,max_tv,max_norm)<1e-12
results["circuits"] = dict(circuits=24,depth=96,gate_checkpoints=2304,
    max_amplitude_error=max_amp,max_probability_half_l1=max_tv,max_norm_error=max_norm)
print(json.dumps(results,indent=2))
