"""Persistent native interpreter and v0.22 transport integration audit."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="1a2c22b7c727086d4cc034b08077498d264d1943402231ad18bf919488271bda"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    v28=(ROOT/"RHEA_Native_Federated_Authority_v0.29.zip").read_bytes()
    assert hashlib.sha256(v28).hexdigest()=="229e70e56808bb54c1593f736d4d0a9e45f990d12bf8b0484a952038157aeb1d"
    v29=v28;v28=member(v29,"RHEA_Native_Transactional_Substrate_v0.28.zip")
    assert hashlib.sha256(v28).hexdigest()==PARENT
    v27=member(v28,"RHEA_Native_Memory_Substrate_v0.27.zip")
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
        for archive,name in ((v21,"event_lifecycle.py"),(v22,"native_context.py"),(v23,"native_pmr.py"),(v25,"persistent_pmr.py"),(v26,"reconcile_pmr.py"),(v27,"memory_substrate.py"),(v27,"correction_ingress.py"),(v28,"segmented_substrate.py")):
            (root/name).write_bytes(member(archive,name))
        (root/"federated_authority.py").write_bytes(member(v29,"federated_authority.py"))
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v30.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out,indent=2,allow_nan=False))
def run(root):
    import subprocess,secrets
    from temporal_reconciliation import temporal_event
    from federated_authority import transport,source_event
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    checks=[];calls=0;crypto=RHEACryptoMethod()
    def check(name,ok):
        assert ok,name
        row=dict(name=name,passed=True);raw=json.dumps(row).encode()
        assert crypto.open(crypto.seal(raw,context="v30",purpose="audit"),context="v30",purpose="audit")==raw
        checks.append(row)
    keys={k:secrets.token_bytes(32) for k in ("a","b","R1A","R1B","R2A","R2B","R1store","R2store")}
    def invoke(r,mode,**kw):
        nonlocal calls
        req=dict(receiver=r,mode=mode,master=keys[r+"store"].hex(),peers={s:keys[r+s].hex() for s in ("A","B")},
                 sources={s:keys[s].hex() for s in ("a","b")},routes={"A":["a","b"],"B":["a","b"]},**kw)
        p=subprocess.run([sys.executable,__file__,"--worker",str(root)],input=json.dumps(req),text=True,capture_output=True);calls+=1
        if kw.get("fault"):check("abrupt "+kw["fault"],p.returncode==77);return
        if p.returncode:raise RuntimeError(p.stderr+p.stdout[-2000:])
        return json.loads(p.stdout.splitlines()[-1])
    def send(r,peer,seq,s,e,expected,**kw):
        p=transport(keys[r+peer],peer,r,seq,s,e)
        row=invoke(r,"accept",sender=peer,packet=p.hex(),**kw)
        if not kw.get("fault"):check(f"{r} {peer} {seq}: {expected}",row["result"]==expected)
        return row
    def event(s,seq,op,t,v,**kw):
        return temporal_event(keys[s],s,seq,op,event_time=t,valid_from=v,quantity="q",**kw)
    a=event("a",0,"observe",7,10,original="a0",dependency="da",value=.3,sigma=.05)
    b=event("b",0,"observe",8,10,original="b0",dependency="db",value=.9,sigma=.05)
    c=event("a",1,"correct",40,10,original="a0",replacement="a1",dependency="da",value=.5,sigma=.05)
    w=event("b",1,"withdraw",25,50,original="b0")
    for r in ("R1","R2"):invoke(r,"init");invoke(r,"advance",horizon=20)
    x=send("R1","A",0,"a",a,"applied")
    y=send("R2","A",0,"b",b,"applied")
    x=send("R1","A",1,"b",b,"applied")
    y=send("R2","A",1,"a",a,"applied")
    check("same active evidence, independent root order",x["view"]==y["view"] and x["roots"]!=y["roots"])
    check("native dynamics retain different histories",x["native"]!=y["native"])
    initial=[x,y]
    for r in ("R1","R2"):invoke(r,"propagate")
    x=send("R1","A",2,"b",w,"scheduled")
    check("future withdrawal does not change live support",len(x["roots"])==2 and x["applied"]["b"]==1 and x["source"]["b"]==2)
    y=send("R2","A",2,"a",c,"applied")
    check("late correction changes current evidence",len(y["roots"])==2 and y["view"]!=initial[1]["view"])
    x=send("R1","A",3,"a",c,"applied")
    y=send("R2","A",3,"b",w,"scheduled")
    check("equal current evidence after late correction, before expiry",x["view"]==y["view"])
    check("older knowledge cut retains old evidence",x["old_view"]==initial[0]["view"] and y["old_view"]==initial[1]["view"])
    check("validity before original event is empty",not x["early_view"] and not y["early_view"])
    check("correction revalidates ancestor support",set(x["roots"])==set(x["parent"]) and set(y["roots"])==set(y["parent"]))
    check("forecast view excludes future withdrawn root",len(x["future_view"])==1 and x["future_view"]==y["future_view"])
    d=send("R1","B",0,"b",w,"duplicate")
    check("duplicate scheduling preserves history and native state",d["history"]==x["history"] and d["native"]==x["native"])
    bad=event("a",2,"observe",41,9,original="a2",dependency="d2",value=.2,sigma=.05)
    send("R1","A",4,"a",bad,"rejected")
    check("source time regression rejected without cursor advance",invoke("R1","inspect")["source"]["a"]==2)
    old=source_event(keys["a"],"a",2,"observe",original="a2",quantity="q",dependency="d2",value=.2,sigma=.05)
    send("R1","A",4,"a",old,"rejected")
    check("horizon rollback refused",invoke("R1","advance",horizon=19)["result"]=="rejected")
    invoke("R1","advance",horizon=50,fault="before_commit")
    p=invoke("R1","inspect")
    check("precommit crash restores pending schedule and horizon",p["horizon"]==20 and len(p["roots"])==2 and p["applied"]["b"]==1)
    x=invoke("R1","advance",horizon=50)
    invoke("R2","advance",horizon=50,fault="after_commit")
    y=invoke("R2","inspect")
    check("postcommit crash retains applied withdrawal",y["horizon"]==50 and len(y["roots"])==1 and y["applied"]["b"]==2)
    check("final current evidence convergence",x["view"]==y["view"] and len(x["view"])==1)
    check("both parents converge on valid support",set(x["parent"])==set(y["parent"])==set(x["roots"]))
    check("historical arrival histories preserved",x["history"]!=y["history"] and x["apply_log"]!=y["apply_log"])
    check("unrelated native context preserved",x["unrelated"]==initial[0]["unrelated"] and y["unrelated"]==initial[1]["unrelated"])
    check("reconciliation holds contexts",all(n in x["held"] and n in y["held"] for n in ("local","parent")))
    check("idempotent horizon",invoke("R2","advance",horizon=50)["result"]=="unchanged")
    check("late original replay cannot resurrect",send("R2","B",0,"b",b,"duplicate")["view"]==y["view"])
    final=[x,y]
    # Two future observations: received in opposite order, activated together.
    n=event("a",2,"observe",51,60,original="a2",dependency="d2",value=.7,sigma=.05)
    m=event("b",2,"observe",52,60,original="b2",dependency="d3",value=.1,sigma=.05)
    p=send("R1","A",4,"a",n,"scheduled")
    q=send("R2","A",4,"b",m,"scheduled")
    p=send("R1","A",5,"b",m,"scheduled")
    q=send("R2","A",5,"a",n,"scheduled")
    check("future observations cannot inflate present evidence",p["view"]==x["view"] and q["view"]==y["view"])
    p=invoke("R1","advance",horizon=59);q=invoke("R2","advance",horizon=59)
    check("strict activation boundary",len(p["roots"])==len(q["roots"])==1)
    p=invoke("R1","advance",horizon=60);q=invoke("R2","advance",horizon=60)
    check("same-tick scheduled events applied in deterministic source order",p["roots"]==q["roots"] and p["native"]==q["native"] and len(p["roots"])==3)
    check("new evidence requires fresh explicit parent propagation",len(p["parent"])==len(q["parent"])==1)
    # Conflict at activation: fail closed, preserve pending batch and old horizon.
    conflict=event("a",3,"observe",61,70,original="bad",dependency="d3",value=.2,sigma=.05)
    p=send("R1","A",6,"a",conflict,"scheduled")
    q=invoke("R1","advance",horizon=70)
    check("activation dependency collision fails atomically",q["result"]=="rejected" and q["horizon"]==60 and q["roots"]==p["roots"] and q["applied"]==p["applied"])
    crypto.close()
    return dict(checks=checks,authenticated_receipts=len(checks),worker_calls=calls,initial=initial,final=final,batch=q)
def worker(root):
    sys.path.insert(0,str(root));os.chdir(root)
    from temporal_reconciliation import TemporalFederation,TemporalStore
    from segmented_substrate import FileAnchor
    from reconcile_pmr import ReconciledPMR
    from native_pmr import snapshot
    from cryptography.exceptions import InvalidTag
    req=json.loads(sys.stdin.read());name=req["receiver"]
    peers={k:bytes.fromhex(v) for k,v in req["peers"].items()};sources={k:bytes.fromhex(v) for k,v in req["sources"].items()}
    store=TemporalStore(root/(name+"-data"),bytes.fromhex(req["master"]),FileAnchor(root/(name+"-anchor")))
    def recover():return TemporalFederation.recover(root,store,name,peers,sources,req["routes"])
    def hook(phase):
        if req.get("fault")==phase:os._exit(77)
    if req["mode"]=="init":
        p=ReconciledPMR(root,max_producers=128,max_total_producers=4096)
        for n in ("local","parent","unrelated"):p.create(n,"q")
        p.link("local","parent")
        k=p.registry.admit("local-only","u","q","u",.2,.05);p.accept_roots("unrelated",[k])
        f=TemporalFederation(p,store,name,peers,sources,req["routes"]);f.checkpoint();result="init"
    else:
        f=recover();p=f.pmr
        try:
            mode=req["mode"]
            if mode=="accept":result=f.accept(req["sender"],bytes.fromhex(req["packet"]),hook)
            elif mode=="advance":result=f.advance(req["horizon"],hook)
            elif mode=="propagate":
                for n in ("local","parent"):
                    if n in p.held:p.release(n)
                p.calculate("local");p.propagate("local","parent");f.checkpoint();result="propagated"
            else:result="inspect"
        except (ValueError,PermissionError,KeyError,InvalidTag,RuntimeError):
            p.close();f=recover();p=f.pmr;result="rejected"
    row=dict(result=result,horizon=f.horizon,step=f.step,source=f.source,applied=f.applied,history=f.history,apply_log=f.apply_log,
             view=f.view(f.horizon),old_view=f.view(20,min(f.step,3)),early_view=f.view(9),future_view=f.view(50),
             roots=p.nodes["local"].roots,parent=p.nodes["parent"].roots,native=snapshot(p.nodes["local"].interpreter),
             unrelated=snapshot(p.nodes["unrelated"].interpreter),held=sorted(p.held),archives=len(p.archive))
    p.close();print(json.dumps(row,allow_nan=False))
if __name__=="__main__":
    if len(sys.argv)>1:worker(pathlib.Path(sys.argv[2]))
    else:main()
