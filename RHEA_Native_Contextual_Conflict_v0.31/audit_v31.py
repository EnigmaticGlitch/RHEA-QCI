"""Persistent native interpreter and v0.22 transport integration audit."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="1a2c22b7c727086d4cc034b08077498d264d1943402231ad18bf919488271bda"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    v30=(ROOT/"RHEA_Native_Distributed_Temporal_v0.30.zip").read_bytes()
    assert hashlib.sha256(v30).hexdigest()=="92ca054bec1334de800edef54637f89dbf54c53915ad3e46e1625941025ac8cf"
    v28=member(v30,"RHEA_Native_Federated_Authority_v0.29.zip")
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
        (root/"temporal_reconciliation.py").write_bytes(member(v30,"temporal_reconciliation.py"))
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v31.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out,indent=2,allow_nan=False))
def run(root):
    import subprocess,secrets
    from temporal_reconciliation import temporal_event
    from federated_authority import transport
    from conflict_resolution import resolution
    from segmented_substrate import canonical,digest
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    keys={k:secrets.token_bytes(32) for k in ("a","b","c","R1A","R1B","R2A","R2B","R1store","R2store")}
    checks=[];calls=0;crypto=RHEACryptoMethod()
    def check(name,ok):
        assert ok,name
        row=dict(name=name,passed=True);raw=canonical(row)
        assert crypto.open(crypto.seal(raw,context="v31",purpose="audit"),context="v31",purpose="audit")==raw
        checks.append(row)
    def invoke(r,mode,**kw):
        nonlocal calls
        req=dict(receiver=r,mode=mode,master=keys[r+"store"].hex(),peers={s:keys[r+s].hex() for s in ("A","B")},
                 sources={s:keys[s].hex() for s in ("a","b","c")},routes={"A":["a","b","c"],"B":["a","b","c"]},**kw)
        p=subprocess.run([sys.executable,__file__,"--worker",str(root)],input=json.dumps(req),text=True,capture_output=True);calls+=1
        if kw.get("fault"):check("actual abrupt "+kw["fault"],p.returncode==77);return
        if p.returncode:raise RuntimeError(p.stderr+p.stdout[-2000:])
        return json.loads(p.stdout.splitlines()[-1])
    def send(r,peer,seq,s,e,expected):
        row=invoke(r,"accept",sender=peer,packet=transport(keys[r+peer],peer,r,seq,s,e).hex())
        check(f"{r} {peer} {seq} {expected}",row["result"]==expected);return row
    def event(s,seq,op,t,**kw):
        return temporal_event(keys[s],s,seq,op,event_time=t,valid_from=t,quantity="q",**kw)
    def control(r,s,seq,action,targets,expected=None,signer=None,**kw):
        pack=resolution(keys[signer or s],s,seq,action,targets)
        row=invoke(r,"resolve",source=s,packet=pack.hex(),**kw)
        if not kw.get("fault"):check(f"{r} {action} {expected}",row["result"]==expected)
        return row
    a=event("a",0,"observe",10,original="a0",dependency="shared",value=.3,sigma=.05)
    b=event("b",0,"observe",20,original="b0",dependency="shared",value=.9,sigma=.05)
    c=event("c",0,"observe",20,original="c0",dependency="independent",value=.5,sigma=.05)
    b1=event("b",1,"correct",21,original="b0",replacement="b1",dependency="shared",value=.8,sigma=.05)
    a1=event("a",1,"withdraw",30,original="a0")
    pending={}
    for r in ("R1","R2"):
        invoke(r,"init")
        send(r,"A",0,"a",a,"scheduled")
        invoke(r,"advance",horizon=10)
        base=invoke(r,"propagate",node="local",parent="parent")
        send(r,"A",1,"b",b,"scheduled")
        send(r,"A",2,"b",b1,"scheduled")
        send(r,"A",3,"c",c,"scheduled")
        row=invoke(r,"advance",horizon=25)
        check(r+" advances despite scheduled conflict",row["result"]=="advanced" and row["horizon"]==25)
        check(r+" only conflicted causal lane waits",row["applied"]=={"a":1,"b":0,"c":1} and len(row["roots"])==2)
        check(r+" retains pending observation and dependent correction",len(row["pending"]["b"])==2 and row["blocked"]["b"]["sequence"]==0)
        check(r+" conflict does not admit competing root",len(row["registry"])==3 and row["native"]["evidence_count"]==2)
        check(r+" ancestor held without deleting prior support",set(row["affected"])=={"local","parent"} and row["parent"]==base["parent"])
        check(r+" direct release refused",invoke(r,"release",node="local")["result"]=="rejected")
        check(r+" direct calculation refused",invoke(r,"calculate",node="parent")["result"]=="rejected")
        check(r+" direct propagation refused",invoke(r,"propagate",node="local",parent="parent")["result"]=="rejected")
        other=invoke(r,"propagate",node="unrelated",parent="other_parent")
        check(r+" independent branch still calculates and exports",other["result"]=="propagated" and len(other["other_parent"])==1)
        later=invoke(r,"advance",horizon=29)
        check(r+" no automatic reattempt or oscillation",later["conflict_log"]==row["conflict_log"] and later["native"]==row["native"])
        pending[r]=later
    targets=[digest(canonical(e)) for e in pending["R1"]["pending"]["b"]]
    control("R1","b",0,"cancel_suffix",targets[:1],"rejected")
    control("R1","b",0,"cancel_suffix",targets,"rejected",signer="a")
    control("R1","b",0,"retry",targets[:1],"rejected")
    control("R1","b",0,"cancel_suffix",targets,fault="before_commit")
    row=invoke("R1","inspect")
    check("precommit cancellation crash keeps exact quarantine",row["blocked"]==pending["R1"]["blocked"] and row["controls"]["b"]==0)
    x=control("R1","b",0,"cancel_suffix",targets,"cancel_suffix")
    check("cancellation retains history but removes pending causal suffix",len(x["history"])==4 and not x["blocked"] and x["applied"]["b"]==2 and not x["pending"]["b"])
    check("no automatic release or trust elevation",set(("local","parent"))<=set(x["held"]) and x["native"]==row["native"])
    check("post-resolution calculation requires explicit release",invoke("R1","calculate",node="local")["result"]=="rejected")
    check("release alone cannot authorize export",invoke("R1","release_export",node="local",parent="parent")["result"]=="rejected")
    check("canceled claims never become active",x["view"]==row["view"] and len(x["registry"])==3)
    control("R1","b",0,"cancel_suffix",targets,"rejected")
    send("R1","B",0,"b",b,"duplicate")
    reuse=event("b",2,"observe",30,original="b0",dependency="fresh",value=.8,sigma=.05)
    send("R1","A",4,"b",reuse,"rejected")
    repair=event("b",2,"observe",30,original="b2",dependency="fresh",value=.8,sigma=.05)
    send("R1","A",4,"b",repair,"scheduled")
    x=invoke("R1","advance",horizon=30)
    check("fresh source-authorized replacement progresses",len(x["roots"])==3 and not x["blocked"])
    x=invoke("R1","propagate",node="local",parent="parent")
    check("explicit revalidation restores normal propagation",x["result"]=="propagated" and set(x["parent"])==set(x["roots"]))
    # Different resolution branch: incumbent withdraws, quarantine remains sticky until exact retry.
    send("R2","A",4,"a",a1,"scheduled")
    y=invoke("R2","advance",horizon=30)
    check("incumbent withdrawal progresses while conflicting source stays blocked",len(y["roots"])==1 and y["blocked"] and y["applied"]["a"]==2)
    check("no automatic takeover after incumbent withdrawal",y["applied"]["b"]==0)
    control("R2","b",0,"retry",targets[:1],fault="after_commit")
    y=invoke("R2","inspect")
    check("postcommit retry restores observation and causal correction once",y["controls"]["b"]==1 and y["applied"]["b"]==2 and not y["blocked"] and len(y["roots"])==2)
    check("resolved retry preserves original conflict audit",len(y["conflict_log"])==1 and len(y["history"])==5)
    control("R2","b",0,"retry",targets[:1],"rejected")
    check("historical evidence view stays as known before retry",y["old_view"]==pending["R2"]["view"])
    # Immediate late admission and multiple independent blocked lanes.
    c1=event("c",1,"observe",30,original="c1",dependency="shared",value=.1,sigma=.05)
    b3=event("b",3,"observe",30,original="b3",dependency="fresh",value=.2,sigma=.05)
    z=send("R1","A",5,"c",c1,"quarantined")
    z=send("R1","A",6,"b",b3,"quarantined")
    check("immediate competing claims quarantine independently",set(z["blocked"])=={"b","c"} and z["roots"]==x["roots"])
    z=control("R1","c",0,"cancel_suffix",[digest(canonical(z["pending"]["c"][0]))],"cancel_suffix")
    check("resolving one lane cannot release another",set(z["blocked"])=={"b"} and set(z["affected"])=={"local","parent"})
    check("multiple conflict history retained",len(z["conflict_log"])==3)
    check("affected calculation still blocked",invoke("R1","calculate",node="local")["result"]=="rejected")
    z=control("R1","b",1,"cancel_suffix",[digest(canonical(z["pending"]["b"][0]))],"cancel_suffix")
    check("all conflict resolutions preserve held state",not z["blocked"] and {"local","parent"}<=set(z["held"]))
    crypto.close()
    return dict(checks=checks,authenticated_receipts=len(checks),worker_calls=calls,quarantine=pending,cancel_repair=x,retry=y,multiple=z)
def worker(root):
    sys.path.insert(0,str(root));os.chdir(root)
    from conflict_resolution import ConflictFederation,ConflictStore
    from segmented_substrate import FileAnchor
    from reconcile_pmr import ReconciledPMR
    from native_pmr import snapshot
    from cryptography.exceptions import InvalidTag
    req=json.loads(sys.stdin.read());name=req["receiver"]
    peers={k:bytes.fromhex(v) for k,v in req["peers"].items()};sources={k:bytes.fromhex(v) for k,v in req["sources"].items()}
    store=ConflictStore(root/(name+"-data"),bytes.fromhex(req["master"]),FileAnchor(root/(name+"-anchor")))
    def recover():return ConflictFederation.recover(root,store,name,peers,sources,req["routes"])
    def hook(phase):
        if req.get("fault")==phase:os._exit(77)
    if req["mode"]=="init":
        p=ReconciledPMR(root,max_producers=128,max_total_producers=4096)
        for n in ("local","parent","unrelated","other_parent"):p.create(n,"q")
        p.link("local","parent");p.link("unrelated","other_parent")
        k=p.registry.admit("local-only","u","q","u",.2,.05);p.accept_roots("unrelated",[k])
        f=ConflictFederation(p,store,name,peers,sources,req["routes"]);f.checkpoint();result="init"
    else:
        f=recover();p=f.pmr
        try:
            mode=req["mode"]
            if mode=="accept":result=f.accept(req["sender"],bytes.fromhex(req["packet"]),hook)
            elif mode=="advance":result=f.advance(req["horizon"],hook)
            elif mode=="resolve":result=f.resolve(req["source"],bytes.fromhex(req["packet"]),hook)
            elif mode=="release":p.release(req["node"]);f.checkpoint();result="released"
            elif mode=="calculate":p.calculate(req["node"]);f.checkpoint();result="calculated"
            elif mode=="release_export":
                for n in (req["node"],req["parent"]):
                    if n in p.held:p.release(n)
                p.propagate(req["node"],req["parent"]);f.checkpoint();result="propagated"
            elif mode=="propagate":
                for n in (req["node"],req["parent"]):
                    if n in p.held:p.release(n)
                p.calculate(req["node"]);p.propagate(req["node"],req["parent"]);f.checkpoint();result="propagated"
            else:result="inspect"
        except (ValueError,PermissionError,KeyError,InvalidTag,RuntimeError):
            p.close();f=recover();p=f.pmr;result="rejected"
    row=dict(result=result,horizon=f.horizon,step=f.step,source=f.source,applied=f.applied,history=f.history,apply_log=f.apply_log,
             pending={s:f.pending(s) for s in f.sources},blocked=f.blocked,controls=f.controls,conflict_log=f.conflict_log,control_log=f.control_log,
             view=f.view(f.horizon),old_view=f.view(29,min(f.step,6)),affected=sorted(f.affected()),registry=list(p.registry._observations),
             roots=p.nodes["local"].roots,parent=p.nodes["parent"].roots,other_parent=p.nodes["other_parent"].roots,
             native=snapshot(p.nodes["local"].interpreter),unrelated=snapshot(p.nodes["unrelated"].interpreter),held=sorted(p.held),archives=len(p.archive))
    p.close();print(json.dumps(row,allow_nan=False))
if __name__=="__main__":
    if len(sys.argv)>1:worker(pathlib.Path(sys.argv[2]))
    else:main()
