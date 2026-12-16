"""Explicit native checkpoint adapter. External key + independently trusted anchor.
No raw native transport or QMF keys are persisted.
"""
import hashlib, json, os, secrets, tempfile, time
from pathlib import Path
from dataclasses import asdict
from collections import deque
from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
from rhea_ucm.language.rhea_interpreter import InterpreterState
from rhea_ucm.language.grammar import GrammarState
from reconcile_pmr import ReconciledPMR

def pack(v):
    if isinstance(v,bytes):return {"$":"bytes","v":v.hex()}
    if isinstance(v,deque):return {"$":"deque","max":v.maxlen,"v":[pack(x) for x in v]}
    if isinstance(v,tuple):return {"$":"tuple","v":[pack(x) for x in v]}
    if isinstance(v,set):return {"$":"set","v":[pack(x) for x in sorted(v)]}
    if isinstance(v,dict):return {"$":"dict","v":[[pack(k),pack(x)] for k,x in v.items()]}
    if isinstance(v,list):return [pack(x) for x in v]
    if v is None or type(v) in (str,int,float,bool):return v
    raise TypeError(f"unsupported state type: {type(v).__name__}")

def unpack(v):
    if isinstance(v,list):return [unpack(x) for x in v]
    if not isinstance(v,dict):return v
    t=v["$"]
    if t=="bytes":return bytes.fromhex(v["v"])
    if t=="deque":return deque((unpack(x) for x in v["v"]),maxlen=v["max"])
    if t=="tuple":return tuple(unpack(x) for x in v["v"])
    if t=="set":return set(unpack(x) for x in v["v"])
    if t=="dict":return {unpack(k):unpack(x) for k,x in v["v"]}
    raise ValueError("state type")

def capture(obj,fields):return {k:getattr(obj,k) for k in fields.split()}
def restore(obj,data):
    for k,v in data.items():setattr(obj,k,v)

RECURSIVE="memory corrective_trace entropy_trace trust_vector pattern_trace last_update_time _external_trust _external_entropy"
ANALYZER="window_size entropy_window slope_window accel_window threshold_k spike_threshold drop_threshold last_entropy last_slope log adaptive_thresh_history alert_history _cached_std _cached_mean"
MEMORY="benchmark_log trust_history last_ref_key last_cipher_digest last_plain_value ref_history entropy_threshold gradient_threshold flush_limit idle_fallback_enabled _last_external_reseal_ts"
BEHAVIOR="memory_log entropy_log history glyph_history phi_history reseal_history signal_snapshots learning_rate target_mean trust_threshold reseal_trigger_threshold hash_memory _secure_refs last_entity _total_signals _total_reseals _last_process_time _last_feedback_time _external_trust _external_entropy _external_delta _external_phi _external_psi _external_fingerprint _external_glyph _external_source _last_external_reseal_ts"
MODEL="global_time global_trust_history last_posterior last_lorenz last_components"
SEALER="params trust_vector entropy_log phase_log _lorenz_state _last_seed"
SYMBOLIC="cache symbolic_map _lorenz_state smoothing_factor false_positive_shield decay_rate"

def component_capture(c):
    m,a,r,l,ports=c
    if a.reflector is not None:raise ValueError("linked reflector not supported")
    q=m.enclave;live={};missing=[]
    for ref,rec in q.memory.items():
        if time.time()-rec["timestamp"]>q._security_params["memory_ttl"] or rec["key_id"] not in q.key_registry:
            missing.append(ref);continue
        raw=q.key_registry[rec["key_id"]].open(rec["ciphertext"],context=ref,purpose="qmf/in-use")
        live[ref]=(raw,rec["timestamp"])
    def symbolic(x):return dict(state=capture(x,SYMBOLIC),sealer=capture(x.sealer,SEALER))
    return dict(recursive=capture(r,RECURSIVE),analyzer=capture(r.entropy_analyzer,ANALYZER),
                memory=capture(m,MEMORY),buffer=capture(m.buffer,"buffer entropy_vector gradient_vector"),
                entropy=capture(m.entropy,"entropy_log hash_log"),memory_symbolic=symbolic(m.symbolic_cache),
                behavior=capture(a,BEHAVIOR),model=capture(a.model,MODEL),trust_state=dict(a.model.trust_state),
                model_sealer=capture(a.model.sealer,SEALER),behavior_symbolic=symbolic(a.symbolic_cache),
                lorenz=capture(l,SEALER),qmf=dict(live=live,missing=missing,params=q._security_params,
                entropy_window=q.entropy_window,sealer=capture(q.sealer,SEALER)))

