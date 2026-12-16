"""Source-scoped native CryptoMethod correction requests; trusted provisioner.
Transport authority is per process, not a remote identity or sandbox.
"""
import json
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
from event_lifecycle import _unique, _invalid_constant

class CorrectionIngress:
    def __init__(self,pmr,max_sources=64):
        self.pmr=pmr;self.sources={};self.max_sources=max_sources
    def register(self,source):
        self.pmr._idle()
        if not isinstance(source,str) or not source or source in self.sources or len(self.sources)>=self.max_sources:raise ValueError("source")
        key=RHEACryptoMethod();self.sources[source]=[key,0]
        return key
    @staticmethod
    def encode(key,source,sequence,op,root,replacement=None):
        raw=json.dumps(dict(sequence=sequence,op=op,root=root,replacement=replacement),sort_keys=True).encode()
        return key.seal(raw,context=source,purpose="pmr-correction-v27")
    def accept(self,source,record):
        self.pmr._idle()
        row=self.sources[source];key,seq=row
        d=json.loads(key.open(record,context=source,purpose="pmr-correction-v27"),object_pairs_hook=_unique,parse_constant=_invalid_constant)
        if type(d) is not dict or set(d)!={"sequence","op","root","replacement"} or type(d["sequence"]) is not int or d["sequence"]!=seq:
            raise ValueError("sequence/schema")
        if self.pmr.registry._read(d["root"]).source!=source:raise PermissionError("source owner")
        if d["op"]=="correct":
            if self.pmr.registry._read(d["replacement"]).source!=source:raise PermissionError("replacement owner")
            result=self.pmr.correct(d["root"],d["replacement"])
        elif d["op"]=="withdraw" and d["replacement"] is None:
            result=self.pmr.withdraw(d["root"])
        else:raise ValueError("operation")
        row[1]+=1
        return result
    def close(self):
        self.pmr._idle()
        for k,_ in self.sources.values():k.close()
        self.sources.clear()
