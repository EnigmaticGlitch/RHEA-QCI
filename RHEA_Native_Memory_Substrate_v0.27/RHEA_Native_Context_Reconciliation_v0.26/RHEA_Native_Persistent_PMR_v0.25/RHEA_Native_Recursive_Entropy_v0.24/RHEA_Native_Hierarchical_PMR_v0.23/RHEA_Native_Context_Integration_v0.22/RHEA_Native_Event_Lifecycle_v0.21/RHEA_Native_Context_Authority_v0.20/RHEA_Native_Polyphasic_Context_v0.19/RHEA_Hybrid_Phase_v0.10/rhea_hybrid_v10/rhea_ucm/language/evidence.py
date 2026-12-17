"""Session-local provenance gate for the native Bayesian operator.
Identity and independence are supplied by a trusted caller, not inferred.
"""
import hashlib
import json
import math
import threading
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
from .grammar import Grammar

class EvidenceLearner:
    def __init__(self, context, capacity=4096):
        if not isinstance(context,str) or not context or len(context.encode())>4096 or not 1<=capacity<=100000:
            raise ValueError('invalid configuration')
        self.context=context
        self.capacity=capacity
        self._crypto=RHEACryptoMethod()
        self._lock=threading.RLock()
        self._seen={}
        self._groups=set()
        self._receipts=[]
        self._mu=.30
        self._sigma=.05
        self._grammar=Grammar()
        self._closed=False

    @property
    def state(self):
        with self._lock:
            return self._mu,self._sigma

    def observe(self, *, evidence_id, group, value, sigma):
        if not all(isinstance(s,str) and 0<len(s.encode())<=1024 for s in (evidence_id,group)):
            raise ValueError('invalid provenance')
        value,sigma=float(value),float(sigma)
        if not math.isfinite(value) or abs(value)>1e6 or not math.isfinite(sigma) or not 1e-6<=sigma<=1e6:
            raise ValueError('invalid observation')
        payload=dict(evidence_id=evidence_id,group=group,value=value,sigma=sigma)
        digest=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).digest()
        with self._lock:
            if self._closed or len(self._receipts)>=self.capacity:
                raise RuntimeError('closed or capacity exhausted')
            prior=self._mu,self._sigma
            if evidence_id in self._seen:
                status='duplicate' if self._seen[evidence_id]==digest else 'conflict'
            elif group in self._groups:
                status='correlated'
            else:
                status='accepted'
            mu,s=prior
            if status=='accepted':
                mu=self._grammar.Bayes(mu,s,value,sigma)
                s=max(1e-6,1/math.hypot(1/s,1/sigma))
            result=dict(payload,status=status,prior=prior,posterior=(mu,s),sequence=len(self._receipts))
            receipt=self._crypto.seal(json.dumps(result,allow_nan=False).encode(),context=self.context,purpose='evidence')
            self._receipts.append(receipt)
            if status!='conflict': self._seen[evidence_id]=digest
            if status=='accepted': self._groups.add(group)
            self._mu,self._sigma=mu,s
            return status,(mu,s)

    def receipts(self):
        with self._lock: return tuple(self._receipts)

    def verify(self):
        with self._lock:
            return [json.loads(self._crypto.open(r,context=self.context,purpose='evidence')) for r in self._receipts]

    def reseal(self):
        with self._lock: return self._crypto.reseal()

    def close(self):
        with self._lock:
            self._crypto.close(); self._closed=True
            self._seen.clear(); self._groups.clear(); self._receipts.clear()
