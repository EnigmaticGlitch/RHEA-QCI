"""Native RCM federation candidate: provisioned symmetric authorities, durable receiver state.
No claims of remote identity attestation, nonrepudiation, or distributed consensus.
"""
import hashlib,json,secrets,fcntl
from segmented_substrate import SegmentedStore,canonical,digest
from memory_substrate import capture_runtime,recover_runtime
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
from event_lifecycle import _unique,_invalid_constant

def decode(raw):return json.loads(raw,object_pairs_hook=_unique,parse_constant=_invalid_constant)
def seal(key,domain,purpose,payload):
    if type(key) is not bytes or len(key)!=32:raise ValueError("provisioned key")
    header=dict(domain=domain,salt=secrets.token_hex(32))
    c=RHEACryptoMethod();c._root=key
    try:record=c.seal(canonical(payload),context=canonical(header).decode(),purpose=purpose)
    finally:c.close()
    return canonical(dict(header=header,record=record.hex()))
def open_record(key,domain,purpose,packet):
    if not isinstance(packet,bytes) or len(packet)>2*(RHEACryptoMethod.MAX_PAYLOAD+40)+4096:raise ValueError("packet bound")
    x=decode(packet);h=x["header"]
    if h["domain"]!=domain:raise PermissionError("domain")
    c=RHEACryptoMethod();c._root=key
    try:return decode(c.open(bytes.fromhex(x["record"]),context=canonical(h).decode(),purpose=purpose))
    finally:c.close()

def source_event(key,source,sequence,op,**fields):
    return seal(key,dict(source=source),"federated-source-v29",dict(sequence=sequence,op=op,**fields))
def transport(key,sender,receiver,sequence,source,event):
    return seal(key,dict(sender=sender,receiver=receiver),"federated-hop-v29",
                dict(sequence=sequence,source=source,event=event.hex()))

class FederationStore(SegmentedStore):
    def commit_endpoint(self,endpoint):
        expected=endpoint.anchor
        with open(self.maintenance_lock,"a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_SH)
            if self.anchor.read()!=expected:raise RuntimeError("stale endpoint")
            if expected is not None:self.load(expected)
            state=capture_runtime(endpoint.pmr)
            state["federation"]=dict(policy=endpoint.policy_digest,hop=endpoint.hop,source=endpoint.source,
                                     events=endpoint.events)
            candidate=self._stage(state,expected)
            if not self.anchor.cas(expected,candidate):raise RuntimeError("CAS conflict")
            return candidate

class Federation:
    def __init__(self,pmr,store,identity,peers,sources,routes,*,restored=None):
        self.pmr=pmr;self.store=store;self.identity=identity
        self.peers=peers;self.sources=sources;self.routes=routes
        # Bind endpoint identity, policy and key fingerprints to checkpoint, not secrets.
        policy=dict(identity=identity,peers={k:digest(v) for k,v in peers.items()},
                    sources={k:digest(v) for k,v in sources.items()},routes={k:sorted(v) for k,v in routes.items()})
        self.policy_digest=digest(canonical(policy))
        self.hop={k:0 for k in peers};self.source={k:0 for k in sources};self.events={k:{} for k in sources}
        self.anchor=store.anchor.read();self.poisoned=False
        if restored is not None:
            if restored["policy"]!=self.policy_digest:raise PermissionError("checkpoint policy mismatch")
            self.hop=restored["hop"];self.source=restored["source"];self.events=restored["events"]
        elif self.anchor is not None:raise ValueError("existing checkpoint requires recovery")
    @classmethod
    def recover(cls,root,store,identity,peers,sources,routes):
        anchor=store.anchor.read();d=store.load(anchor)
        p=recover_runtime(root,d)
        try:
            f=cls(p,store,identity,peers,sources,routes,restored=d["federation"])
            if f.anchor!=anchor:raise RuntimeError("anchor moved during recovery")
            return f
        except Exception:p.close();raise
    def checkpoint(self):
        if self.poisoned:raise RuntimeError("endpoint requires recovery")
        try:self.anchor=self.store.commit_endpoint(self)
        except Exception:self.poisoned=True;raise
        return self.anchor
    def _id(self,source,original,quantity):
        return hashlib.sha256(json.dumps([source,original,quantity],separators=(",",":")).encode()).hexdigest()
    def accept(self,sender,packet,hook=lambda _:None):
        self.pmr._idle()
        if self.poisoned:raise RuntimeError("endpoint requires recovery")
        hop=open_record(self.peers[sender],dict(sender=sender,receiver=self.identity),"federated-hop-v29",packet)
        if set(hop)!={"sequence","source","event"} or type(hop["sequence"]) is not int or hop["sequence"]!=self.hop[sender]:raise ValueError("hop sequence")
        source=hop["source"]
        if source not in self.routes[sender]:raise PermissionError("source route")
        raw=bytes.fromhex(hop["event"]);ev=open_record(self.sources[source],dict(source=source),"federated-source-v29",raw)
        seq=ev.get("sequence")
        if type(seq) is not int or seq<0 or seq>self.source[source]:raise ValueError("source sequence gap")
        fp=digest(canonical(ev))
        if seq<self.source[source]:
            if self.events[source].get(str(seq))!=fp:raise ValueError("source equivocation")
            # A new authenticated transport of already processed origin event
            # advances only that transport stream, never native observation state.
            self.hop[sender]+=1;hook("before_commit");self.checkpoint();hook("after_commit");return "duplicate"
        if self.source[source]>=4096:raise ValueError("source event quota")
        op=ev.get("op")
        fields={"sequence","op","original","quantity"}
        if op=="observe":fields|={"dependency","value","sigma"}
        elif op=="correct":fields|={"replacement","dependency","value","sigma"}
        elif op!="withdraw":raise ValueError("operation")
        if set(ev)!=fields:raise ValueError("event schema")
        target="local"
        if ev["quantity"]!=self.pmr.nodes[target].quantity:raise PermissionError("quantity")
        # No untrusted root admission before source and route authentication.
        try:
            if op=="observe":
                k=self.pmr.registry.admit(source,ev["original"],ev["quantity"],ev["dependency"],ev["value"],ev["sigma"])
                self.pmr.accept_roots(target,[k])
            else:
                k=self._id(source,ev["original"],ev["quantity"])
                old=self.pmr.registry._read(k)
                if old.source!=source:raise PermissionError("owner")
                if op=="withdraw":self.pmr.withdraw(k)
                else:
                    new=self.pmr.registry.admit(source,ev["replacement"],ev["quantity"],ev["dependency"],ev["value"],ev["sigma"])
                    self.pmr.correct(k,new)
            self.events[source][str(seq)]=fp;self.source[source]+=1;self.hop[sender]+=1
            hook("before_commit");self.checkpoint();hook("after_commit")
            return op
        except Exception:
            # A mutation could have occurred before checkpoint commit: fail
            # closed and recover authoritative previous or committed generation.
            self.poisoned=True;raise
