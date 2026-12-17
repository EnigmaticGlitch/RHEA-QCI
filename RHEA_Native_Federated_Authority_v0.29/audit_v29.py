"""Persistent native interpreter and v0.22 transport integration audit."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="1a2c22b7c727086d4cc034b08077498d264d1943402231ad18bf919488271bda"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    v28=(ROOT/"RHEA_Native_Transactional_Substrate_v0.28.zip").read_bytes()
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
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v29.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out,indent=2,allow_nan=False))
def run(root):
    import subprocess,secrets
    from federated_authority import source_event,transport
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    audit=RHEACryptoMethod();checks=[];calls=0
    def check(name,condition,detail=None):
        assert condition,(name,detail)
        row=dict(name=name,passed=True,detail=detail);raw=json.dumps(row,allow_nan=False,sort_keys=True).encode()
        assert audit.open(audit.seal(raw,context="v29",purpose="audit"),context="v29",purpose="audit")==raw
        checks.append(row)
    keys={k:secrets.token_bytes(32) for k in ("source","other","R1A","R1B","R2A","R2B","R1store","R2store")}
    cmd=[sys.executable,__file__,"--worker",str(root)]
    def invoke(receiver,mode,**kw):
        nonlocal calls
        req=dict(receiver=receiver,mode=mode,root=str(root),master=keys[receiver+"store"].hex(),
                 peers={s:keys[receiver+s].hex() for s in ("A","B")},sources={s:keys[s].hex() for s in ("source","other")},
                 routes={"A":["source"],"B":["source","other"]},**kw)
        r=subprocess.run(cmd,input=json.dumps(req),text=True,capture_output=True);calls+=1
        if r.returncode:raise RuntimeError(r.stderr+r.stdout[-2000:])
        return json.loads(r.stdout.splitlines()[-1])
    def send(receiver,sender,hop,source,event,expect,propagate=False,packet=None):
        packet=packet or transport(keys[receiver+sender],sender,receiver,hop,source,event)
        row=invoke(receiver,"accept",sender=sender,packet=packet.hex(),propagate=propagate)
        check(f"{receiver}/{sender}/{hop} {expect}",row["result"]==expect,row["result"])
        return row,packet
    first=source_event(keys["source"],"source",0,"observe",original="one",quantity="q",dependency="d1",value=.3,sigma=.05)
    second=source_event(keys["source"],"source",1,"observe",original="two",quantity="q",dependency="d2",value=.9,sigma=.05)
    correction=source_event(keys["source"],"source",2,"correct",original="one",replacement="one-v2",quantity="q",dependency="d1",value=.5,sigma=.05)
    withdrawal=source_event(keys["source"],"source",3,"withdraw",original="two",quantity="q")
    r1=invoke("R1","init");r2=invoke("R2","init")
    check("independently initialized receiver processes",r1["pid"]!=r2["pid"])
    a,old=send("R1","A",0,"source",first,"observe",True)
    b,_=send("R2","A",0,"source",first,"observe",True)
    check("first source root exact native agreement",a["local"]==b["local"] and a["parent"]==b["parent"])
    duplicate,_=send("R1","B",0,"source",first,"duplicate")
    check("origin replay over alternate authenticated route does not mutate RUM state",duplicate["local"]==a["local"] and duplicate["parent"]==a["parent"])
    out,_=send("R1","A",0,"source",first,"rejected",packet=old)
    check("old transport rejected after process recovery",out["hop"]["A"]==1 and out["source"]["source"]==1)
    # Cross receiver ciphertext cannot be substituted.
    send("R2","A",1,"source",first,"rejected",packet=old)
    forged=source_event(keys["source"],"source",0,"observe",original="one",quantity="q",dependency="d1",value=.8,sigma=.05)
    send("R1","B",1,"source",forged,"rejected")
    # source route denied even if outer peer is authorized with own channel key.
    other=source_event(keys["other"],"other",0,"observe",original="x",quantity="q",dependency="x",value=.7,sigma=.05)
    send("R1","A",1,"other",other,"rejected")
    # Relay with its own channel key cannot manufacture an origin record.
    fake=source_event(keys["R1A"],"source",1,"observe",original="fake",quantity="q",dependency="x",value=.8,sigma=.05)
    send("R1","A",1,"source",fake,"rejected")
    a,_=send("R1","A",1,"source",second,"observe",True)
    b,_=send("R2","A",1,"source",second,"observe",True)
    check("both native parent contexts integrate two roots",a["count"]==b["count"]==2 and a["parent_count"]==b["parent_count"]==2)
    a,_=send("R1","A",2,"source",correction,"correct")
    check("correction reconciles local and native parent without new observation",a["count"]==a["parent_count"]==2 and a["archives"]==2)
    a,_=send("R1","A",3,"source",withdrawal,"withdraw")
    check("withdrawal invalidates local and ancestor support",a["count"]==a["parent_count"]==1 and a["archives"]==4)
    # Offline receiver gets a later event first; reject gap and retain previous state.
    gap,_=send("R2","B",0,"source",withdrawal,"rejected")
    check("offline gap does not consume channel or source sequence",gap["hop"]["B"]==0 and gap["source"]["source"]==2 and gap["count"]==2)
    b,_=send("R2","B",0,"source",correction,"correct")
    b,_=send("R2","B",1,"source",withdrawal,"withdraw")
    check("ordered catch-up converges to same native state",a["local"]==b["local"] and a["parent"]==b["parent"] and a["roots"]==b["roots"])
    check("all corrected contexts remain held",set(a["held"])=={"local","parent","unrelated"} and set(b["held"])=={"local","parent","unrelated"})
    check("unrelated context untouched across federation",a["unrelated"]==r1["unrelated"] and b["unrelated"]==r2["unrelated"])
    dup,_=send("R1","B",1,"source",second,"duplicate")
    check("old observation over new relay cannot resurrect withdrawn evidence",dup["count"]==1 and dup["local"]==a["local"])
    # Source attempts new sequence with withdrawn original root; native rejects and
    # endpoint recovers old transaction, so durable source/hop state unchanged.
    resurrection=source_event(keys["source"],"source",4,"observe",original="two",quantity="q",dependency="d2",value=.9,sigma=.05)
    row,_=send("R1","A",4,"source",resurrection,"rejected")
    check("withdrawn original identity cannot be re-admitted",row["count"]==1 and row["source"]["source"]==4 and row["hop"]["A"]==4)
    # Fresh authenticated policy must match checkpoint policy; altered route fails.
    spoof=source_event(keys["other"],"other",0,"withdraw",original="one-v2",quantity="q")
    row,_=send("R1","B",2,"other",spoof,"rejected")
    check("source-authorized withdrawal cannot revoke another source root",row["count"]==1 and row["source"]["other"]==0)
    # Real process termination after native apply but before durable commit,
    # then after durable commit but before returning acknowledgement.
    def crash(receiver,sender,seq,source,event,phase):
        nonlocal calls
        packet=transport(keys[receiver+sender],sender,receiver,seq,source,event)
        req=dict(receiver=receiver,mode="accept",root=str(root),master=keys[receiver+"store"].hex(),
                 peers={s:keys[receiver+s].hex() for s in ("A","B")},sources={s:keys[s].hex() for s in ("source","other")},
                 routes={"A":["source"],"B":["source","other"]},sender=sender,packet=packet.hex(),propagate=False,fault=phase)
        r=subprocess.run(cmd,input=json.dumps(req),text=True,capture_output=True);calls+=1
        check(phase+" actual abrupt receiver termination",r.returncode==77,r.returncode)
        return packet
    first_crash=crash("R1","B",2,"other",other,"before_commit")
    row=invoke("R1","inspect")
    check("precommit termination restores old native and sequence state",row["count"]==1 and row["hop"]["B"]==2 and row["source"]["other"]==0)
    row,_=send("R1","B",2,"other",other,"observe",packet=first_crash)
    check("precommit retry applies event once",row["count"]==2 and row["source"]["other"]==1)
    next_other=source_event(keys["other"],"other",1,"observe",original="y",quantity="q",dependency="y",value=.6,sigma=.05)
    after_crash=crash("R1","B",3,"other",next_other,"after_commit")
    row=invoke("R1","inspect")
    check("postcommit termination restores new native and sequence state",row["count"]==3 and row["hop"]["B"]==4 and row["source"]["other"]==2)
    row,_=send("R1","B",3,"other",next_other,"rejected",packet=after_crash)
    check("postcommit replay cannot duplicate accepted observation",row["count"]==3)
    bad=invoke("R1","policy_mismatch")
    check("recovery with altered provisioned authorization rejected",bad["result"]=="rejected")
    audit.close()
    return dict(checks=checks,authenticated_receipts=len(checks),worker_process_calls=calls,post_revocation_R1=a,post_revocation_R2=b,notes="local process federation, symmetric trusted provisioner, no distributed consensus")
def worker(root):
    sys.path.insert(0,str(root));os.chdir(root)
    from federated_authority import Federation,FederationStore
    from segmented_substrate import FileAnchor
    from reconcile_pmr import ReconciledPMR
    from native_pmr import snapshot
    from cryptography.exceptions import InvalidTag
    req=json.loads(sys.stdin.read());name=req["receiver"]
    peers={k:bytes.fromhex(v) for k,v in req["peers"].items()};sources={k:bytes.fromhex(v) for k,v in req["sources"].items()}
    store=FederationStore(root/(name+"-data"),bytes.fromhex(req["master"]),FileAnchor(root/(name+"-anchor")))
    routes=req["routes"]
    if req["mode"]=="policy_mismatch":
        routes={"A":["source","other"],"B":["source","other"]}
        try:f=Federation.recover(root,store,name,peers,sources,routes)
        except PermissionError:print(json.dumps(dict(result="rejected")));return
        else:f.pmr.close();raise AssertionError("policy mismatch accepted")
    if req["mode"]=="init":
        # Reprovisioning fresh native authorities at each recovery consumes quota.
        p=ReconciledPMR(root,max_producers=128,max_total_producers=4096)
        for n in ("local","parent","unrelated"):p.create(n,"q")
        p.link("local","parent")
        r=p.registry.admit("local-only","u","q","u",.2,.05);p.accept_roots("unrelated",[r])
        f=Federation(p,store,name,peers,sources,routes);f.checkpoint();result="init"
    else:
        f=Federation.recover(root,store,name,peers,sources,routes);p=f.pmr
        def hook(phase):
            if req.get("fault")==phase:os._exit(77)
        try:result="inspect" if req["mode"]=="inspect" else f.accept(req["sender"],bytes.fromhex(req["packet"]),hook)
        except (ValueError,PermissionError,KeyError,InvalidTag,RuntimeError):
            p.close();f=Federation.recover(root,store,name,peers,sources,routes);p=f.pmr;result="rejected"
        if req.get("propagate") and result=="observe":
            for n in ("local","parent"):
                if n in p.held:p.release(n)
            p.calculate("local");p.propagate("local","parent");f.checkpoint()
    def metric(n):return snapshot(p.nodes[n].interpreter)
    row=dict(pid=os.getpid(),result=result,local=metric("local"),parent=metric("parent"),unrelated=metric("unrelated"),
             count=len(p.nodes["local"].roots),parent_count=len(p.nodes["parent"].roots),roots=p.nodes["local"].roots,
             held=sorted(p.held),archives=len(p.archive),hop=f.hop,source=f.source,revision=f.anchor["revision"])
    p.close();print(json.dumps(row,allow_nan=False))
if __name__=="__main__":
    if len(sys.argv)>1:worker(pathlib.Path(sys.argv[2]))
    else:main()
