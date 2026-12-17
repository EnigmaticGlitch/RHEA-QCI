"""Experimental adapter: native trust and entropy observer; not truth calibration."""
import math
from .regime import RegimeLearner
from rhea_ucm.utils.trust_logic import QuantumAdversarialBayesianTrust
from rhea_ucm.utils.entropy_analysis import EntropyAnalyzer

class GovernedRegime(RegimeLearner):
    def __init__(self, context, *, trust_floor=.35, window=16, **kwargs):
        super().__init__(context, **kwargs)
        self.authority=QuantumAdversarialBayesianTrust()
        self.observer=EntropyAnalyzer(window=window)
        self.trust_floor=trust_floor
        self.governance_receipts=[]
    def observe(self, evidence_id, group, x, s=.05):
        import json
        with self.lock:
            if not isinstance(x,(int,float)) or not math.isfinite(x) or not 0<=x<=1 or not math.isfinite(s) or not 1e-6<=s<=1e6 or not all(isinstance(v,str) and 0<len(v)<=1024 for v in (evidence_id,group)):
                raise ValueError('invalid normalized evidence')
            if len(self.receipts)>=self.capacity: raise RuntimeError('capacity')
            fresh=evidence_id not in self.seen and group not in self.groups
            model=self.models[self.active]
            z=self.distance(model,x,s)
            original=self.confirmations
            audit={'fresh':fresh,'z':z,'trust':None,'entropy_alert':None,'required':original}
            if fresh:
                # Bounded residual proxy, not Shannon entropy.
                residual=abs(x-model[0])
                snap=self.observer.update(residual)
                candidate=self.candidate if self.candidate is not None else (x,s)
                t=self.authority.update('candidate',x,abs(x-candidate[0]),candidate[0])
                audit.update(trust=t,entropy_alert=bool(snap['alert']))
                # Conservative experimental gate: native signals may delay, never accelerate.
                if t<self.trust_floor or snap['alert']:
                    self.confirmations=original+2
                audit['required']=self.confirmations
            try:
                result=super().observe(evidence_id,group,x,s)
            finally:
                self.confirmations=original
            audit['result']=result
            self.governance_receipts.append(self.crypto.seal(json.dumps(audit,allow_nan=False).encode(),context=self.context,purpose='governance'))
            return result
