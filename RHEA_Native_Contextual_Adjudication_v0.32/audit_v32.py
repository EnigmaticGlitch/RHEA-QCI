"""Persistent native interpreter and v0.22 transport integration audit."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="1a2c22b7c727086d4cc034b08077498d264d1943402231ad18bf919488271bda"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    v31=(ROOT/"RHEA_Native_Contextual_Conflict_v0.31.zip").read_bytes()
    assert hashlib.sha256(v31).hexdigest()=="fb23b7cf292771c794a9295e56ec1156352810fb11166dc0795328099382101d"
    v30=member(v31,"RHEA_Native_Distributed_Temporal_v0.30.zip")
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
        (root/"conflict_resolution.py").write_bytes(member(v31,"conflict_resolution.py"))
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v32.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out,indent=2,allow_nan=False))
def run(root):
    import subprocess,secrets
    from temporal_reconciliation import temporal_event
    from federated_authority import transport
    from contextual_adjudication import vote
    from segmented_substrate import canonical,digest
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    keys={k:secrets.token_bytes(32) for k in ("a","b","c","d","A","B","store","j1","j2","j3")}
    checks=[];calls=0;crypto=RHEACryptoMethod()
    def check(name,ok):
        assert ok,name
        row=dict(name=name,passed=True);raw=canonical(row)
        assert crypto.open(crypto.seal(raw,context="v32",purpose="audit"),context="v32",purpose="audit")==raw
        checks.append(row)
    def invoke(mode,**kw):
        nonlocal calls
        req=dict(mode=mode,master=keys["store"].hex(),peers={s:keys[s].hex() for s in ("A","B")},
                 sources={s:keys[s].hex() for s in ("a","b","c","d")},routes={"A":["a","b","c","d"],"B":["a","b","c","d"]},
                 adjudicators={s:keys[s].hex() for s in ("j1","j2","j3")},scopes=["shared"],threshold=2,**kw)
        p=subprocess.run([sys.executable,__file__,"--worker",str(root)],input=json.dumps(req),text=True,capture_output=True);calls+=1
        if kw.get("fault"):check("actual abrupt "+kw["fault"],p.returncode==77);return
        if p.returncode:raise RuntimeError(p.stderr+p.stdout[-2000:])
        return json.loads(p.stdout.splitlines()[-1])
    def event(s,seq,op,t,**kw):
        return temporal_event(keys[s],s,seq,op,event_time=t,valid_from=t,quantity="q",**kw)
    def send(peer,seq,s,e,expect):
        r=invoke("accept",sender=peer,packet=transport(keys[peer],peer,"R",seq,s,e).hex())
        check(f"{s} {seq} {expect}",r["result"]==expect);return r
    def ballot(p,ids=("j1","j2")):return [[s,vote(keys[s],s,p).hex()] for s in ids]
    def decide(p,vs,expect=None,**kw):
        r=invoke("adjudicate",proposal=p,votes=vs,**kw)
        if not kw.get("fault"):check("adjudication "+expect,r["result"]==expect)
        return r
    a=event("a",0,"observe",10,original="a0",dependency="shared",value=.3,sigma=.05)
    b=event("b",0,"observe",20,original="b0",dependency="shared",value=.9,sigma=.05)
    b1=event("b",1,"correct",21,original="b0",replacement="b1",dependency="shared",value=.8,sigma=.05)
    b2=event("b",2,"observe",22,original="b2",dependency="new",value=.6,sigma=.05)
    c=event("c",0,"observe",20,original="c0",dependency="independent",value=.5,sigma=.05)
    d=event("d",0,"observe",20,original="d0",dependency="shared",value=.3,sigma=.05)
    invoke("init");send("A",0,"a",a,"scheduled");invoke("advance",horizon=10)
    base=invoke("propagate",node="local",parent="parent")
    for i,s,e in ((1,"b",b),(2,"b",b1),(3,"b",b2),(4,"c",c),(5,"d",d)):send("A",i,s,e,"scheduled")
    before=invoke("advance",horizon=25)
    check("conflicting and numerically identical claims both held; no invented independence",set(before["blocked"])=={"b","d"} and len(before["roots"])==2)
    check("unresponsive sources do not auto-resolve",before["eligibility"]["shared"]=="abstain_conflict" and before["applied"]["b"]==0)
    later=invoke("advance",horizon=1000)
    check("long wait alone does not create authority",later["blocked"]==before["blocked"] and later["native"]==before["native"])
    p=later["proposal"];vs=ballot(p)
    decide(p,vs[:1],"rejected");decide(p,[vs[0],vs[0]],"rejected")
    decide(p,[vs[0],["j2",vote(keys["b"],"j2",p).hex()]],"rejected")
    altered=dict(p,quantity="other");decide(altered,ballot(altered),"rejected")
    decide(p,[vs[0],["j2",vote(keys["j2"],"j2",altered).hex()]],"rejected")
    damaged=bytearray(bytes.fromhex(vs[1][1])); damaged[-1]^=1
    decide(p,[vs[0],["j2",damaged.hex()]],"rejected")
    check("invalid proposals leave exact state and checkpoint unchanged",invoke("inspect")["anchor"]==later["anchor"])
    newer=invoke("advance",horizon=1001)
    decide(p,vs,"rejected")
    p=newer["proposal"];vs=ballot(p)
    decide(p,vs,fault="before_commit")
    q=invoke("inspect")
    check("precommit crash retains exact conflict and no exclusion",q["anchor"]==newer["anchor"] and q["blocked"]==newer["blocked"] and not q["excluded"])
    decide(p,vs,fault="after_commit")
    q=invoke("inspect")
    check("quorum recovers after commit with no source cooperation",not q["blocked"] and q["excluded"]==["shared"] and len(q["adjudication_log"])==1)
    check("persisted quorum packets reauthenticated on process recovery",len(q["adjudication_log"][0]["votes"])==2 and q["adjudication_log"][0]["voters"]==["j1","j2"])
    check("both conflicting and incumbent claims excluded rather than selecting truth",q["eligibility"]["shared"]=="abstain_excluded" and all(v["dependency"]!="shared" for v in q["view"].values()) and not q["parent"])
    check("pending causal correction and independent successor processed",q["applied"]=={"a":1,"b":3,"c":1,"d":1} and len(q["roots"])==2 and len(q["registry"])==7)
    check("immutable original evidence and old admitted view retained",q["old_view"]==before["view"] and len(q["history"])==len(before["history"]))
    check("native archive preserves both affected generations",q["archives"]>=2)
    check("no automatic release or trust inflation",{"local","parent"}<=set(q["held"]) and q["native"]["trust"]<=before["native"]["trust"])
    check("missing evidence abstains",q["eligibility"]["missing"]=="abstain_missing")
    decide(p,vs,"rejected")
    check("recovery with changed provisioned adjudication scope rejected",invoke("policy_mismatch")["result"]=="rejected")
    check("release alone cannot export",invoke("release_export",node="local",parent="parent")["result"]=="rejected")
    r=invoke("propagate",node="local",parent="parent")
    check("independent support can be revalidated and exported",r["result"]=="propagated" and set(r["parent"])==set(r["roots"]) and r["eligibility"]["new"]=="eligible_evidence")
    check("excluded dependency still abstains after revalidation",r["eligibility"]["shared"]=="abstain_excluded")
    # Later correction, withdrawal, observation and alternative-relay replay cannot resurrect.
    a1=event("a",1,"correct",1002,original="a0",replacement="a1",dependency="shared",value=.4,sigma=.05)
    a2=event("a",2,"withdraw",1003,original="a1")
    d1=event("d",1,"observe",1004,original="d1",dependency="shared",value=.7,sigma=.05)
    send("A",6,"a",a1,"scheduled");send("A",7,"a",a2,"scheduled");send("A",8,"d",d1,"scheduled")
    z=invoke("advance",horizon=1004)
    check("later claim lifecycle continues but does not restore excluded support",z["roots"]==r["roots"] and z["parent"]==r["parent"] and z["applied"]["a"]==3 and z["applied"]["d"]==2 and not z["blocked"])
    check("native state unchanged by withheld claim lifecycle",z["native"]==r["native"])
    dup=send("B",0,"b",b,"duplicate")
    check("alternate-relay replay cannot resurrect excluded support",dup["roots"]==r["roots"] and dup["eligibility"]["shared"]=="abstain_excluded")
    # A different dependency conflict is outside the provisioned scope.
    b3=event("b",3,"observe",1004,original="b3",dependency="independent",value=.2,sigma=.05)
    z=send("A",9,"b",b3,"quarantined")
    check("new out-of-scope conflict stays held",z["blocked"]["b"]["dependency"]=="independent" and z["proposal"] is None)
    check("prior adjudication cannot release unrelated conflict",invoke("propagate",node="local",parent="parent")["result"]=="rejected")
    other=invoke("propagate",node="unrelated",parent="other_parent")
    check("unrelated recursive branch remains live",other["result"]=="propagated" and len(other["other_parent"])==1)
    crypto.close()
    return dict(checks=checks,authenticated_receipts=len(checks),worker_calls=calls,before=before,excluded=q,revalidated=r,final=z)
def worker(root):
    sys.path.insert(0,str(root));os.chdir(root)
    from contextual_adjudication import AdjudicatedFederation,AdjudicationStore
    from segmented_substrate import FileAnchor
    from reconcile_pmr import ReconciledPMR
    from native_pmr import snapshot
    from cryptography.exceptions import InvalidTag
    req=json.loads(sys.stdin.read());name="R"
    peers={k:bytes.fromhex(v) for k,v in req["peers"].items()};sources={k:bytes.fromhex(v) for k,v in req["sources"].items()}
    store=AdjudicationStore(root/"data",bytes.fromhex(req["master"]),FileAnchor(root/"anchor"))
    policy=dict(adjudicators={k:bytes.fromhex(v) for k,v in req["adjudicators"].items()},scopes=req["scopes"],threshold=req["threshold"])
    def recover():return AdjudicatedFederation.recover(root,store,name,peers,sources,req["routes"],**policy)
    def hook(phase):
        if req.get("fault")==phase:os._exit(77)
    if req["mode"]=="policy_mismatch":
        policy["scopes"]=["shared","independent"]
        try:f=recover()
        except PermissionError:print(json.dumps(dict(result="rejected")));return
        else:f.pmr.close();raise AssertionError("policy mismatch")
    if req["mode"]=="init":
        p=ReconciledPMR(root,max_producers=128,max_total_producers=4096)
        for n in ("local","parent","unrelated","other_parent"):p.create(n,"q")
        p.link("local","parent");p.link("unrelated","other_parent")
        k=p.registry.admit("local-only","u","q","u",.2,.05);p.accept_roots("unrelated",[k])
        f=AdjudicatedFederation(p,store,name,peers,sources,req["routes"],**policy);f.checkpoint();result="init"
    else:
        f=recover();p=f.pmr
        try:
            mode=req["mode"]
            if mode=="accept":result=f.accept(req["sender"],bytes.fromhex(req["packet"]),hook)
            elif mode=="advance":result=f.advance(req["horizon"],hook)
            elif mode=="adjudicate":result=f.adjudicate(req["proposal"],[[s,bytes.fromhex(v)] for s,v in req["votes"]],hook)
            elif mode in ("propagate","release_export"):
                for n in (req["node"],req["parent"]):
                    if n in p.held:p.release(n)
                if mode=="propagate":p.calculate(req["node"])
                p.propagate(req["node"],req["parent"]);f.checkpoint();result="propagated"
            else:result="inspect"
        except (ValueError,PermissionError,KeyError,InvalidTag,RuntimeError):
            p.close();f=recover();p=f.pmr;result="rejected"
    try:prop=f.proposal("shared")
    except (ValueError,PermissionError):prop=None
    row=dict(result=result,anchor=f.anchor,horizon=f.horizon,step=f.step,source=f.source,applied=f.applied,history=f.history,apply_log=f.apply_log,
             blocked=f.blocked,excluded=sorted(f.excluded),adjudication_log=f.adjudication_log,proposal=prop,
             view=f.view(f.horizon),old_view=f.view(25,min(f.step,8)),eligibility={d:f.eligibility(d) for d in ("shared","independent","new","missing")},
             roots=p.nodes["local"].roots,parent=p.nodes["parent"].roots,other_parent=p.nodes["other_parent"].roots,
             registry=list(p.registry._observations),native=snapshot(p.nodes["local"].interpreter),held=sorted(p.held),archives=len(p.archive))
    p.close();print(json.dumps(row,allow_nan=False))
if __name__=="__main__":
    if len(sys.argv)>1:worker(pathlib.Path(sys.argv[2]))
    else:main()