def component_restore(c,d):
    m,a,r,l,ports=c
    restore(r,d["recursive"]);restore(r.entropy_analyzer,d["analyzer"])
    restore(m,d["memory"]);restore(m.buffer,d["buffer"]);restore(m.entropy,d["entropy"])
    def symbolic(x,y):restore(x,y["state"]);restore(x.sealer,y["sealer"])
    symbolic(m.symbolic_cache,d["memory_symbolic"])
    restore(a,d["behavior"]);restore(a.model,d["model"])
    a.model.trust_state.clear();a.model.trust_state.update(d["trust_state"])
    restore(a.model.sealer,d["model_sealer"]);symbolic(a.symbolic_cache,d["behavior_symbolic"])
    restore(l,d["lorenz"])
    q=m.enclave;dq=d["qmf"];q._security_params=dq["params"];q.entropy_window=dq["entropy_window"]
    restore(q.sealer,dq["sealer"])
    # Fresh native key generation: keep live reference identity and original TTL.
    key=q.key_registry[q.current_key_id]
    for ref,(raw,ts) in dq["live"].items():
        if time.time()-ts>q._security_params["memory_ttl"]:continue
        record=key.seal(raw,context=ref,purpose="qmf/in-use")
        q.memory[ref]={"key_id":q.current_key_id,"ciphertext":record,"timestamp":ts}
    if m.last_ref_key and m.last_ref_key.decode() in q.memory:
        m.last_cipher_digest=hashlib.sha256(q.memory[m.last_ref_key.decode()]["ciphertext"]).hexdigest()
    else:m.last_cipher_digest=None
    # Historical digests describe prior ciphertext; not rewritten.

def capture_runtime(p):
    p._idle()
    nodes={}
    for n,z in p.nodes.items():
        nodes[n]=dict(quantity=z.quantity,state=asdict(z.interpreter.state),grammar=asdict(z.interpreter.grammar.state),
                      roots=z.roots,revision=z.revision,fresh=z.fresh,components=component_capture(p.runtime.contexts[n]))
    return dict(schema=1,nodes=nodes,edges=p.edges,direct=p.direct,delivered=p.delivered,
                superseded=p.superseded,rank=p.rank,journal=p.journal,generations=p.generations,held=p.held,
                archive={k:json.loads(p.crypto.open(v,context=k,purpose="pmr-generation")) for k,v in p.archive.items()},
                roots=[asdict(p.registry._read(k)) for k in p.registry._observations],
                retired=p.runtime._retired,lifetime=p.runtime.life._total,
                transport_audit=dict(previous=getattr(p,"recovered_transport",None),
                    producers={k:{x:v[x] for x in ("entity","source","epoch","next")} for k,v in p.runtime.life._producers.items()}),
                runtime_limits=dict(max_producers=p.runtime.life._max_producers,max_total_producers=p.runtime.life._limit,
                                    max_archive_generations=p.max_archive_generations))

