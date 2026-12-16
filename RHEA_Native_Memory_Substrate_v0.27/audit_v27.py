"""Persistent native interpreter and v0.22 transport integration audit."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="e26fe311baf15221e62fefc64642527d54777e18e80084aae52af882b0ebd1e7"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    v26=(ROOT/"RHEA_Native_Context_Reconciliation_v0.26.zip").read_bytes()
    assert hashlib.sha256(v26).hexdigest()==PARENT
    v25=member(v26,"RHEA_Native_Persistent_PMR_v0.25.zip")
    data=member(v25,"RHEA_Native_Recursive_Entropy_v0.24.zip")
    v23=member(data,"RHEA_Native_Hierarchical_PMR_v0.23.zip")
    v22=member(v23,"RHEA_Native_Context_Integration_v0.22.zip")
    v21=member(v22,"RHEA_Native_Event_Lifecycle_v0.21.zip")
    v20=member(v21,"RHEA_Native_Context_Authority_v0.20.zip")
    v19=member(v20,"RHEA_Native_Polyphasic_Context_v0.19.zip")
    v18=member(v19,"RHEA_Native_Evidence_Regulation_v0.18.zip")
    v17=member(v18,"RHEA_Native_Trust_Continuity_v0.17.zip")
    v16=member(v17,"RHEA_Native_Recursive_Temporal_v0.16.zip")
    v14=member(v16,"RHEA_Native_Closure_v0.14.zip")
    assert hashlib.sha256(v14).hexdigest()==BASE
    n17={'__file__':str(ROOT/'parent17.py'),'__name__':'parent17'}
    n18={'__file__':str(ROOT/'parent18.py'),'__name__':'parent18'}
    exec(compile(member(v17,'audit_v17.py'),'parent17','exec'),n17)
    exec(compile(member(v18,'audit_v18.py'),'parent18','exec'),n18)
    with tempfile.TemporaryDirectory(dir="/dev/shm") as tmp:
        root=pathlib.Path(tmp)
        with zipfile.ZipFile(io.BytesIO(v14)) as z:z.extractall(root)
        p=root/'rhea_ucm/language/rhea_interpreter.py';p.write_text(n17['patch_source'](p.read_text()))
        for p,old,new in n18['changes'](root):p.write_text(new)
        for name in ("memory_manager","adaptive_behavior_engine"):
            p=root/"rhea_ucm/utils"/(name+".py");p.write_text(p.read_text())
        import subprocess
        subprocess.run(["patch","-p1"],input=member(v20,"scope_v20.patch"),cwd=root,check=True,capture_output=True)
        ns={}
        exec(compile(member(v22,"migrate.py"),"migrate.py","exec"),ns);ns["inject"](root)
        for archive,name in ((v21,"event_lifecycle.py"),(v22,"native_context.py"),(v23,"native_pmr.py"),(v25,"persistent_pmr.py"),(v26,"reconcile_pmr.py")):
            (root/name).write_bytes(member(archive,name))
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v27.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out,indent=2,allow_nan=False))
def run(root):
    import subprocess,secrets
    from memory_substrate import CheckpointStore,pack,capture_runtime
    from reconcile_pmr import ReconciledPMR
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from rhea_ucm.utils.core.trust_propagation import TrustStateFrame
    from cryptography.exceptions import InvalidTag
    audit=RHEACryptoMethod();checks=[]
    def check(name,condition,detail=None):
        assert condition,(name,detail)
        row=dict(name=name,passed=True,detail=detail);raw=json.dumps(row,allow_nan=False,sort_keys=True).encode()
        assert audit.open(audit.seal(raw,context="v27",purpose="audit"),context="v27",purpose="audit")==raw
        checks.append(row)
    def reject(name,fn):
        try:fn()
        except (ValueError,PermissionError,KeyError,OverflowError,RuntimeError,InvalidTag,FileNotFoundError):check(name,True)
        else:raise AssertionError(name)
    from correction_ingress import CorrectionIngress
    p=ReconciledPMR(root,max_producers=128,max_total_producers=256)
    ingress=CorrectionIngress(p);source_key=ingress.register("source");other_key=ingress.register("other")
    for n in ("A","P"):p.create(n,"q")
    p.link("A","P")
    a=p.registry.admit("source","one","q","one",.3,.05)
    b=p.registry.admit("source","two","q","two",-.9,.05)
    p.accept_roots("A",[a,b]);p.propagate("A","P")
    q=p.runtime.contexts["A"][0].enclave;m,beh,r,l,ports=p.runtime.contexts["A"]
    m.secure_store(.123456)
    ref=m.last_ref_key
    r.store(.3);r.store(.4);r.recursive_update()
    beh.process_signal("A",.3,.1,.3);l.next_phase_value()
    direct_cipher=q.encrypt(b"direct-old")
    # Force one expired in-use reference while retaining a valid one.
    _,expired=q.encrypt_in_use(b"expired")
    q.memory[expired.decode()]["timestamp"]-=q._security_params["memory_ttl"]+1
    # Record from old producer known to authenticating authority pre-restart.
    port=p.nodes["A"].port;prod,c,epoch,seq=port._keys[p.SOURCE]
    old_record=p.runtime.life.encode(c,prod,epoch,seq,TrustStateFrame(source=p.SOURCE,entity_id=port.entity))
    key=secrets.token_bytes(32);store=CheckpointStore(root/"checkpoints",key)
    anchor0=store.save(p)
    replacement=p.registry.admit("source","two-corrected","q","two",.3,.05)
    wrong=ingress.encode(other_key,"other",0,"correct",b,replacement)
    reject("authenticated wrong source cannot correct root",lambda:ingress.accept("other",wrong))
    rec=ingress.encode(source_key,"source",0,"correct",b,replacement)
    reject("cross-source correction ciphertext rejected",lambda:ingress.accept("other",rec))
    reject("tampered correction ciphertext denied",lambda:ingress.accept("source",rec[:-1]+bytes([rec[-1]^1])))
    check("authenticated source correction before snapshot",ingress.accept("source",rec)==("A","P"))
    reject("correction replay rejected",lambda:ingress.accept("source",rec))
    independent=p.registry.admit("other","unused","q","unused",.1,.05)
    withdraw=ingress.encode(other_key,"other",0,"withdraw",independent)
    check("source withdrawal authorized",ingress.accept("other",withdraw)==() and p._resolve(independent) is None)
    anchor1=store.save(p,anchor0)
    check("checkpoint revision advances",anchor1["revision"]==1 and anchor1["digest"]!=anchor0["digest"])
    old_path=store.directory/(anchor0["digest"]+".rcm");new_path=store.directory/(anchor1["digest"]+".rcm")
    check("previous committed generation retained",old_path.exists() and new_path.exists())
    blob=new_path.read_bytes();check("checkpoint contains no obvious raw secret or root ID",key.hex().encode() not in blob and replacement.encode() not in blob)
    reject("wrong externally provisioned key",lambda:CheckpointStore(store.directory,secrets.token_bytes(32)).load(anchor1))
    reject("wrong expected checkpoint revision",lambda:store.load(dict(anchor1,revision=0)))
    new_path.write_bytes(old_path.read_bytes())
    reject("old valid checkpoint substituted at current anchor",lambda:store.load(anchor1))
    new_path.write_bytes(blob[:-1]+bytes([blob[-1]^1]))
    reject("tampered checkpoint digest rejected",lambda:store.load(anchor1))
    new_path.write_bytes(blob)
    # Even an attacker recomputing the public digest cannot authenticate a modified record.
    forged=json.loads(blob);record=bytes.fromhex(forged["record"])
    forged["record"]=(record[:-1]+bytes([record[-1]^1])).hex()
    tampered=json.dumps(forged,sort_keys=True,separators=(",",":")).encode()
    digest=hashlib.sha256(tampered).hexdigest();fake=store.directory/(digest+".rcm");fake.write_bytes(tampered)
    reject("rehashed forged ciphertext fails native authentication",lambda:store.load(dict(revision=1,digest=digest)));fake.unlink()
    # A stale anchor intentionally selects old valid state; independent anchor needed.
    check("old anchor resolves old valid state (rollback limitation)",store.load(anchor0)["nodes"]["A"]["roots"]==[a,b])
    # Fail closed if payload exceeds native cap; prior checkpoint remains present.
    prior_files=set(store.directory.iterdir())
    g=p.nodes["A"].interpreter
    g.state.history.append({"oversize":"x"*(1<<20)})
    reject("oversized native checkpoint cannot overwrite committed state",lambda:store.save(p,anchor1))
    g.state.history.pop()
    check("size rejection preserves committed files",set(store.directory.iterdir())==prior_files)
    d=store.load(anchor1)
    check("latest authenticated checkpoint contains corrected roots",d["nodes"]["A"]["roots"]==[a,replacement])
    # Build exact digests over preserved fields; no key material in output results.
    def digest(v):return hashlib.sha256(json.dumps(pack(v),sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    expected={n:dict(state=digest(z["state"]),grammar=digest(z["grammar"]),recursive=digest(z["components"]["recursive"]),
                     analyzer=digest(z["components"]["analyzer"]),behavior=digest(z["components"]["behavior"]),
                     model=digest(z["components"]["trust_state"])) for n,z in d["nodes"].items()}
    expected_archive=digest(d["archive"])
    rootid=p.registry.admit("source","three","q","three",.5,.05)
    # Reference continuation measured on original, then independently on recovered runtime.
    # Do not change checkpoint state itself after saving.
    original_result=r.store(.5)
    request=dict(root=str(root),directory=str(store.directory),key=key.hex(),anchor=anchor1,
                 expected=expected,archive=expected_archive,ref=ref.hex(),expired=expired.hex(),
                 direct=direct_cipher.hex(),old_producer=prod,old_record=old_record.hex(),
                 old_key=q.current_key_id,continuation=list(original_result),replacement=replacement,old_correction=rec.hex(),transport=digest(d["transport_audit"]))
    ingress.close();p.close()
    run=subprocess.run([sys.executable,__file__,"--recover",str(root)],input=json.dumps(request),text=True,capture_output=True)
    if run.returncode:raise RuntimeError(run.stderr+run.stdout[-3000:])
    worker=json.loads(run.stdout.splitlines()[-1])
    for name,value in worker["checks"].items():check("separate process: "+name,value)
    check("separate process PID differs",worker["pid"]!=os.getpid())
    audit.close()
    return dict(checks=checks,authenticated_receipts=len(checks),checkpoint_bytes=len(blob),worker=worker,notes="external anchor and key custody required; no production claim")
def worker(root):
    sys.path.insert(0,str(root));os.chdir(root)
    from memory_substrate import CheckpointStore,recover_runtime,pack,capture_runtime
    from native_pmr import snapshot
    from dataclasses import asdict
    req=json.loads(sys.stdin.read())
    store=CheckpointStore(req["directory"],bytes.fromhex(req["key"]))
    d=store.load(req["anchor"]);p=recover_runtime(root,d)
    def digest(v):return hashlib.sha256(json.dumps(pack(v),sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    checks={};actual=capture_runtime(p)
    for n,z in actual["nodes"].items():
        expected=req["expected"][n]
        for k,v in (("state",z["state"]),("grammar",z["grammar"]),("recursive",z["components"]["recursive"]),("analyzer",z["components"]["analyzer"]),("behavior",z["components"]["behavior"]),("model",z["components"]["trust_state"])):
            checks[n+" "+k+" restored exactly"]=digest(v)==expected[k]
    checks["prior transport sequence audit retained"]=digest(p.recovered_transport)==req["transport"]
    checks["all archived generations restored exactly"]=digest(actual["archive"])==req["archive"]
    checks["all support and lineage maps restored"]=all(actual[k]==d[k] for k in ("direct","delivered","superseded","rank","journal","generations","edges"))
    checks["all authority held and freshness invalidated"]=set(p.nodes)==p.held and all(not n.fresh for n in p.nodes.values())
    from correction_ingress import CorrectionIngress
    from cryptography.exceptions import InvalidTag
    ingress=CorrectionIngress(p);ingress.register("source")
    try:ingress.accept("source",bytes.fromhex(req["old_correction"]))
    except InvalidTag:checks["old correction ciphertext rejected after reprovision"]=True
    else:checks["old correction ciphertext rejected after reprovision"]=False
    ingress.close()
    m,a,r,l,_=p.runtime.contexts["A"];q=m.enclave
    checks["native valid QMF reference survives rewrap"]=q.decrypt_in_use(bytes.fromhex(req["ref"]))==b"0.123456"
    checks["expired QMF reference not revived"]=q.decrypt_in_use(bytes.fromhex(req["expired"]))==b""
    checks["fresh QMF key generation"]=q.current_key_id!=req["old_key"]
    checks["old direct ciphertext cannot decrypt under new keys"]=q.decrypt(bytes.fromhex(req["direct"]))==b""
    try:p.runtime.life.accept(req["old_producer"],bytes.fromhex(req["old_record"]))
    except (KeyError,ValueError):checks["old producer ciphertext rejected"]=True
    else:checks["old producer ciphertext rejected"]=False
    checks["native recursive continuation matches prior process"]=list(r.store(.5))==req["continuation"]
    try:p.propagate("A","P")
    except PermissionError:checks["restart cannot automatically propagate"]=True
    else:checks["restart cannot automatically propagate"]=False
    p.release("A");p.release("P")
    try:p.propagate("A","P")
    except PermissionError:checks["release without recalculation denied"]=True
    else:checks["release without recalculation denied"]=False
    p.calculate("A")
    checks["fresh native recalculation permits duplicate-free authenticated continuation"]=p.propagate("A","P")[1]==0
    p.close()
    print(json.dumps(dict(pid=os.getpid(),checks=checks)))
if __name__=="__main__":
    if len(sys.argv)>1:worker(pathlib.Path(sys.argv[2]))
    else:main()
