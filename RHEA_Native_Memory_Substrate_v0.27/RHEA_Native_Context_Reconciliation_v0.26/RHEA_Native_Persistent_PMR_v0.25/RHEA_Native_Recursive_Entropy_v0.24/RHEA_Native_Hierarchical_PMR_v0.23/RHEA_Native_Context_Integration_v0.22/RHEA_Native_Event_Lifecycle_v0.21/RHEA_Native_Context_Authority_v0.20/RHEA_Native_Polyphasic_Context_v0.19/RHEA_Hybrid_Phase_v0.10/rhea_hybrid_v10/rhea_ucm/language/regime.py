"""Experimental regime controller; native Bayes, explicit candidate policy.
Caller supplies authenticated provenance externally. Not a semantic truth detector.
"""
import math
import json
import threading
from .grammar import Grammar
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod

class RegimeLearner:
    def __init__(self, context, threshold=4., confirmations=3, capacity=4096):
        self.context=context; self.threshold=threshold; self.confirmations=confirmations
        self.capacity=capacity; self.models=[(.3,.05)]; self.active=0
        self.candidate=None; self.count=0; self.seen={}; self.groups=set(); self.receipts=[]
        self.crypto=RHEACryptoMethod(); self.grammar=Grammar(); self.lock=threading.RLock()
    def update(self, model, x, s):
        m,u=model
        return self.grammar.Bayes(m,u,x,s), max(1e-6,1/math.hypot(1/u,1/s))
    def distance(self, model,x,s):
        return abs(x-model[0])/math.hypot(model[1],s)
    def observe(self, evidence_id, group, x, s=.05):
        if not all(isinstance(v,str) and 0<len(v)<=1024 for v in (evidence_id,group)) or not math.isfinite(x) or abs(x)>1e6 or not 1e-6<=s<=1e6: raise ValueError('invalid evidence')
        with self.lock:
            if len(self.receipts)>=self.capacity: raise RuntimeError('capacity')
            payload=(group,x,s); models=self.models.copy(); active=self.active; candidate=self.candidate; count=self.count
            z=self.distance(models[active],x,s)
            if evidence_id in self.seen: status='duplicate' if self.seen[evidence_id]==payload else 'conflict'
            elif group in self.groups: status='correlated'
            elif z<=self.threshold:
                models[active]=self.update(models[active],x,s); candidate=None; count=0; status='accepted'
            else:
                if candidate is None or self.distance(candidate,x,s)>self.threshold:
                    candidate=(x,s); count=1
                else:
                    candidate=self.update(candidate,x,s); count+=1
                status='abstain'
                if count>=self.confirmations:
                    matches=[i for i,m in enumerate(models) if i!=active and self.distance(m,candidate[0],candidate[1])<=self.threshold]
                    if matches: active=min(matches,key=lambda i:self.distance(models[i],candidate[0],candidate[1])); status='recover'
                    elif len(models)<16: models.append(candidate); active=len(models)-1; status='transition'
                    else: status='abstain_capacity'
                    candidate=None; count=0
            result=dict(sequence=len(self.receipts),evidence_id=evidence_id,group=group,value=x,sigma=s,status=status,z=z,active=active,models=models,candidate=candidate,count=count)
            receipt=self.crypto.seal(json.dumps(result,allow_nan=False).encode(),context=self.context,purpose='regime')
            self.receipts.append(receipt); self.models=models; self.active=active; self.candidate=candidate; self.count=count
            if status!='conflict': self.seen[evidence_id]=payload
            if status not in ('duplicate','conflict','correlated'): self.groups.add(group)
            return result
    def verify(self):
        return [json.loads(self.crypto.open(r,context=self.context,purpose='regime')) for r in self.receipts]
