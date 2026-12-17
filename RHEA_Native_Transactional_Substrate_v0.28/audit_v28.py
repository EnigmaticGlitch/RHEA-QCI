"""Persistent native interpreter and v0.22 transport integration audit."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="0958d629f452d0f8cf0f799cbd1f44b3f41a992bc147121606073adc2314a2a5"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    v27=(ROOT/"RHEA_Native_Memory_Substrate_v0.27.zip").read_bytes()
    assert hashlib.sha256(v27).hexdigest()==PARENT
    v26=member(v27,"RHEA_Native_Context_Reconciliation_v0.26.zip")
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
        for archive,name in ((v21,"event_lifecycle.py"),(v22,"native_context.py"),(v23,"native_pmr.py"),(v25,"persistent_pmr.py"),(v26,"reconcile_pmr.py"),(v27,"memory_substrate.py"),(v27,"correction_ingress.py")):
            (root/name).write_bytes(member(archive,name))
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v28.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out,indent=2,allow_nan=False))
def run(root):
    import subprocess,secrets,time
    from segmented_substrate import SegmentedStore,FileAnchor,canonical,digest
    from memory_substrate import capture_runtime,pack
    from reconcile_pmr import ReconciledPMR
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from cryptography.exceptions import InvalidTag
    audit=RHEACryptoMethod();checks=[];faults=[]
    def check(name,condition,detail=None):
        assert condition,(name,detail)
        row=dict(name=name,passed=True,detail=detail);raw=json.dumps(row,allow_nan=False,sort_keys=True).encode()
        assert audit.open(audit.seal(raw,context="v28",purpose="audit"),context="v28",purpose="audit")==raw
        checks.append(row)
    def reject(name,fn):
        try:fn()
        except (ValueError,KeyError,RuntimeError,InvalidTag,FileNotFoundError):check(name,True)
        else:raise AssertionError(name)
    p=ReconciledPMR(root,max_producers=128,max_total_producers=1024)
    for n in ("A","P"):p.create(n,"q")
    p.link("A","P")
    r=p.registry.admit("source","one","q","one",.3,.05)
    s=p.registry.admit("source","two","q","two",.9,.05)
    p.accept_roots("A",[r,s]);p.propagate("A","P")
    m,b,rm,l,_=p.runtime.contexts["A"]
    m.secure_store(.123456);ref=m.last_ref_key;rm.store(.3);rm.store(.4)
    # Actual native glyph execution supplies >1 MiB of native history, not padding.
    start=time.perf_counter()
    for _ in range(4500):p.calculate("A")
    native_seconds=time.perf_counter()-start
    key=secrets.token_bytes(32)
    anchor=FileAnchor(root/"independent-anchor-test");store=SegmentedStore(root/"segments",key,anchor)
    raw=canonical(pack(capture_runtime(p)))
    check("native state exceeds one native record limit",len(raw)>RHEACryptoMethod.MAX_PAYLOAD,len(raw))
    expected=digest(raw)
    reject("no committed generation before first CAS",lambda:store.load())
    t=time.perf_counter();a0=store.commit(p,None);save_seconds=time.perf_counter()-t
    manifest=store.manifest(a0)
    check("segmented payload exceeds native one-record size",manifest["total"]==len(raw) and len(manifest["chunks"])>1,dict(chunks=len(manifest["chunks"]),bytes=len(raw)))
    t=time.perf_counter();restored=store.load();load_seconds=time.perf_counter()-t
    check("native captured full state exactly round-trips",digest(canonical(pack(restored)))==expected)
    # Test integrity of referenced segments; never treat damaged state as fallback.
    c0=manifest["chunks"][0];c1=manifest["chunks"][1]
    path=store.root/(c0["digest"]+".chunk");saved=path.read_bytes()
    path.write_bytes((store.root/(c1["digest"]+".chunk")).read_bytes())
    reject("segment substitution rejected",lambda:store.load())
    path.write_bytes(saved[:-1]+bytes([saved[-1]^1]))
    reject("segment tamper rejected",lambda:store.load());path.write_bytes(saved)
    path.unlink();reject("missing committed segment fails closed",lambda:store.load());path.write_bytes(saved)
    reject("wrong key rejects authenticated manifest",lambda:SegmentedStore(store.root,secrets.token_bytes(32),anchor).load())
    reject("stale expected anchor rejected",lambda:store.commit(p,None))
    check("integrity failures leave trusted pointer unchanged",anchor.read()==a0)
    # Separate process recovery and actual abrupt process exits at boundaries.
    p.close()
    req=dict(root=str(root),data=str(store.root),anchor=str(anchor.root),key=key.hex(),ref=ref.hex(),expected=expected)
    cmd=[sys.executable,__file__,"--worker",str(root)]
    def call(request):
        return subprocess.run(cmd,input=json.dumps(request),text=True,capture_output=True)
    run=call(dict(req,mode="verify"))
    if run.returncode:raise RuntimeError(run.stderr+run.stdout[-3000:])
    w=json.loads(run.stdout.splitlines()[-1])
    for k,v in w.items():check("separate process: "+k,v)
    for phase in ("chunk_0","manifest_durable","before_cas","anchor_temp_synced","anchor_renamed","anchor_dir_synced","after_cas"):
        previous=anchor.read()
        old=store.load();old_count=len(old["nodes"]["A"]["state"]["Ω"])
        run=call(dict(req,mode="fault",phase=phase))
        check(phase+" abrupt termination observed",run.returncode==77,run.returncode)
        current=anchor.read()
        committed=phase in ("anchor_renamed","anchor_dir_synced","after_cas")
        check(phase+" correct atomic anchor selection",current["revision"]==previous["revision"]+int(committed) and (current!=previous)==committed)
        loaded=store.load()
        check(phase+" complete prior or new native state",len(loaded["nodes"]["A"]["state"]["Ω"])==old_count+int(committed))
        faults.append(dict(phase=phase,committed=committed,revision=current["revision"]))
    # Two real writers stage against same anchor; rendezvous before CAS.
    previous=anchor.read();race_dir=root/"race";race_dir.mkdir()
    requests=[dict(req,mode="race",racer=i,race=str(race_dir)) for i in (0,1)]
    ps=[subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for _ in requests]
    for proc,request in zip(ps,requests):proc.stdin.write(json.dumps(request));proc.stdin.close();proc.stdin=None
    outcomes=[]
    for proc in ps:
        out,err=proc.communicate(timeout=30)
        outcomes.append(proc.returncode)
        if proc.returncode not in (0,3):raise RuntimeError(err+out[-3000:])
    check("concurrent writers exactly one CAS winner",sorted(outcomes)==[0,3],outcomes)
    check("concurrent CAS advances exactly one revision",anchor.read()["revision"]==previous["revision"]+1)
    check("winner checkpoint fully recoverable",len(store.load()["nodes"]["A"]["state"]["Ω"])==len(store.load(previous)["nodes"]["A"]["state"]["Ω"])+1)
    # Historical checkpoint remains explicit archival retrieval; not default active state.
    check("historical anchor available separately",digest(canonical(pack(store.load(a0))))==expected)
    check("current anchor is not historical anchor",anchor.read()!=a0)
    # A local test anchor can be rolled back by anyone controlling it;
    # document limitation rather than claiming independent tamper resistance.
    current=anchor.read();anchor.path.write_bytes(canonical(a0))
    check("anchor rollback limitation reproduced",digest(canonical(pack(store.load())))==expected)
    anchor.path.write_bytes(canonical(current))
    before=digest(canonical(pack(store.load())))
    cleanup=store.prune_orphans()
    check("orphan cleanup removes abandoned and losing writer objects",cleanup["removed"]>0,cleanup)
    check("orphan cleanup preserves active and historical states",digest(canonical(pack(store.load())))==before and digest(canonical(pack(store.load(a0))))==expected)
    # A missing historical segment must abort maintenance without deleting anything.
    path=store.root/(c0["digest"]+".chunk");contents=path.read_bytes();path.unlink()
    existing=set(store.root.iterdir())
    reject("broken committed ancestry prevents garbage collection",lambda:store.prune_orphans())
    check("failed maintenance deletes nothing",set(store.root.iterdir())==existing)
    path.write_bytes(contents)
    audit.close()
    return dict(checks=checks,authenticated_receipts=len(checks),faults=faults,initial_payload_bytes=len(raw),initial_chunks=len(manifest["chunks"]),native_seconds=native_seconds,save_seconds=save_seconds,load_seconds=load_seconds,
                files=len(list(store.root.iterdir())),final_revision=anchor.read()["revision"],notes="RAM-backed process-termination tests, not power loss or hardware rollback protection")
def worker(root):
    import time
    sys.path.insert(0,str(root));os.chdir(root)
    from segmented_substrate import SegmentedStore,FileAnchor,digest,canonical
    from memory_substrate import recover_runtime,pack,capture_runtime
    req=json.loads(sys.stdin.read())
    anchor=FileAnchor(req["anchor"]);store=SegmentedStore(req["data"],bytes.fromhex(req["key"]),anchor)
    a=anchor.read();state=store.load(a);p=recover_runtime(root,state)
    if req["mode"]=="verify":
        m=p.runtime.contexts["A"][0]
        actual=capture_runtime(p)
        checks=dict(exact_checkpoint=digest(canonical(pack(state)))==req["expected"],
                    native_history_restored=all(actual["nodes"][n]["state"]==state["nodes"][n]["state"] and actual["nodes"][n]["grammar"]==state["nodes"][n]["grammar"] for n in p.nodes),
                    native_recursive_state_restored=all(actual["nodes"][n]["components"]["recursive"]==state["nodes"][n]["components"]["recursive"] for n in p.nodes),
                    qmf_reference=m.enclave.decrypt_in_use(bytes.fromhex(req["ref"]))==b"0.123456",
                    all_restored_held=p.held==set(p.nodes))
        p.close();print(json.dumps(checks));return
    p.calculate("A")
    def hook(stage):
        if req["mode"]=="fault" and stage==req["phase"]:os._exit(77)
        if req["mode"]=="race" and stage=="before_cas":
            race=pathlib.Path(req["race"]);(race/str(req["racer"])).write_text("ready")
            deadline=time.monotonic()+20
            while not all((race/str(i)).exists() for i in (0,1)):
                if time.monotonic()>deadline:raise RuntimeError("race rendezvous timeout")
                time.sleep(.005)
    try:store.commit(p,a,hook)
    except RuntimeError as e:
        p.close()
        if str(e)=="CAS conflict":sys.exit(3)
        raise
    p.close()
if __name__=="__main__":
    if len(sys.argv)>1:worker(pathlib.Path(sys.argv[2]))
    else:main()
