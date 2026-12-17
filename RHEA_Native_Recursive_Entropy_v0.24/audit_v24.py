import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,logging
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="9c197bfd0558f757044387f185d4134cf376112161c350b5d68c8250271c52b4"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    data=(ROOT/"RHEA_Native_Hierarchical_PMR_v0.23.zip").read_bytes()
    assert hashlib.sha256(data).hexdigest()==PARENT
    for name in ("RHEA_Native_Context_Integration_v0.22.zip","RHEA_Native_Event_Lifecycle_v0.21.zip","RHEA_Native_Context_Authority_v0.20.zip","RHEA_Native_Polyphasic_Context_v0.19.zip","RHEA_Native_Evidence_Regulation_v0.18.zip"):
        data=member(data,name)
    v18=data;v17=member(v18,"RHEA_Native_Trust_Continuity_v0.17.zip")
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
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v24.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps({k:v for k,v in out.items() if k!="trajectories"},indent=2,allow_nan=False))
def run(root):
    from native_entropy_pmr import NativeEntropyPMR
    from rhea_ucm.language.rhea_interpreter import RHEAInterpreter
    from rhea_ucm.utils.entropy_analysis import EntropyAnalyzer
    from rhea_ucm.utils.core.recursive_memory import estimate_entropy
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    import numpy as np
    logging.disable(logging.CRITICAL)
    crypto=RHEACryptoMethod();checks=[];traces={};summaries=[]
    def receipt(row):
        raw=json.dumps(row,sort_keys=True,allow_nan=False).encode()
        assert crypto.open(crypto.seal(raw,context="v24",purpose="audit"),context="v24",purpose="audit")==raw
    def check(name,condition,detail=None):
        assert condition,(name,detail)
        row=dict(name=name,passed=True,detail=detail);receipt(row);checks.append(row)
    def new():return RHEAInterpreter(log_dir=tempfile.mkdtemp(dir=root))
    seqs={"stable":[.3]*120,"positive_impulse":[.3]*40+[.9]+[.3]*79,
          "negative_impulse":[.3]*40+[-.9]+[.3]*79,
          "sustained":[.3]*40+[.9]*80,
          "oscillation":[.3]*40+[.1,.5]*40,
          "gradual":[.3]*40+[.3+.6*i/39 for i in range(40)]+[.9]*40}
    def trajectory(seq,field,window):
        h=NativeEntropyPMR(new(),field_window=field,observer_window=window)
        direct=new();rows=[]
        for i,x in enumerate(seq):
            row=h.observe(x,.05,f"root-{i}");rows.append(row)
            direct.execute(f"Ψ({x!r})");direct.execute("Δ");direct.execute("Φ")
            direct.execute(f'⧊({x!r},0.05,"root-{i}")');direct.execute("♻")
        a,b=h.g.state,direct.state
        assert (a.Ψ,a.Φ,a.Δ,a.τ,a.μ,a.σ,a.Ω,a.evidence_digest,h.g.grammar.state)==(b.Ψ,b.Φ,b.Δ,b.τ,b.μ,b.σ,b.Ω,b.evidence_digest,direct.grammar.state)
        return h,rows
    def summarize(name,rows,field,window):
        # Disturbance onset at index 40 (41st sample); settle window final 20.
        onset=40; late=rows[-20:]
        result=dict(case=name,field_window=field,observer_window=window,reseals=sum(r["reseal"] for r in rows),delta_mismatches=sum(r["sign_diff"] for r in rows),
                    final_trust=rows[-1]["trust"],final_mu=rows[-1]["mu"],final_pmr=rows[-1]["pmr"],
                    pre_ratio_defined=sum(r["pre_event_ratio"] is not None for r in rows),post_ratio_defined=sum(r["post_event_ratio"] is not None for r in rows),channels={})
        for key in rows[0]["channels"]:
            events=[r["channels"][key] for r in rows]
            post=events[onset:]
            result["channels"][key]=dict(warm_alerts=sum(x["alert"] for x in events[:onset]),post_alerts=sum(x["alert"] for x in post),late_alerts=sum(r["channels"][key]["alert"] for r in late),
                first_post_alert=next((j for j,x in enumerate(post) if x["alert"]),None),
                post_events=sum(x["event"] is not None for x in post),late_mean=float(np.mean([r["channels"][key]["entropy"] for r in late])),post_max=max(x["entropy"] for x in post))
        receipt(result);return result
    for field,window in ((8,16),(16,32),(32,32)):
        for name,seq in seqs.items():
            h,rows=trajectory(seq,field,window)
            check(f"{name} {field}/{window} exact native trajectory",len(rows)==120)
            # Verify every second-level signal equals directly recomputed native estimator.
            for i,row in enumerate(rows):
                recent=rows[max(0,i-field+1):i+1]
                for channel,inp in (("entropy_of_pmr_entropy","pmr_entropy"),("entropy_of_epsilon","epsilon")):
                    assert row["channels"][channel]["entropy"]==estimate_entropy([r["channels"][inp]["entropy"] for r in recent])
            check(f"{name} {field}/{window} second-level native estimate",True)
            summaries.append(summarize(name,rows,field,window))
            if (field,window)==(16,32):traces[name]=rows
    # Actual observer semantics: entropy histogram discards order but native slope/curvature sees order.
    x=[.1,.1,.9,.9]*8;y=[.1,.9]*16
    check("native histogram order invariant",estimate_entropy(x)==estimate_entropy(y),estimate_entropy(x))
    def metrics(seq):
        o=EntropyAnalyzer(window=32)
        for v in seq:o.update(v)
        return dict(score=o.get_entropy_score(),volatility=o.get_volatility(),slope_vol=float(np.std(o.get_slope_trend())))
    a,b=metrics(x),metrics(y)
    check("native trajectory observer detects order difference",a["slope_vol"]!=b["slope_vol"],dict(block=a,alternating=b))
    # Stale cached prior volatility in score after shock (negative finding).
    o=EntropyAnalyzer(window=4)
    for v in (.1,.2,.3,.4):o.update(v)
    o.update(.9)
    old=float(np.std([.1,.2,.3,.4]));current=float(np.std([.2,.3,.4,.9]))
    check("native cached volatility reports previous window",math.isclose(o.get_volatility(),old) and not math.isclose(old,current),dict(reported=o.get_volatility(),current=current))
    # Minimal candidate: current volatility must describe current window,
    # not prior-window statistics reserved for adaptive alarms.
    import difflib
    source=root/"rhea_ucm/utils/entropy_analysis.py"
    original=source.read_text(encoding="utf-8-sig")
    a_line="        return self._cached_std or float(np.std(self.entropy_window))"
    b_line="        return float(np.std(self.entropy_window))"
    assert original.count(a_line)==1
    corrected=original.replace(a_line,b_line)
    (ROOT/"volatility_v24.patch").write_text("".join(difflib.unified_diff(original.splitlines(True),corrected.splitlines(True),fromfile="a/rhea_ucm/utils/entropy_analysis.py",tofile="b/rhea_ucm/utils/entropy_analysis.py")))
    ns={"__file__":str(source),"__name__":"candidate_entropy"}
    exec(compile(corrected,str(source),"exec"),ns)
    Candidate=ns["EntropyAnalyzer"]
    checked=0; stale=0;max_error=0.;max_fixed=0.
    for field,window in ((8,16),(16,32),(32,32)):
        for name,seq in seqs.items():
            _,rows=trajectory(seq,field,window)
            for channel in rows[0]["channels"]:
                prev=EntropyAnalyzer(window=window);fix=Candidate(window=window)
                for r in rows:
                    value=r["channels"][channel]["entropy"]
                    assert prev.update(value)==fix.update(value)
                    expected=float(np.std(fix.get_entropy_trend())) if len(fix.get_entropy_trend())>=2 else 0.
                    err=abs(prev.get_volatility()-expected);fixed=abs(fix.get_volatility()-expected)
                    stale+=int(err>1e-12);max_error=max(max_error,err);max_fixed=max(max_fixed,fixed);checked+=1
                assert prev.get_alert_trend()==fix.get_alert_trend()
    check("native volatility correction preserves event and alert decisions",checked==18*120*4,dict(samples=checked,stale_baseline=stale,maximum_old_error=max_error,maximum_corrected_error=max_fixed))
    check("native current volatility matches current window",max_fixed==0.)
    check("native near-equal histogram collapses signal",estimate_entropy([1.,1.000001,1.000002,1.000003])==0)
    # Duplicate root does not advance entropy observer nor native state.
    h=NativeEntropyPMR(new());h.observe(.3,.05,"same-root")
    old=(h.count,h.g.state.Ψ,h.g.state.σ,list(h.pmr_samples))
    try:h.observe(.9,.05,"same-root")
    except ValueError:pass
    else:raise AssertionError("duplicate root admitted")
    check("duplicate root rejected before native trajectory mutation",old==(h.count,h.g.state.Ψ,h.g.state.σ,list(h.pmr_samples)))
    # Dormant scope state is completely separate.
    a=NativeEntropyPMR(new());b=NativeEntropyPMR(new())
    for i in range(10):a.observe(.3,.05,f"a{i}")
    frozen=(a.count,a.g.state.Ψ,a.g.state.σ,list(a.pmr_samples),list(a.pmr_entropy),[x.get_entropy_trend() for x in a.observers.values()])
    for i in range(10):b.observe(.9 if i%2 else -.9,.05,f"b{i}")
    check("unrelated contextual disturbance does not mutate observer",frozen==(a.count,a.g.state.Ψ,a.g.state.σ,list(a.pmr_samples),list(a.pmr_entropy),[x.get_entropy_trend() for x in a.observers.values()]))
    crypto.close()
    return dict(checks=checks,authenticated_receipts=len(checks)+len(summaries),summaries=summaries,trajectories=traces,
                notes="Native estimator composition only; no controller feedback. Synthetic controlled runs.")
if __name__=="__main__":main()
