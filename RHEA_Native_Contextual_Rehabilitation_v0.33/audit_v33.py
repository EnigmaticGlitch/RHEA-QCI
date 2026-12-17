"""Persistent native interpreter and v0.22 transport integration audit."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="1a2c22b7c727086d4cc034b08077498d264d1943402231ad18bf919488271bda"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    v32=(ROOT/"RHEA_Native_Contextual_Adjudication_v0.32.zip").read_bytes()
    assert hashlib.sha256(v32).hexdigest()=="ee83d65f858d5add4490259eade110336520adc768a83b8cabf9c1bbe4b7c55e"
    v31=member(v32,"RHEA_Native_Contextual_Conflict_v0.31.zip")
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
        (root/"contextual_adjudication.py").write_bytes(member(v32,"contextual_adjudication.py"))
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v33.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out,indent=2,allow_nan=False))
def run(root):
    import subprocess,secrets
    from temporal_reconciliation import temporal_event
    from federated_authority import transport
    from contextual_adjudication import vote
    from contextual_rehabilitation import rehab_vote
    from segmented_substrate import canonical,digest
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    keys={k:secrets.token_bytes(32) for k in ("a","b","c","e","f","g","A","B","store","j1","j2","j3")}
    checks=[];calls=0;crypto=RHEACryptoMethod()
    def check(name,ok):
        assert ok,name
        row=dict(name=name,passed=True);raw=canonical(row)
        assert crypto.open(crypto.seal(raw,context="v33",purpose="audit"),context="v33",purpose="audit")==raw
        checks.append(row)
    def invoke(mode,**kw):
        nonlocal calls
        src=("a","b","c","e","f","g")
        req=dict(mode=mode,master=keys["store"].hex(),peers={s:keys[s].hex() for s in ("A","B")},
                 sources={s:keys[s].hex() for s in src},routes={"A":src,"B":src},
                 adjudicators={s:keys[s].hex() for s in ("j1","j2","j3")},scopes=["shared"],threshold=2,
                 recovery_sources={"shared":["e","f","g","a"]},**kw)
        p=subprocess.run([sys.executable,__file__,"--worker",str(root)],input=json.dumps(req),text=True,capture_output=True);calls+=1
        if kw.get("fault"):check("actual abrupt "+kw["fault"],p.returncode==77);return
        if p.returncode:raise RuntimeError(p.stderr+p.stdout[-2000:])
        return json.loads(p.stdout.splitlines()[-1])
    def event(s,seq,op,t,**kw):
        return temporal_event(keys[s],s,seq,op,event_time=t,valid_from=t,quantity="q",**kw)
    def send(seq,s,e,expect,peer="A"):
        r=invoke("accept",sender=peer,packet=transport(keys[peer],peer,"R",seq,s,e).hex())
        check(f"{s} {seq} {expect}",r["result"]==expect);return r
    def ballot(p,ids=("j1","j2"),fn=rehab_vote):return [[s,fn(keys[s],s,p).hex()] for s in ids]
    def decide(p,vs,expect=None,mode="rehabilitate",**kw):
        r=invoke(mode,proposal=p,votes=vs,**kw)
        if not kw.get("fault"):check(mode+" "+expect,r["result"]==expect)
        return r
    def obs(s,seq,t,original,value,dep="shared"):
        return event(s,seq,"observe",t,original=original,dependency=dep,value=value,sigma=.05)
    a=obs("a",0,10,"a0",.3);b=obs("b",0,10,"b0",.9);c=obs("c",0,10,"c0",.5,"independent")
    invoke("init");send(0,"a",a,"scheduled");send(1,"b",b,"scheduled");send(2,"c",c,"scheduled")
    q=invoke("advance",horizon=10)
    check("conflict reproduced",set(q["blocked"])=={"b"} and len(q["roots"])==2)
    p=q["exclusion_proposal"];excluded=decide(p,ballot(p,fn=vote),"excluded",mode="adjudicate")
    check("original dispute excluded, no rehabilitation without new claims",excluded["proposal"] is None and len(excluded["roots"])==1)
    baseline=invoke("propagate",node="local",parent="parent")
    check("independent support eligible before rehabilitation",baseline["eligibility"]["independent"]=="eligible_evidence")
    # Fresh claim by original disputant does not qualify, even though provisioned.
    send(3,"a",obs("a",1,11,"a1",.7),"scheduled")
    z=invoke("advance",horizon=11)
    check("original disputant cannot manufacture recovery witness",z["proposal"] is None)
    e=obs("e",0,12,"e0",.7);f=obs("f",0,12,"f0",.7);g=obs("g",0,12,"g0",.8)
    send(4,"e",e,"scheduled");z=invoke("advance",horizon=12)
    check("one fresh qualified source insufficient",z["proposal"] is None)
    send(0,"e",e,"duplicate",peer="B")
    check("alternate-relay duplicate does not qualify as new source",invoke("inspect")["proposal"] is None)
    send(5,"f",f,"applied");send(6,"g",g,"applied")
    z=invoke("inspect")
    check("disagreeing fresh witnesses prevent rehabilitation",z["proposal"] is None)
    # A superseding correction cannot hide a still-disagreeing qualified source.
    z=send(7,"g",event("g",1,"correct",12,original="g0",replacement="g1",dependency="shared",value=.81,sigma=.05),"applied")
    check("corrected disagreeing claim still vetoes rehabilitation",z["proposal"] is None)
    # Withdrawal of disagreement is a source-authenticated event; no winner selected.
    send(8,"g",event("g",2,"withdraw",13,original="g1"),"scheduled")
    ready=invoke("advance",horizon=13)
    p=ready["proposal"]
    check("two agreeing fresh source identities qualify for proposal only",p is not None and len(p["claims"])==2 and len(ready["roots"])==1)
    check("fresh claim receipt cannot independently release exclusion",ready["eligibility"]["shared"]=="abstain_excluded")
    vs=ballot(p)
    decide(p,vs[:1],"rejected");decide(p,[vs[0],vs[0]],"rejected")
    decide(p,ballot(p,fn=vote),"rejected")
    altered=dict(p,candidate=next(k for k in p["claims"] if k!=p["candidate"]))
    decide(altered,ballot(altered),"rejected")
    check("unauthorized proposals preserve exact anchor",invoke("inspect")["anchor"]==ready["anchor"])
    newer=invoke("advance",horizon=14);decide(p,vs,"rejected")
    p=newer["proposal"];vs=ballot(p)
    decide(p,vs,fault="before_commit")
    r=invoke("inspect")
    check("precommit crash retains prior exclusion",r["anchor"]==newer["anchor"] and not r["rehab_log"] and len(r["roots"])==1)
    decide(p,vs,fault="after_commit")
    r=invoke("inspect")
    check("postcommit crash recovers exact one-root rehabilitation",len(r["rehab_log"])==1 and len(r["roots"])==2 and p["candidate"] in r["roots"])
    check("original excluded claims not reinstated or double-counted",set(r["roots"])-set(baseline["roots"])=={p["candidate"]} and len(r["exclusion_log"])==1 and len(r["history"])==len(newer["history"]))
    check("historical knowledge cut retains exclusion",r["historical"]==baseline["view"])
    check("no automatic authority or trust elevation",r["eligibility"]["shared"]=="abstain_unvalidated" and r["native"]["trust"]<=baseline["native"]["trust"] and r["archives"]>baseline["archives"])
    decide(p,vs,"rejected")
    check("rehabilitation policy change rejected",invoke("policy_mismatch")["result"]=="rejected")
    check("release alone cannot export",invoke("release_export",node="local",parent="parent")["result"]=="rejected")
    active=invoke("propagate",node="local",parent="parent")
    check("native revalidation permits one-root support",active["eligibility"]["shared"]=="eligible_evidence" and set(active["parent"])==set(active["roots"]))
    # Any new due event in the dependency revokes the lease, including witness withdrawal.
    witness=next(v["source"] for k,v in p["claims"].items() if k!=p["candidate"])
    original=witness+"0"
    change=event(witness,1,"withdraw",20,original=original)
    pending=send(9,witness,change,"scheduled")
    check("future witness withdrawal does not prematurely revoke",len(pending["roots"])==2 and pending["rehab_log"][0]["revoked"] is None)
    invoke("advance",horizon=20,fault="before_commit")
    rollback=invoke("inspect")
    check("precommit revocation crash preserves active lease and pending withdrawal",rollback["anchor"]==pending["anchor"] and rollback["rehab_log"][0]["revoked"] is None and rollback["roots"]==active["roots"])
    invoke("advance",horizon=20,fault="after_commit")
    revoked=invoke("inspect")
    check("postcommit revocation crash restores exclusion atomically",revoked["horizon"]==20 and revoked["rehab_log"][0]["revoked"] is not None)
    check("due witness withdrawal removes candidate and ancestor support",revoked["rehab_log"][0]["revoked"] is not None and revoked["roots"]==baseline["roots"] and revoked["parent"]==baseline["parent"])
    check("revocation does not restore original or substitute candidate",revoked["eligibility"]["shared"]=="abstain_excluded" and revoked["proposal"] is None)
    check("past rehabilitated view remains historically accessible",revoked["lease_view"]==active["view"])
    send(1,"f",f,"duplicate",peer="B")
    check("old evidence replay cannot requalify",invoke("inspect")["proposal"] is None)
    decide(p,vs,"rejected")
    # A second rehabilitation requires two wholly new claims after revocation.
    seqs={s:1+(s==witness) for s in ("e","f")}
    send(10,"e",obs("e",seqs["e"],21,"e1",.65),"scheduled")
    send(11,"f",obs("f",seqs["f"],21,"f1",.65),"scheduled")
    fresh=invoke("advance",horizon=21);p2=fresh["proposal"]
    check("new cycle cannot reuse earlier witness roots",p2 is not None and not(set(p2["claims"])&set(p["claims"])))
    second=decide(p2,ballot(p2),"rehabilitated")
    check("second cycle preserves first revocation and original exclusion",len(second["rehab_log"])==2 and second["rehab_log"][0]["revoked"] is not None and second["rehab_log"][1]["revoked"] is None and len(second["exclusion_log"])==1)
    # Due contradictory claim from an old source revokes again; no oscillatory retry.
    z=send(12,"b",obs("b",1,21,"b1",.2),"applied")
    check("new contradiction revokes narrower rehabilitation without dropping independent support",z["eligibility"]["shared"]=="abstain_excluded" and z["roots"]==baseline["roots"] and z["proposal"] is None)
    other=invoke("propagate",node="unrelated",parent="other_parent")
    check("unrelated branch stays live",other["result"]=="propagated" and len(other["other_parent"])==1)
    crypto.close()
    return dict(checks=checks,authenticated_receipts=len(checks),worker_calls=calls,excluded=excluded,baseline=baseline,rehabilitated=active,revoked=revoked,second=second,final=z)
def worker(root):
    sys.path.insert(0,str(root));os.chdir(root)
    from contextual_rehabilitation import RehabilitatedFederation,RehabilitationStore
    from segmented_substrate import FileAnchor
    from reconcile_pmr import ReconciledPMR
    from native_pmr import snapshot
    from cryptography.exceptions import InvalidTag
    req=json.loads(sys.stdin.read());name="R"
    peers={k:bytes.fromhex(v) for k,v in req["peers"].items()};sources={k:bytes.fromhex(v) for k,v in req["sources"].items()}
    store=RehabilitationStore(root/"data",bytes.fromhex(req["master"]),FileAnchor(root/"anchor"))
    policy=dict(adjudicators={k:bytes.fromhex(v) for k,v in req["adjudicators"].items()},scopes=req["scopes"],threshold=req["threshold"],recovery_sources=req["recovery_sources"])
    def recover():return RehabilitatedFederation.recover(root,store,name,peers,sources,req["routes"],**policy)
    def hook(phase):
        if req.get("fault")==phase:os._exit(77)
    if req["mode"]=="policy_mismatch":
        policy["recovery_sources"]={"shared":["a","e"]}
        try:f=recover()
        except PermissionError:print(json.dumps(dict(result="rejected")));return
        else:f.pmr.close();raise AssertionError("policy mismatch")
    if req["mode"]=="init":
        p=ReconciledPMR(root,max_producers=128,max_total_producers=4096)
        for n in ("local","parent","unrelated","other_parent"):p.create(n,"q")
        p.link("local","parent");p.link("unrelated","other_parent")
        k=p.registry.admit("local-only","u","q","u",.2,.05);p.accept_roots("unrelated",[k])
        f=RehabilitatedFederation(p,store,name,peers,sources,req["routes"],**policy);f.checkpoint();result="init"
    else:
        f=recover();p=f.pmr
        try:
            mode=req["mode"]
            if mode=="accept":result=f.accept(req["sender"],bytes.fromhex(req["packet"]),hook)
            elif mode=="advance":result=f.advance(req["horizon"],hook)
            elif mode in ("adjudicate","rehabilitate"):result=getattr(f,mode)(req["proposal"],[[s,bytes.fromhex(v)] for s,v in req["votes"]],hook)
            elif mode in ("propagate","release_export"):
                for n in (req["node"],req["parent"]):
                    if n in p.held:p.release(n)
                if mode=="propagate":p.calculate(req["node"])
                p.propagate(req["node"],req["parent"],reconcile=True);f.checkpoint();result="propagated"
            else:result="inspect"
        except (ValueError,PermissionError,KeyError,InvalidTag,RuntimeError):
            p.close();f=recover();p=f.pmr;result="rejected"
    try:prop=f.rehabilitation_proposal("shared")
    except (ValueError,PermissionError):prop=None
    try:ex=f.proposal("shared")
    except (ValueError,PermissionError):ex=None
    row=dict(result=result,anchor=f.anchor,horizon=f.horizon,step=f.step,source=f.source,applied=f.applied,history=f.history,
             blocked=f.blocked,exclusion_log=f.adjudication_log,rehab_log=f.rehab_log,proposal=prop,exclusion_proposal=ex,
             view=f.view(f.horizon),historical=f.view(10,min(f.step,5)),
             lease_view=f.view(14,f.rehab_log[0]["step"]) if f.rehab_log else {},
             eligibility={d:f.eligibility(d) for d in ("shared","independent","missing")},
             roots=p.nodes["local"].roots,parent=p.nodes["parent"].roots,other_parent=p.nodes["other_parent"].roots,
             registry=list(p.registry._observations),native=snapshot(p.nodes["local"].interpreter),held=sorted(p.held),archives=len(p.archive))
    p.close();print(json.dumps(row,allow_nan=False))
if __name__=="__main__":
    if len(sys.argv)>1:worker(pathlib.Path(sys.argv[2]))
    else:main()
