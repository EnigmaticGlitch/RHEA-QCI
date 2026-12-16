"""Process-local research boundary for native TrustPropagationBus.
Not a replacement for trust mathematics, not an OS security boundary.
Trusted provisioner owns registration and per-producer crypto authorities.
"""
import json, math, threading
from rhea_ucm.utils.core.trust_propagation import TrustStateFrame
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod

class ContextIngress:
    def __init__(self,bus):
        self.bus=bus
        self._lock=threading.RLock()
        self._producers={}
    def register(self,producer,entity,source):
        with self._lock:
            if producer in self._producers:raise ValueError('duplicate producer')
            if not all(isinstance(x,str) and x for x in (producer,entity,source)):raise ValueError('invalid identity')
            c=RHEACryptoMethod()
            self._producers[producer]=dict(entity=entity,source=source,crypto=c,epoch=0,next=0)
            return c
    def reseal(self,producer):
        with self._lock:
            p=self._producers[producer];p['crypto'].reseal();p['epoch']+=1;p['next']=0
            return p['epoch']
    @staticmethod
    def encode(crypto,producer,epoch,sequence,frame):
        payload=dict(epoch=epoch,sequence=sequence,frame=frame.to_dict())
        return crypto.seal(json.dumps(payload,allow_nan=False).encode(),context=producer,purpose='trust-frame')
    def accept(self,producer,record):
        with self._lock:
            p=self._producers[producer]
            data=json.loads(p['crypto'].open(record,context=producer,purpose='trust-frame'))
            if set(data)!= {'epoch','sequence','frame'} or type(data['epoch']) is not int or type(data['sequence']) is not int:raise ValueError('invalid envelope')
            if data['epoch']!=p['epoch'] or data['sequence']!=p['next']:raise ValueError('stale or out of order')
            frame=TrustStateFrame(**data['frame'])
            if frame.entity_id!=p['entity'] or frame.source!=p['source']:raise ValueError('unauthorized source/entity')
            if not all(math.isfinite(x) for x in (frame.trust,frame.entropy,frame.delta,frame.phi,frame.psi,frame.fingerprint,frame.timestamp)) or not 0<=frame.trust<=1:raise ValueError('invalid frame')
            # Reserve sequence before callbacks; native bus has its own duplicate/bounds policy.
            p['next']+=1
            self.bus.publish(frame)
    def close(self):
        with self._lock:
            for p in self._producers.values():p['crypto'].close()
            self._producers.clear()
