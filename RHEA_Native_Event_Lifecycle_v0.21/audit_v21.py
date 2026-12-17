"""Reproduce original defect and exercise opt-in authenticated native bus."""
import concurrent.futures as cf
import hashlib, io, json, pathlib, sys, tempfile, zipfile
from dataclasses import asdict
from time import perf_counter
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="897679a45ac362e588309c1a5886256a07fdb597a62aa825830e2bc1ebf6675a"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def unpack():
    data=(ROOT/"RHEA_Native_Context_Authority_v0.20.zip").read_bytes()
    assert hashlib.sha256(data).hexdigest()==PARENT
    for name in ("RHEA_Native_Polyphasic_Context_v0.19.zip","RHEA_Native_Evidence_Regulation_v0.18.zip","RHEA_Native_Trust_Continuity_v0.17.zip","RHEA_Native_Recursive_Temporal_v0.16.zip","RHEA_Native_Closure_v0.14.zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:data=z.read(name)
    assert hashlib.sha256(data).hexdigest()==BASE
    return data
def run():
    from event_lifecycle import EventLifecycle
    from rhea_ucm.utils.core.trust_propagation import TrustPropagationBus,TrustStateFrame
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from cryptography.exceptions import InvalidTag
    results=[]; audit=RHEACryptoMethod()
    def check(name, condition, detail=None):
        assert condition,name
        row=dict(test=name,passed=True,detail=detail)
        raw=json.dumps(row,sort_keys=True,allow_nan=False).encode()
        assert audit.open(audit.seal(raw,context="v21",purpose="test"),context="v21",purpose="test")==raw
        results.append(row)
    def frame(e="A",s="source-A",evidence="one"):
        return TrustStateFrame(source=s,entity_id=e,trust=.8,entropy=.2,timestamp=1.,metadata={"evidence":evidence,"nested":{"x":[1]}})
    baseline=TrustPropagationBus(duplicate_window_s=100)
    baseline.publish(frame());baseline.publish(frame(evidence="two"));baseline.publish(frame("B","source-B"));baseline.publish(frame())
    baseline.get_latest_entity("A").metadata["nested"]["x"].append(9)
    check("baseline drops distinct event",baseline.get_diagnostics()["dropped_duplicates"]==1)
    check("baseline permits separated replay",baseline.get_diagnostics()["publish_count"]==3)
    check("baseline mutable nested history",baseline.get_latest_entity("A").metadata["nested"]["x"]==[1,9])
    life=EventLifecycle(duplicate_window_s=100,max_depth=2,max_history=4,max_entity_history=4,max_source_history=4,max_producers=2)
    bus=life.bus; a=life.register("A","A","source-A");b=life.register("B","B","source-B")
    def record(seq,f=None,epoch=0):return life.encode(a,"A",epoch,seq,f or frame())
    def deny(name, fn):
        count=bus.get_diagnostics()["publish_count"]
        try:fn()
        except (PermissionError,ValueError,KeyError,InvalidTag,RuntimeError,TypeError):pass
        else:raise AssertionError(name)
        check(name,count==bus.get_diagnostics()["publish_count"])
    deny("direct publish rejected",lambda:bus.publish(frame()))
    deny("wrong capability rejected",lambda:bus._publish_authenticated(object(),frame()))
    deny("producer quota",lambda:life.register("C","C","source-C"))
    seen=[]
    def corrupt(f):f.trust=.1;f.metadata["nested"]["x"].append(9)
    def read(f):seen.append((f.trust,f.metadata["nested"]["x"],f.metadata["_rhea_event"]["sequence"]))
    bus.subscribe("corrupt",corrupt);bus.subscribe("read",read)
    r0=record(0);r1=record(1,frame(evidence="two"))
    check("first commit",life.accept("A",r0).committed)
    check("distinct metadata same state committed",life.accept("A",r1).committed)
    check("callbacks receive isolated snapshots",seen==[(.8,[1],0),(.8,[1],1)])
    for name,get in [("latest entity",lambda:bus.get_latest_entity("A")),("latest source",lambda:bus.get_latest_source("source-A")),("recent",lambda:bus.get_recent()[-1]),("entity history",lambda:bus.get_recent_for_entity("A")[-1]),("source history",lambda:bus.get_recent_for_source("source-A")[-1])]:
        f=get();f.trust=0;f.metadata["nested"]["x"].append(9)
        check(name+" snapshot isolation",bus.get_latest_entity("A").trust==.8 and bus.get_latest_entity("A").metadata["nested"]["x"]==[1])
    ex=bus.export_recent_dicts();ex[-1]["metadata"]["nested"]["x"].append(9)
    check("export isolation",bus.get_latest_entity("A").metadata["nested"]["x"]==[1])
    check("zero history request",bus.get_recent(0)==[])
    deny("separated replay",lambda:life.accept("A",r0))
    deny("cross producer",lambda:life.accept("B",r1))
    deny("future sequence",lambda:life.accept("A",record(3)))
    deny("forged entity",lambda:life.accept("A",record(2,frame("B"))))
    deny("forged source",lambda:life.accept("A",record(2,frame("A","source-B"))))
    deny("tampered ciphertext",lambda:life.accept("A",r1[:-1]+bytes([r1[-1]^1])))
    def raw(s):return a.seal(s.encode(),context="A",purpose="trust-event-v21")
    deny("duplicate JSON keys",lambda:life.accept("A",raw('{"epoch":0,"epoch":0,"sequence":2,"frame":{}}')))
    bad=frame();bad.trust=True
    deny("boolean numeric",lambda:life.accept("A",record(2,bad)))
    bad=frame();bad.metadata["overflow"]="MARKER"
    body=json.dumps(dict(epoch=0,sequence=2,frame=bad.to_dict())).replace('"MARKER"', "1e999")
    deny("nested numeric overflow",lambda:life.accept("A",raw(body)))
    bad=frame();nested_value=[]
    for _ in range(20):nested_value=[nested_value]
    bad.metadata["deep"]=nested_value
    deny("metadata depth limit",lambda:life.accept("A",record(2,bad)))
    bad=frame();bad.metadata["wide"]=[0]*4097
    deny("metadata cardinality limit",lambda:life.accept("A",record(2,bad)))
    bad=frame();bad.metadata["_rhea_event"]={}
    deny("reserved metadata forgery",lambda:life.accept("A",record(2,bad)))
    bus.unsubscribe("corrupt");bus.unsubscribe("read")
    # Re-entry reaches the native chain bound, retains seq 4 for retry.
    nested=[]
    def recurse(f):
        seq=f.metadata["_rhea_event"]["sequence"]
        if seq in (2,3):
            try:life.accept("A",record(seq))
            except ValueError:pass
            else:raise AssertionError("reentrant replay accepted")
            nested.append(life.accept("A",record(seq+1)))
    bus.subscribe("recurse",recurse)
    outer=life.accept("A",record(2))
    check("outer reentrant commit",outer.committed and outer.callback_failures==0)
    check("nested bound refusal",[(x.sequence,x.committed) for x in nested]==[(4,False),(3,True)])
    bus.unsubscribe("recurse")
    check("bound refusal permits same-sequence retry",life.accept("A",record(4)).committed)
    check("bounded global history",len(bus.get_recent())==4)
    def fail(f):raise RuntimeError("synthetic subscriber failure")
    bus.subscribe("fail",fail)
    rc=life.accept("A",record(5))
    check("commit distinguished from callback success",rc.committed and rc.callback_failures==1)
    deny("callback failure does not undo commit",lambda:life.accept("A",record(5)))
    bus.unsubscribe("fail")
    # All contenders receive the same authenticated payload.
    rr=record(6)
    def contender(_):
        try:return life.accept("A",rr).committed
        except ValueError:return False
    with cf.ThreadPoolExecutor(max_workers=8) as pool:out=list(pool.map(contender,range(64)))
    check("concurrent same-sequence exactly one commit",sum(out)==1,dict(attempts=len(out),commits=sum(out)))
    check("independent producer sequence",life.accept("B",life.encode(b,"B",0,0,frame("B","source-B"))).committed)
    check("reseal advances epoch",life.reseal("A")==1)
    deny("logical old epoch",lambda:life.accept("A",record(7)))
    check("new epoch commit",life.accept("A",record(0,epoch=1)).committed)
    check("native latest entity and aggregate",bus.aggregate_for_entity("A")["trust"]==.8 and bus.get_latest_entity("B").trust==.8)
    # History reset is a trusted administrative operation, not replay reset.
    bus.reset_history()
    deny("history reset does not reset sequence",lambda:life.accept("A",record(0,epoch=1)))
    check("post-reset next commit",life.accept("A",record(1,epoch=1)).committed)
    life.close()
    deny("closed lifecycle",lambda:life.accept("A",record(1,epoch=1)))
    # Measure isolated transport overhead, not native whole-system performance.
    timing=[]
    for secure in (False,True):
        times=[]
        for rep in range(5):
            if secure:
                x=EventLifecycle();key=x.register("A","A","source-A")
            else:x=TrustPropagationBus(duplicate_window_s=0)
            start=perf_counter()
            for i in range(1000):
                f=frame();f.timestamp=float(i)
                if secure:assert x.accept("A",x.encode(key,"A",0,i,f)).committed
                else:x.publish(f)
            times.append((perf_counter()-start)*1000/1000)
            if secure:x.close()
        timing.append(dict(mode="authenticated" if secure else "native",ms_per_event=times))
    audit.close()
    return dict(tests=results,authenticated_test_receipts=len(results),timing=timing,notes="RAM-only, synthetic, no restart or production singleton integration")
if __name__=="__main__":
    with tempfile.TemporaryDirectory(dir="/dev/shm") as tmp:
        with zipfile.ZipFile(io.BytesIO(unpack())) as z:z.extractall(tmp)
        sys.path.insert(0,tmp)
        import os
        os.chdir(tmp)
        result=run()
    (ROOT/"results_v21.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