def recover_runtime(root,d):
    if d["schema"]!=1:raise ValueError("snapshot schema")
    p=ReconciledPMR(root,**d["runtime_limits"])
    try:
        for o in d["roots"]:
            k=p.registry.admit(o["source"],o["original_id"],o["quantity"],o["dependency"],o["value"],o["sigma"])
            if k!=o["identity"] or p.registry._read(k).order!=o["order"]:raise ValueError("root lineage mismatch")
        for n,z in d["nodes"].items():
            p.create(n,z["quantity"])
            node=p.nodes[n];node.interpreter.state=InterpreterState(**z["state"]);node.interpreter.grammar.state=GrammarState(**z["grammar"])
            node.roots=z["roots"];node.revision=z["revision"];node.fresh=False
            component_restore(p.runtime.contexts[n],z["components"])
        for a,b in d["edges"]:p.link(a,b)
        for k in ("direct","delivered","superseded","rank","journal","generations"):setattr(p,k,d[k])
        # All restored contexts held until explicit release + fresh calculation.
        p.held=set(p.nodes)|d["held"]
        p.runtime._retired=d["retired"]
        p.recovered_transport=d["transport_audit"]
        # Preserve lifetime admission accounting; newly provisioned keys consume new admissions.
        p.runtime.life._total+=d["lifetime"]
        if p.runtime.life._total>p.runtime.life._limit:raise ValueError("lifetime authority quota")
        for k,h in d["archive"].items():
            p.archive[k]=p.crypto.seal(json.dumps(h,ensure_ascii=False,sort_keys=True,allow_nan=False).encode(),context=k,purpose="pmr-generation")
        if any(set(p.nodes[n].roots)!=rs for n,rs in p._effective().items()):raise ValueError("support mismatch")
        return p
    except Exception:
        p.close();raise

class CheckpointStore:
    """Immutable checkpoint files, external trusted anchor dictates exact generation."""
    def __init__(self,directory,master):
        if type(master) is not bytes or len(master)!=32:raise ValueError("external 256-bit key required")
        self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=True)
        self.master=master

    def _authority(self):
        # Native RCM domain KDF + AES-GCM; per-checkpoint random domain prevents
        # reusing a key/nonce pair when fresh authority starts counter at 1.
        c=RHEACryptoMethod();c._root=self.master
        return c

    def save(self,p,previous=None):
        rev=0 if previous is None else previous["revision"]+1
        if previous is not None:self.load(previous) # verify predecessor before appending
        header=dict(revision=rev,previous=None if previous is None else previous["digest"],salt=secrets.token_hex(32))
        context=json.dumps(header,sort_keys=True,separators=(",",":"))
        raw=json.dumps(pack(capture_runtime(p)),allow_nan=False,separators=(",",":"),ensure_ascii=False).encode()
        c=self._authority()
        try:sealed=c.seal(raw,context=context,purpose="pmr-checkpoint-v27")
        finally:c.close()
        blob=json.dumps(dict(header=header,record=sealed.hex()),sort_keys=True,separators=(",",":")).encode()
        digest=hashlib.sha256(blob).hexdigest();dest=self.directory/(digest+".rcm")
        fd,tmp=tempfile.mkstemp(dir=self.directory,prefix=".pending-")
        try:
            with os.fdopen(fd,"wb") as f:f.write(blob);f.flush();os.fsync(f.fileno())
            os.replace(tmp,dest)
            dfd=os.open(self.directory,os.O_RDONLY)
            try:os.fsync(dfd)
            finally:os.close(dfd)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
        return dict(revision=rev,digest=digest)

    def load(self,anchor):
        digest=anchor["digest"]
        if type(digest) is not str or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):raise ValueError("anchor digest")
        path=self.directory/(digest+".rcm")
        if path.stat().st_size>2*(RHEACryptoMethod.MAX_PAYLOAD+40)+4096:raise ValueError("checkpoint size")
        blob=path.read_bytes()
        if hashlib.sha256(blob).hexdigest()!=digest:raise ValueError("checkpoint digest mismatch")
        x=json.loads(blob);h=x["header"]
        if h["revision"]!=anchor["revision"]:raise ValueError("checkpoint revision mismatch")
        context=json.dumps(h,sort_keys=True,separators=(",",":"))
        c=self._authority()
        try:return unpack(json.loads(c.open(bytes.fromhex(x["record"]),context=context,purpose="pmr-checkpoint-v27")))
        finally:c.close()
