import io, hashlib,json, pathlib,zipfile,tempfile,subprocess,sys,os,threading
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="dab8b8663c5348e86f92d522bee1ad4e063aa63549017c6b22954116b7327713"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    data=(ROOT/"RHEA_Native_Event_Lifecycle_v0.21.zip").read_bytes()
    assert hashlib.sha256(data).hexdigest()==PARENT
    lifecycle=member(data,"event_lifecycle.py")
    data=member(data,"RHEA_Native_Context_Authority_v0.20.zip")
    scope=member(data,"scope_v20.patch")
    for name in ("RHEA_Native_Polyphasic_Context_v0.19.zip","RHEA_Native_Evidence_Regulation_v0.18.zip","RHEA_Native_Trust_Continuity_v0.17.zip","RHEA_Native_Recursive_Temporal_v0.16.zip","RHEA_Native_Closure_v0.14.zip"):
        data=member(data,name)
    assert hashlib.sha256(data).hexdigest()==BASE
    with tempfile.TemporaryDirectory(dir="/dev/shm") as tmp:
        root=pathlib.Path(tmp)
        with zipfile.ZipFile(io.BytesIO(data)) as z:z.extractall(root)
        for name in ("memory_manager","adaptive_behavior_engine"):
            p=root/"rhea_ucm/utils"/(name+".py");p.write_text(p.read_text())
        subprocess.run(["patch","-p1"],input=scope,cwd=root,check=True,capture_output=True)
        from migrate import inject
        (ROOT/"native_ports_v22.patch").write_text(inject(root))
        (root/"event_lifecycle.py").write_bytes(lifecycle)
        sys.path.insert(0,tmp);os.chdir(tmp)
        result=run()
    (ROOT/"results_v22.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
def run():
    from native_context import NativeContextRuntime
    from rhea_ucm.utils.core.trust_propagation import trust_bus, TrustStateFrame
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from concurrent.futures import ThreadPoolExecutor
    audit=RHEACryptoMethod();checks=[]
    def check(name,condition,detail=None):
        assert condition,(name,detail)
        row=dict(name=name,passed=True,detail=detail)
        raw=json.dumps(row,sort_keys=True,allow_nan=False).encode()
        assert audit.open(audit.seal(raw,context="v22",purpose="test"),context="v22",purpose="test")==raw
        checks.append(row)
    def reject(name,f):
        try:f()
        except (ValueError,PermissionError,RuntimeError,KeyError):check(name,True)
        else:raise AssertionError(name)
    rt=NativeContextRuntime(max_history=4096)
    bus=rt.life.bus
    A=rt.create("A",("parent",));B=rt.create("B")
    original_count=trust_bus.get_diagnostics()["publish_count"]
    check("six scoped native subscribers",len(bus.list_subscribers())==6)
    check("40 registered native sources",len(rt.life._producers)==40)
    for e,ctx in (("A",A),("B",B)):
        m,a,r,l,ports=ctx
        count=bus.get_diagnostics()["publish_count"]
        m.secure_store(.3 if e=="A" else .9)
        assert m.retrieve_last()
        r.store(.3 if e=="A" else .9)
        r.recursive_update()
        a.process_signal(e,.3,.1,.3)
        l.next_phase_value()
        frames=bus.get_recent(bus.get_diagnostics()["publish_count"]-count)
        sources={f.source for f in frames}
        check(e+" all four native families emitted",all(any(s.startswith(p+".") for s in sources) for p in ("memory_manager","adaptive_behavior_engine","recursive_memory","lorenz_sealer")),sorted(sources))
        check(e+" actual frames authenticated and scoped",all(f.entity_id==e and "_rhea_event" in f.metadata for f in frames),len(frames))
        check(e+" native publication diagnostics clear",all(p.failures==p.refusals==0 for p in ports))
    check("native operations did not reach global legacy bus",trust_bus.get_diagnostics()["publish_count"]==original_count)
    reject("direct protected publication",lambda:bus.publish(TrustStateFrame(source="fake")))
    reject("reserved native source external spoof",lambda:rt.external("A","memory_manager.secure_store"))
    reject("native component source spoof",lambda:A[4][0].publish(source="recursive_memory.store",entity_id="A"))
    reject("native component entity spoof",lambda:A[4][0].publish(source="memory_manager.secure_store",entity_id="B"))
    reject("wrong behavior entity",lambda:A[1].process_signal("B",.3,.1,.3))
    with ThreadPoolExecutor(max_workers=1) as pool:
        reject("cross-thread runtime API denied",lambda:pool.submit(rt.external,"A","external").result())
    def snap(ctx):
        m,a,r,l,p=ctx
        return (a.get_learning_rate(),m.enclave.get_key_version_count(),len(r.corrective_trace))
    for e in ("A","B","parent","other"):
        for ctx in (A,B):
            ctx[0]._last_external_reseal_ts=0.;ctx[1]._last_external_reseal_ts=0.
        pre=[snap(A),snap(B)]
        p=rt.external(e,"external."+e)
        rec=p.publish(source="external."+e,entity_id=e,trust=.1,entropy=.2,delta=.2,glyph="☣")
        check(e+" collapse authenticated commit",rec.committed and rec.callback_failures==0)
        post=[snap(A),snap(B)]
        for i,target in enumerate(("A","B")):
            expect=e==target or (target=="A" and e=="parent")
            effect=(post[i][0]<pre[i][0],post[i][1]>pre[i][1],post[i][2]>pre[i][2])
            for j,x in enumerate(effect):check(e+" → "+target+" effect "+str(j),x==expect)
        p.close()
    # Native read APIs are context specific; old global aggregate remains separate.
    check("A aggregate scoped",A[0].get_bus_aggregate()==bus.aggregate_for_entity("A"))
    check("B aggregate scoped",B[1].get_state_snapshot()["trust_bus_aggregate"]==bus.aggregate_for_entity("B",24))
    old=A[4][0]
    ext=rt.external("A","external.long-lived")
    rt.remove("A")
    check("A removal leaves B subscriptions",len(bus.list_subscribers())==3)
    check("A removal revokes 20 native and one external authority",len(rt.life._producers)==20 and ext.closed)
    reject("retired external authority rejected",lambda:rt.external("A","external.new"))
    reject("preexisting external history not silently inherited",lambda:rt.create("other"))
    reject("closed port rejects publication",lambda:old.publish(source="memory_manager.secure_store",entity_id="A"))
    # New context uses new authority, no reuse of previous producer identity.
    reject("retired context identity reuse refused",lambda:rt.create("A"))
    C=rt.create("A#2")
    check("new generation has fresh producer identities",len(rt.life._producers)==40 and not old._keys)
    check("new generation starts with empty history",bus.aggregate_for_entity("A#2")["count"]==0)
    check("retired history remains available for audit",bus.aggregate_for_entity("A")["count"]>0)
    before=bus.get_diagnostics()["publish_count"];B[2].store(.7)
    check("B operates after A recreation",bus.get_diagnostics()["publish_count"]==before+1)
    # Exercise every provisioned publication source, including explicitly invoked native wipe.
    m,a,r,l,ports=C
    m.secure_store(.4);m.retrieve_last();m.retrieve_by_ref(m.get_last_ref_key())
    m.self_oscillate(threshold=100.)
    m.symbolic_reseal_feedback("✫",.9)
    m.emergency_wipe("synthetic test")
    r.store(.4);r.recursive_update();l.next_phase_value()
    a.process_signal("A#2",.3,.1,.3)
    a.delta(.4);a.estimate_trust(.1);a.evaluate_trust(.5,.6);a.predict_phi(.4,.1)
    a.adaptive_learning(.6);a.symbolic_feedback("✫",.8);a.bayes(.4);a.emergent();a.compute_hashes("synthetic")
    from native_context import SOURCES
    expected={role+"."+src for role,ops in SOURCES.items() for src in ops}
    actual={f.source for f in bus.get_recent(4096)}
    check("all native source routes exercised",expected<=actual,sorted(expected-actual))
    check("coverage native ports report no failures",all(p.failures==p.refusals==0 for p in ports))
    check("coverage still no legacy global traffic",trust_bus.get_diagnostics()["publish_count"]==original_count)
    counts=dict(bus.get_diagnostics());rt.close()
    check("all producers closed",not rt.life._producers)
    check("all native callbacks removed",not bus.list_subscribers())
    # Lifetime admission limits bound distinct native source/entity index growth.
    tiny=NativeContextRuntime(max_total_producers=2)
    for i in range(2):
        p=tiny.external("X"+str(i),"external"+str(i));p.close()
    reject("lifetime quota survives revocation",lambda:tiny.external("X2","external2"))
    tiny.close()
    audit.close()
    return dict(checks=checks,authenticated_receipts=len(checks),diagnostics=counts,limitations="single-owner process-local scoped runtime; legacy global untouched")
if __name__=="__main__":main()
