"""Diagnostic composition of recovered native entropy and PMR operations.
No change to native operators and no autonomous trust feedback.
"""
from collections import deque
from rhea_ucm.utils.entropy_analysis import EntropyAnalyzer
from rhea_ucm.utils.core.recursive_memory import estimate_entropy
import math
import hashlib
import json

def relative_ratio(s,t):
    # Archived Runtime Relativity Eq21 domain; signed diagnostic only.
    return 1+math.log1p(-t)/math.log1p(s) if s>0 and 0<t<1 else None

class NativeEntropyPMR:
    def __init__(self, interpreter, *, field_window=16, observer_window=32):
        if field_window<2 or observer_window<3:raise ValueError("window")
        self.g=interpreter
        self.pmr_samples=deque(maxlen=field_window)
        self.pmr_entropy=deque(maxlen=field_window)
        self.local_entropy=deque(maxlen=field_window)
        self.observers={k:EntropyAnalyzer(window=observer_window) for k in ("epsilon","pmr_entropy","entropy_of_pmr_entropy","entropy_of_epsilon")}
        self.count=0

    def observe(self,value,sigma,identity):
        # Native execution order retained from v0.23.
        g=self.g
        if type(identity) is not str or not identity or not all(math.isfinite(float(x)) for x in (value,sigma)) or sigma<=0:
            raise ValueError("invalid observation")
        key=hashlib.sha256(identity.encode()).hexdigest()
        if key in g.state.evidence_digest:
            raise ValueError("already observed root")
        g.execute(f"Ψ({float(value)!r})")
        t_before=g.state.τ
        returned_delta=g.execute("Δ")
        stored_delta=g.state.Δ
        t_after=g.state.τ
        g.execute("Φ")
        g.execute(f'⧊({float(value)!r},{float(sigma)!r},{json.dumps(identity)})')
        pmr=g.execute("♻")
        self.count+=1
        self.pmr_samples.append(pmr)
        h=estimate_entropy(list(self.pmr_samples))
        self.pmr_entropy.append(h)
        self.local_entropy.append(g.state.ε)
        signals=dict(epsilon=g.state.ε,pmr_entropy=h,
                     entropy_of_pmr_entropy=estimate_entropy(list(self.pmr_entropy)),
                     entropy_of_epsilon=estimate_entropy(list(self.local_entropy)))
        rows={k:self.observers[k].update(v) for k,v in signals.items()}
        return dict(i=self.count,value=value,pmr=pmr,trust=g.state.τ,mu=g.state.μ,sigma=g.state.σ,
                    returned_delta=returned_delta,stored_delta=stored_delta,
                    reseal=t_after<t_before,trust_before=t_before,
                    pre_event_ratio=relative_ratio(returned_delta,t_before),
                    post_event_ratio=relative_ratio(stored_delta,t_after),sign_diff=returned_delta!=stored_delta,
                    channels=rows)
