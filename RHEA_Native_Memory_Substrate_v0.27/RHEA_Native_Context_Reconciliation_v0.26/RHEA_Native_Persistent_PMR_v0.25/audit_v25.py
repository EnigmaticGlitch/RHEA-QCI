"""Persistent native interpreter and v0.22 transport integration audit."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="f5c789a4d0259b14b87852181f0f15dee8cfd521179e0378bcad1905cee10777"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    data=(ROOT/"RHEA_Native_Recursive_Entropy_v0.24.zip").read_bytes()
    assert hashlib.sha256(data).hexdigest()==PARENT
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
        for archive,name in ((v21,"event_lifecycle.py"),(v22,"native_context.py"),(v23,"native_pmr.py")):
            (root/name).write_bytes(member(archive,name))
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v25.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out,indent=2,allow_nan=False))
def run(root):
    from persistent_pmr import PersistentPMR
    from native_pmr import snapshot,observe
    from rhea_ucm.language.rhea_interpreter import RHEAInterpreter
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from rhea_ucm.utils.core.trust_propagation import trust_bus
    audit=RHEACryptoMethod();checks=[]
    def check(name,condition,detail=None):
        assert condition,(name,detail)
        row=dict(name=name,passed=True,detail=detail);raw=json.dumps(row,allow_nan=False,sort_keys=True).encode()
        assert audit.open(audit.seal(raw,context="v25",purpose="audit"),context="v25",purpose="audit")==raw
        checks.append(row)
    def reject(name,fn):
        try:fn()
        except (ValueError,PermissionError,KeyError,OverflowError,RuntimeError):check(name,True)
        else:raise AssertionError(name)
    p=PersistentPMR(root,max_producers=128,max_total_producers=256,max_history=4096)
    bus=p.runtime.life.bus
    for name in ("left","right","parent","grand"):p.create(name,"q")
    for a,b in (("left","parent"),("right","parent"),("parent","grand")):p.link(a,b)
    reject("cycle denied",lambda:p.link("grand","left"))
    reject("unauthorized edge",lambda:p.propagate("left","grand"))
    check("actual native scoped components present",len(bus.list_subscribers())==13)
    original_global=trust_bus.get_diagnostics()["publish_count"]
    # Native operations and PMR transport share authenticated bus but not entity state.
    p.runtime.contexts["left"][0].secure_store(.3)
    check("native memory operation committed on protected bus",bus.get_latest_entity("left").source=="memory_manager.secure_store")
    def root_id(i,x,dep=None,q="q"):
        return p.registry.admit("source",str(i),q,dep or str(i),x,.05)
    a=[root_id(i,.3) for i in range(10)]
    b=[root_id(i,.9) for i in range(10,13)]
    def full(n):
        g=p.nodes[n].interpreter
        return copy.deepcopy((snapshot(g),g.state.Ω,g.state.evidence_digest,g.grammar.state,p.nodes[n].roots,p.nodes[n].revision))
    def component_state():
        return {n:(c[0].get_bus_aggregate(),c[1].get_learning_rate(),c[0].enclave.get_key_version_count(),len(c[2].corrective_trace)) for n,c in p.runtime.contexts.items()}
    p.accept_roots("left",a);p.accept_roots("right",a+b)
    dormant=full("right")
    before=component_state()
    old_id=id(p.nodes["parent"].interpreter)
    receipt,count=p.propagate("left","parent")
    check("left authenticated propagation",receipt.committed and count==10)
    partial=full("parent")
    receipt,count=p.propagate("left","parent")
    check("repeated propagation no native state change",count==0 and full("parent")==partial)
    receipt,count=p.propagate("right","parent")
    check("shared roots counted once; new suffix appended",receipt.committed and count==3 and len(p.nodes["parent"].roots)==13)
    check("persistent interpreter identity retained",id(p.nodes["parent"].interpreter)==old_id)
    check("right state unchanged by parent propagation",full("right")==dormant)
    check("PMR transport leaves native component scoped aggregate and authority unchanged",component_state()==before)
    receipt,count=p.propagate("parent","grand")
    check("multi-level authenticated propagation",receipt.committed and count==13)
    ref=RHEAInterpreter(log_dir=tempfile.mkdtemp(dir=root))
    for k in a+b:
        o=p.registry._read(k);observe(ref,o.value,o.sigma,o.identity)
    for name in ("parent","grand"):
        g=p.nodes[name].interpreter
        check(name+" exact native replay parity",snapshot(g)==snapshot(ref) and g.state.Ω==ref.state.Ω and g.state.evidence_digest==ref.state.evidence_digest and g.grammar.state==ref.grammar.state)
    baseline=full("grand")
    # Existing native lock label and threshold are applied only at proposed export gate.
    p.native_control("parent",'⌘("locked")')
    check("native internal PMR still computes when locked",isinstance(p.calculate("parent"),float))
    reject("locked PMR export denied",lambda:p.propagate("parent","grand"))
    p.native_control("parent",'⌘("open")')
    reject("unlocked but stale PMR export denied",lambda:p.propagate("parent","grand"))
    p.calculate("parent")
    check("explicit recalculation after unlock permits export",p.propagate("parent","grand")[1]==0)
    for _ in range(3):p.native_control("parent","☣")
    check("native reseal reduces authority",p.nodes["parent"].interpreter.state.τ<.5)
    p.calculate("parent")
    reject("low-trust PMR export denied",lambda:p.propagate("parent","grand"))
    n=0
    while p.nodes["parent"].interpreter.state.τ<.5:
        p.native_control("parent","⚖");n+=1
        assert n<=100
    reject("trust recovery alone does not authorize stale PMR",lambda:p.propagate("parent","grand"))
    p.calculate("parent")
    check("native gradual recovery plus recomputation permits export",p.propagate("parent","grand")[1]==0,dict(gain_calls=n,trust=p.nodes["parent"].interpreter.state.τ))
    check("authority changes do not alter downstream evidence",full("grand")==baseline)
    # Reject late roots rather than silently reorder established native trajectory.
    missing=root_id(100,.4);newer=root_id(101,.5)
    p.accept_roots("left",[newer])
    frozen=full("left")
    reject("late root refused without rewriting native history",lambda:p.accept_roots("left",[missing]))
    check("late refusal preserved state",full("left")==frozen)
    # Authoritative late delivery over hierarchy also fails before publishing.
    check("new suffix propagated to parent",p.propagate("left","parent")[1]==1)
    p.accept_roots("right",[missing])
    prior=full("parent");commits_before=bus.get_diagnostics()["publish_count"]
    reject("late hierarchy delivery rejected before transport",lambda:p.propagate("right","parent"))
    check("late hierarchy rejection preserves receiver and bus",full("parent")==prior and bus.get_diagnostics()["publish_count"]==commits_before)
    # Commit without receiver acknowledgement must not mutate target.
    grand_before=full("grand")
    bus.unsubscribe(p.listener)
    reject("unacknowledged conclusion cannot update target",lambda:p.propagate("parent","grand"))
    check("unacknowledged transport leaves receiver unchanged",full("grand")==grand_before)
    bus.subscribe(p.listener,p._receive)
    check("acknowledged retry applies missing suffix",p.propagate("parent","grand")[1]==1)
    duplicate_dep=root_id(102,.5,dep="0")
    reject("shared dependency refused",lambda:p.accept_roots("left",[duplicate_dep]))
    other=root_id(103,.5,q="other")
    reject("cross-quantity root denied",lambda:p.accept_roots("left",[other]))
    # Ensure invalid native numeric transition rolls back local memory state.
    huge=p.registry.admit("source","huge","q","huge",.5,1e308)
    reject("overflowing native transition rejected",lambda:p.accept_roots("left",[huge]))
    check("failed native transition rolled back",full("left")==frozen)
    check("legacy global bus untouched",trust_bus.get_diagnostics()["publish_count"]==original_global)
    # No raw caller publishes to the authenticated bus.
    from rhea_ucm.utils.core.trust_propagation import TrustStateFrame
    reject("direct conclusion injection denied",lambda:bus.publish(TrustStateFrame(source="pmr.conclusion")))
    commits=bus.get_diagnostics()["publish_count"]
    result=dict(checks=checks,authenticated_receipts=len(checks),bus_commits=commits,native_conclusion_commits=sum(f.source=="pmr.conclusion" for f in bus.get_recent(4096)),parent=snapshot(p.nodes["parent"].interpreter),grand=snapshot(p.nodes["grand"].interpreter))
    p.close();audit.close()
    return result
if __name__=="__main__":main()
