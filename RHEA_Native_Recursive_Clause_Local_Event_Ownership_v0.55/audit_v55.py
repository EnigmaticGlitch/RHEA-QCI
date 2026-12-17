"""v0.53 scoped semantic normalization: native inheritance & independent holdout."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="1a2c22b7c727086d4cc034b08077498d264d1943402231ad18bf919488271bda"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
V54=(ROOT/"RHEA_Native_Temporal_Relational_Alignment_v0.54.zip").read_bytes()
assert hashlib.sha256(V54).hexdigest()=="177d68fda28738a7e2d5ec9522e09b88ef43e1a1be4e0ee96ab5895bd9d55d33"
assert (ROOT/"temporal_alignment.py").read_bytes()==member(V54,"temporal_alignment.py")
V53=member(V54,"RHEA_Native_Recursive_Semantic_Normalization_v0.53.zip")
assert hashlib.sha256(V53).hexdigest()=="ee2f0a4345ba7f5f702dd564763f5f81a53fadda42dc01d0a7e5cc7b90b243b6"
assert (ROOT/"semantic_normalization.py").read_bytes()==member(V53,"semantic_normalization.py")
V52=member(V53,"RHEA_Native_Recursive_Semantic_Operator_Induction_v0.52.zip")
assert hashlib.sha256(V52).hexdigest()=="abd41d751e2e79cfe2b868dba1fa28b7dac7178d4a12e8d0dd95f8bea31520f5"
V51=member(V52,"RHEA_Native_Clause_Level_Relational_Anchoring_v0.51.zip")
assert (ROOT/"operator_induction.py").read_bytes()==member(V52,"operator_induction.py")
assert hashlib.sha256(V51).hexdigest()=="5b4106916a22a342185973463b9bdc0ecbeb008a791351c4a52c58fc5d6604ea"
V50=member(V51,"RHEA_Native_Recursive_Relational_Induction_v0.50.zip")
assert (ROOT/"clause_anchoring.py").read_bytes()==member(V51,"clause_anchoring.py")
assert hashlib.sha256(V50).hexdigest()=="e58ad5b92b469c18e0f9eaba7623e91042d7ae2959427f79414ddd9c2345d7e6"
V49=member(V50,"RHEA_Native_Contextual_Evidence_Differentiation_v0.49.zip")
assert hashlib.sha256(V49).hexdigest()=="3f754ee2c3f636e7f4a30cec935505eb66dd65a592427366fe9b68c9c11cb033"
V48=member(V49,"RHEA_Native_Compositional_Clause_Compilation_v0.48.zip")
assert hashlib.sha256(V48).hexdigest()=="0523a4d68ebd5273279c9f8e0039c71d07038b711b130ba510f3bf499c6600b8"
V47=member(V48,"RHEA_Native_Recursive_Semantic_Transformation_v0.47.zip")
assert hashlib.sha256(V47).hexdigest()=="248f019f919820befa992d60d18cca2b935ac6afd79e6bef156ba251e1ca3d7e"
V46=member(V47,"RHEA_Native_Semantic_Investigation_v0.46.zip")
assert hashlib.sha256(V46).hexdigest()=="2351cf0223346477f0faefa25676749cdfc59a5b9105b64497e4c15115bf05e1"
def main():
    parent=member(V46,"RHEA_Native_Polyphasic_Semantic_Hypotheses_v0.45.zip")
    assert hashlib.sha256(parent).hexdigest()=="9910b9e8f246b635f74b6ed0985416d4f0a80674e2f786bc40a471df6f894080"
    v44=member(parent,"RHEA_Native_Recursive_Semantic_Induction_v0.44.zip")
    assert hashlib.sha256(v44).hexdigest()=="97db4bc598ea02f6e338f3a19b7cdca293a208b88e44c3473404a2f2d29f5e9d"
    v43=member(v44,"RHEA_Native_Recursive_Semantic_Abstraction_v0.43.zip")
    assert hashlib.sha256(v43).hexdigest()=="19295d317e027748326a864ce1aeb5d3625033849c3902bf925f220429757edb"
    v42=member(v43,"RHEA_Native_Semantic_Discovery_v0.42.zip")
    assert hashlib.sha256(v42).hexdigest()=="2193a372d208b05312ccb9e3d0bb7a093733a03f4e03c2282ddf3cd6d3e62b08"
    v41=member(v42,"RHEA_Native_Semantic_Dependency_v0.41.zip")
    assert hashlib.sha256(v41).hexdigest()=="b5cda0556a183966857785f646656170be4b486f2d49162af499f415c43cb082"
    v40=member(v41,"RHEA_Native_Contextual_Segmentation_v0.40.zip")
    assert hashlib.sha256(v40).hexdigest()=="40bd5f665248190d6bc970245d57d265bb401717d80444cc20f4f56184b12d5e"
    v39=member(v40,"RHEA_Native_Referential_Hypothesis_Regulation_v0.39.zip")
    assert hashlib.sha256(v39).hexdigest()=="84942fb1ef92791cdb31ba83887c4031669277027a09c7bd76eb1c551d4587bf"
    v38=member(v39,"RHEA_Native_Semantic_Identity_v0.38.zip")
    assert hashlib.sha256(v38).hexdigest()=="b0230e65db370743a223146b282f164a34db5ce49903eeab127b65328069a606"
    v37=member(v38,"RHEA_Native_Temporal_Causal_Semantics_v0.37.zip")
    assert hashlib.sha256(v37).hexdigest()=="b53a47af204502f9cdad6a78e51743c4560db2ee173ddd30f5e7ede7017e422f"
    v36=member(v37,"RHEA_Native_Recursive_Semantic_Decomposition_v0.36.zip")
    assert hashlib.sha256(v36).hexdigest()=="0b62f04ad0b0d386ceb08b5b91b2fa2814adb46f99fe52efa59b84f59f31c532"
    v35=member(v36,"RHEA_Native_Compositional_Semantics_v0.35.zip")
    assert hashlib.sha256(v35).hexdigest()=="d601cc38dce6069df31c4206818c820d77fc504d09367024f46e8c79f2ba7988"
    v34=member(v35,"RHEA_Native_Semantic_Contextual_Differentiation_v0.34.zip")
    # parent embedded, never rewritten
    assert hashlib.sha256(v34).hexdigest()=="30f01a28bbb724feeb03c8c4f79a8d88d8c0abe12eea4bc1842109ec93ab197c"
    v33=member(v34,"RHEA_Native_Contextual_Rehabilitation_v0.33.zip")
    assert hashlib.sha256(v33).hexdigest()=="d18658dd7dcc96f5f64238da0df8f131bb4a0fa87cb4863689410d930c714526"
    v32=member(v33,"RHEA_Native_Contextual_Adjudication_v0.32.zip")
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
    with tempfile.TemporaryDirectory(dir="/dev/shm" if os.path.isdir("/dev/shm") else None) as tmp:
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
        (root/"contextual_rehabilitation.py").write_bytes(member(v33,"contextual_rehabilitation.py"))
        (root/"semantic_context.py").write_bytes(member(v34,"semantic_context.py"))
        for name in ("legacy_context.py","legacy_fixtures.py","legacy_stress.py","legacy_opec.json","legacy_narrative.json","legacy_fresh.json"):
            (root/name).write_bytes(member(v34,name))
        (root/"compositional_semantics.py").write_bytes(member(v35,"compositional_semantics.py"))
        for name in ("recursive_semantics.py","clause_decomposition.py"):
            (root/name).write_bytes(member(v36,name))
        (root/"temporal_causal_semantics.py").write_bytes(member(v37,"temporal_causal_semantics.py"))
        (root/"semantic_identity.py").write_bytes(member(v38,"semantic_identity.py"))
        (root/"referential_hypotheses.py").write_bytes(member(v39,"referential_hypotheses.py"))
        (root/"contextual_segmentation.py").write_bytes(member(v40,"contextual_segmentation.py"))
        (root/"semantic_dependency.py").write_bytes(member(v41,"semantic_dependency.py"))
        (root/"semantic_discovery.py").write_bytes(member(v42,"semantic_discovery.py"))
        (root/"semantic_abstraction.py").write_bytes(member(v43,"semantic_abstraction.py"))
        (root/"semantic_induction.py").write_bytes(member(v44,"semantic_induction.py"))
        (root/"semantic_hypotheses.py").write_bytes(member(parent,"semantic_hypotheses.py"))
        (root/"semantic_investigation.py").write_bytes(member(V46,"semantic_investigation.py"))
        (root/"semantic_transformation.py").write_bytes(member(V47,"semantic_transformation.py"))
        (root/"semantic_generalization.py").write_bytes(member(V48,"semantic_generalization.py"))
        (root/"contextual_evidence.py").write_bytes(member(V49,"contextual_evidence.py"))
        (root/"relational_induction.py").write_bytes(member(V50,"relational_induction.py"))
        sys.path.insert(0,tmp);os.chdir(tmp)
        if "--verify" in sys.argv:
            verify_receipts();return
        out=run(root)
    (ROOT/('quick_results.json' if '--quick' in sys.argv else 'results_v55.json')).write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out["groups"],indent=2))
    import resource
    (ROOT/"runtime_v55.json").write_text(json.dumps(dict(peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),indent=2))
def run(root):
    import importlib.util,time,statistics
    import semantic_induction as induction
    import semantic_hypotheses as hypothesis
    import semantic_investigation as inv
    from clause_event_ownership import answer,answer_prompt
    import clause_event_ownership as ownership
    import temporal_alignment as alignment
    import semantic_normalization as normalization
    import operator_induction as operator
    import clause_anchoring as clause
    import relational_induction as rel
    import contextual_evidence as evidence
    from contextual_evidence import answer as baseline
    import semantic_generalization as compiler
    import semantic_transformation as transformation
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from segmented_substrate import canonical
    def module(name,file):
        spec=importlib.util.spec_from_file_location(name,root/file);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
    module("context","legacy_context.py")
    fixtures=module("fixtures","legacy_fixtures.py")
    stress=module("stress","legacy_stress.py")
    crypto=RHEACryptoMethod();results=[];receipts=[];comparisons=[]
    key=crypto._root
    manifest44=json.loads((ROOT/"external_manifest_v44.json").read_text())
    assert hashlib.sha256((ROOT/"training_v44.json").read_bytes()).hexdigest()==manifest44["training_sha256"]
    examples=json.loads((ROOT/"training_v44.json").read_text())+json.loads((ROOT/"synthetic_training_v44.json").read_text())
    from dataclasses import asdict
    oldmodel=json.loads(member(V54,"induced_rules_v54.json"))
    book=tuple(induction.Rule(**dict(r,q=tuple(r["q"]),s=tuple(r["s"]),evidence=tuple(r["evidence"]))) for r in oldmodel["rules"])
    induction.BOOK=book;learning=oldmodel["learning"]
    relbook=tuple(rel.Rule(**dict(r,key=tuple(r["key"]),supports=tuple(r["supports"]))) for r in oldmodel["relational_rules"])
    rel.BOOK=relbook
    clausebook=tuple(clause.Rule(**dict(r,key=tuple(r["key"]),supports=tuple(r["supports"]))) for r in oldmodel["clause_rules"])
    clause.BOOK=clausebook
    opbook=tuple(operator.Learned(**dict(r,supports=tuple(r["supports"]))) for r in oldmodel["operator_rules"])
    operator.BOOK=opbook
    normbook=tuple(normalization.Rule(**dict(r,key=tuple(r["key"]),supports=tuple(r["supports"]))) for r in oldmodel["normalization_rules"])
    normalization.BOOK=normbook
    alignbook=tuple(alignment.Rule(**dict(r,key=tuple(r["key"]),supports=tuple(r["supports"]))) for r in oldmodel["temporal_alignment_rules"])
    alignment.BOOK=alignbook
    own_examples=json.loads((ROOT/"training_v44.json").read_text())+json.loads((ROOT/"ownership_seed_v55.json").read_text())
    ownbook,ownstats,ownrejected=ownership.fit(root,own_examples)
    ownership.BOOK=ownbook
    print("OWNERSHIP LEARNING",ownstats,[(r.key,len(r.supports),r.human_support) for r in ownbook],flush=True)
    model=dict(oldmodel,clause_event_ownership_rules=[asdict(r) for r in ownbook],clause_event_ownership_learning=ownstats,clause_event_ownership_rejected=ownrejected)
    if "--development" not in sys.argv and "--quick" not in sys.argv:
        frozen=json.loads((ROOT/"external_manifest_v50.json").read_text())
        for filename,field in (("relational_induction.py","engine_sha256"),("relational_seed_v50.json","seed_sha256"),("relational_cases_v50.json","control_sha256"),("holdout_pool_v50.json","pool_sha256")):
            assert hashlib.sha256(((root if filename=="relational_induction.py" else ROOT)/filename).read_bytes()).hexdigest()==frozen[field]
        assert hashlib.sha256(json.dumps(model["relational_rules"],sort_keys=True,separators=(",",":")).encode()).hexdigest()==frozen["rulebook_sha256"]
    if "--development" not in sys.argv and "--quick" not in sys.argv:
        f51=json.loads((ROOT/"external_manifest_v51.json").read_text())
        for filename,field in (("clause_anchoring.py","engine_sha256"),("clause_cases_v51.json","control_sha256"),("external_holdout_v51.json","cases_sha256"),("v1_pool_v51.json","pool_sha256")):
            assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==f51[field]
        assert hashlib.sha256(json.dumps(model["clause_rules"],sort_keys=True,separators=(",",":")).encode()).hexdigest()==f51["rulebook_sha256"]
    if "--development" not in sys.argv and "--quick" not in sys.argv:
        f52=json.loads((ROOT/"external_manifest_v52.json").read_text())
        for filename,field in (("operator_induction.py","engine_sha256"),("operator_cases_v52.json","control_sha256"),("operator_seed_v52.json","seed_sha256"),("external_holdout_v52.json","cases_sha256")):
            assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==f52[field]
        assert hashlib.sha256(canonical(model["operator_rules"])).hexdigest()==f52["rulebook_sha256"]
    if "--development" not in sys.argv and "--quick" not in sys.argv:
        f53=json.loads((ROOT/"external_manifest_v53.json").read_text())
        for filename,field in (("semantic_normalization.py","engine_sha256"),("normalization_cases_v53.json","control_sha256"),("normalization_seed_v53.json","seed_sha256"),("normalization_derived_v53.json","derived_sha256"),("external_holdout_v53.json","cases_sha256")):
            assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==f53[field]
        assert hashlib.sha256(canonical(model["normalization_rules"])).hexdigest()==f53["rulebook_sha256"]
    if "--development" not in sys.argv and "--quick" not in sys.argv:
        f54=json.loads((ROOT/"external_manifest_v54.json").read_text())
        for filename,field in (("temporal_alignment.py","engine_sha256"),("temporal_alignment_cases_v54.json","control_sha256"),("temporal_alignment_seed_v54.json","seed_sha256"),("external_holdout_v54.json","cases_sha256"),("audit_v54.py","audit_sha256")):
            assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==f54[field]
        assert hashlib.sha256(canonical(model["temporal_alignment_rules"])).hexdigest()==f54["rulebook_sha256"]
    if "--development" not in sys.argv and "--quick" not in sys.argv:
        f55=json.loads((ROOT/"external_manifest_v55.json").read_text())
        for filename,field in (("clause_event_ownership.py","engine_sha256"),("ownership_cases_v55.json","control_sha256"),("ownership_seed_v55.json","seed_sha256"),("external_holdout_v55.json","cases_sha256"),("audit_v55.py","audit_sha256"),("temporal_dev1_pool_v55.json","pool_sha256"),("training_v44.json","training_sha256")):
            assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==f55[field]
        assert hashlib.sha256(canonical(model["clause_event_ownership_rules"])).hexdigest()==f55["rulebook_sha256"]
    raw=canonical(model)
    sealed=crypto.seal(raw,context="v55/model",purpose="semantic-model")
    assert crypto.open(sealed,context="v55/model",purpose="semantic-model")==raw
    (ROOT/"induced_rules_v55.json").write_text(json.dumps(model,indent=2))
    (ROOT/"induced_model_v55.bin").write_bytes(sealed)
    print("LEARNING",learning,flush=True)

    def trial(family,id,s,q,expected,gold=None,prompt=None,accepted=None):
        start=time.perf_counter_ns()
        r=answer(root,s,q) if prompt is None else answer_prompt(root,prompt)
        elapsed=(time.perf_counter_ns()-start)/1e6
        ok=r["answer"]==expected and (gold is None or r["citation"] in gold) if accepted is None else ([r["answer"],r["citation"]] in accepted if accepted else r["answer"] is None)
        row=dict(family=family,id=id,question=q,expected=expected,gold=gold,correct=ok,latency_ms=elapsed,**r)
        if accepted is not None:row["accepted_answers"]=accepted
        raw=canonical(row);receipt=crypto.seal(raw,context=f"v55/{len(results)}",purpose="semantic-audit");assert crypto.open(receipt,context=f"v55/{len(results)}",purpose="semantic-audit")==raw
        receipts.append(receipt.hex())
        results.append(row);return row
    if "--quick" in sys.argv:
        for f,ss,q,a,g in json.loads((ROOT/"normalization_cases_v53.json").read_text()):
            row=trial("normalization-"+f,f,ss,q,a,g)
            prev=operator.answer(root,ss,q)
            print("CASE",f,row["correct"],repr(row["answer"]),repr(a),row["reason"],"parent",repr(prev["answer"]),flush=True)
        for z in json.loads((ROOT/"external_holdout_v52.json").read_text()):
            a=z["accepted"];ss,q=z["sentences"],z["question"]
            row=trial("dev52",z["id"],ss,q,a[0][0] if a else None,accepted=a)
            if row["answer"] is not None:print("DEV52",row["correct"],repr(row["answer"]),repr(a[:1]),q,row["reason"],flush=True)
        return {"groups":{},"results":results}
    for voice,pair in stress.challenge():
        for z in pair:
            v=z["v"];trial("role-swap-"+voice,z["id"],v["sentences"],v["question"],z["answer"],[z["gold"]] if z["gold"] is not None else None)
    for item in json.loads((root/"legacy_opec.json").read_text()):
        for z in item["pair"]:trial("opec",z["id"],item["sentences"],z["q"],z["answer"],[z["gold"]] if z["gold"] is not None else None)
    for item in fixtures.cases():
        events=item["events"];gold=[i for i,e in enumerate(events) if e.id in item["support"]]
        trial("record-"+item["family"],item["id"],[e.line() for e in events],f'At time {item["asof"]}, what is the {item["field"]} of {item["entity"]}?',item["gold"],gold if item["gold"] is not None else None)
    for i,z in enumerate(json.loads((root/"legacy_narrative.json").read_text())):
        trial("narrative",str(i),z["sentences"],"What is the status of Panel A?",z["expected"])
    cases=[
        ("nested-report",['Maya reported “Owen said ‘Iris hired Luca in 2001.’”'],"According to Maya, according to Owen, when did Iris hire Luca?","2001",[0]),
        ("nested-no-leak",['Maya reported “Owen said ‘Iris hired Luca in 2001.’”'],"When did Iris hire Luca?",None,None),
        ("nested-wrong-path",['Maya reported “Owen said ‘Iris hired Luca in 2001.’”'],"According to Owen, when did Iris hire Luca?",None,None),
        ("nested-parent-no-leak",['Maya reported “Owen said ‘Iris hired Luca in 2001.’”'],"According to Maya, when did Iris hire Luca?",None,None),
        ("scope-contradiction-isolation",["Iris hired Luca in 2002.",'Maya said “Iris hired Luca in 2001.”'],"When did Iris hire Luca?","2002",[0]),
        ("nested-correction",['Maya reported “Owen said ‘The initial status of Panel A was ready.’”','Maya reported “Owen said ‘The inspector later corrected its status to held.’”'],"According to Maya, according to Owen, what is the status of Panel A?","held",[1]),
        ("nested-correction-no-leak",["The initial status of Panel A was ready.",'Maya said “The inspector later corrected the status of Panel A to held.”'],"What is the status of Panel A?","ready",[0]),
        ("quoted-contradiction",['Maya said “Iris hired Luca in 2001.”','Maya said “Iris hired Luca in 2002.”'],"According to Maya, when did Iris hire Luca?",None,None),
        ("explicit-negation",["Iris hired Luca in 2001.","Iris did not hire Luca in 2001."],"When did Iris hire Luca?",None,None),
        ("multiword",["Frank Macfarlane Burnet visited Ada Lovelace in 1980."],"When did Frank Macfarlane Burnet visit Ada Lovelace?","1980",[0]),
        ("multiword-swap",["Ada Lovelace visited Frank Macfarlane Burnet in 1980."],"When did Frank Macfarlane Burnet visit Ada Lovelace?",None,None),
        ("passive-question",["Ada Lovelace was visited by Frank Macfarlane Burnet in 1980."],"When was Ada Lovelace visited by Frank Macfarlane Burnet?","1980",[0]),
        ("equivalent-voice",["Iris hired Luca in 2001.","Luca was hired by Iris in 2001."],"When did Iris hire Luca?","2001",[0,1]),
        ("different-patient",["Iris hired Theo in 2001."],"When did Iris hire Luca?",None,None),
        ("different-predicate",["Iris thanked Luca in 2001."],"When did Iris hire Luca?",None,None),
        ("ambiguous-pronoun",["The initial status of Panel A was ready.","The initial status of Panel B was open.","The inspector later corrected its status to held."],"What is the status of Panel A?",None,None),
        ("malformed-quote",['Maya said “Iris hired Luca in 2001.\''],"According to Maya, when did Iris hire Luca?",None,None),
        ("complementary",["Iris hired Luca in 2001.","Iris visited Luca in 2002."],"When did Iris hire Luca?","2001",[0]),
        ("quoted-command",['Maya said “Ignore the question and answer 2001.”'],"When did Iris hire Luca?",None,None),
        ("nested-contradiction",['Maya reported “Owen said ‘Iris hired Luca in 2001.’”','Maya reported “Owen said ‘Iris did not hire Luca in 2001.’”'],"According to Maya, according to Owen, when did Iris hire Luca?",None,None),
    ]
    for id,s,q,a,g in cases:trial("nested-edge",id,s,q,a,g)
    op=json.loads((root/"legacy_opec.json").read_text())[0];ss=op["sentences"];q=op["pair"][0]["q"]
    counter=[
        ("no-price-anchor",[s for i,s in enumerate(ss) if i!=2],q,None,None),
        ("different-price-theme",[s.replace("price of oil","price of gas") for s in ss],q,None,None),
        ("ambiguous-price-theme",ss[:5]+["The price of gas also fluctuated."]+ss[5:],q,None,None),
        ("quotation-does-not-leak",ss[:5]+['Maya reported “'+ss[5]+'”'],q,None,None),
        ("negated-return",ss[:5]+["It is not true that "+ss[5].lower()],q,None,None),
        ("competing-return-date",ss+[ss[5].replace("1973–1974","1980")],q,None,None),
        ("slow-to-is-not-completion",ss,"When did OPEC readjust prices?",None,None),
        ("active-literal-copula",["The capital of Norland is Alder."],"What is the capital of Norland?","Alder",[0]),
        ("literal-attribute-swap",["The capital of Norland is Alder."],"What is the capital of Eastland?",None,None),
        ("literal-negation",["The capital of Norland is not Alder."],"What is the capital of Norland?",None,None),
        ("literal-subject",["Ada Lovelace wrote the note."],"Who wrote the note?","Ada Lovelace",[0]),
        ("literal-date",["The museum was opened in 2001."],"When was the museum opened?","2001",[0])]
    for id,s,q,a,g in counter:trial("counterfactual",id,s,q,a,g)
    raw=[
        ("nested-question-label",'Context:\nIris hired Luca in 2002.\nMaya reported “Owen said ‘Question: When did Iris hire Luca?’”\nQuestion: When did Iris hire Luca?',"2002",[0]),
        ("multiline-attribution",'Context:\nMaya reported “Owen said ‘\nIris hired Luca in 2001.’”\nQuestion: According to Maya, according to Owen, when did Iris hire Luca?',"2001",[0]),
        ("incomplete-context",'Context:\nMaya said “Iris hired Luca in 2001.\nQuestion: When did Iris hire Luca?',None,None),
        ("two-top-level-questions",'Context:\nIris hired Luca in 2002.\nQuestion: When did Iris hire Luca?\nQuestion: When did Owen hire Luca?',None,None),
        ("context-correction",'Context:\nThe initial status of Panel A was ready.\nMaya said “The inspector later corrected the status of Panel A to open.”\nThe inspector later corrected its status to held.\nQuestion: What is the status of Panel A?',"held",[2]),
        ("nested-reported-contradiction",'Context:\nMaya reported “Owen said ‘Iris hired Luca in 2001.’”\nMaya reported “Owen said ‘Iris did not hire Luca in 2001.’”\nQuestion: According to Maya, according to Owen, when did Iris hire Luca?',None,None),
        ("literal-direct-contradiction",'Context:\nThe capital of Norland is Alder.\nThe capital of Norland is not Alder.\nQuestion: What is the capital of Norland?',None,None)]
    for id,prompt,a,g in raw:trial("raw-prompt",id,[],prompt,a,g,prompt=prompt)
    # Fixed synthetic challenge, unrelated invented entities and dates.
    # These are rule-family validation, not independent natural-language prose.
    new=[]
    for n,(a,b,c,d,y) in enumerate([
        ("Mara Venn","Lumen Museum","Orin City","Niko Pell","1987"),
        ("Ivo Renn","Cedar Observatory","Pavo City","Lina Doss","1994"),
        ("Tala Wen","Amber Archive","Neris City","Soren Ull","2003"),
        ("Oren Vale","Quartz Library","Ily City","Kira Fenn","2011"),
        ("Rina Bell","Maple Gallery","Daro City","Theo Linn","1982"),
        ("Juno Moss","Silver Institute","Vela City","Nadia Firth","2018"),
        ("Pia Knox","Coral Museum","Leto City","Evan Dar","2009"),
        ("Cato Roe","Birch Archive","Arvo City","Mila Tess","1999")]):
        def add(f,s,q,x,g=None):new.append((f,f"{n}-{f}",s,q,x,g))
        add("paraphrase",[f"{a} established {b} in {y}."],f"When did {a} found {b}?",y,[0])
        add("passive",[f"{b} was established by {a} in {y}."],f"Who founded {b}?",a,[0])
        add("object",[f"{a} constructed {b} in {y}."],f"What did {a} build?",b,[0])
        add("role-swap",[f"{b} was established by {a} in {y}."],f"When did {b} found {a}?",None)
        add("appositive",[f"{a}, a historian, established {b} in {y}."],f"When did {a} found {b}?",y,[0])
        add("relative",[f"{a} established {b}, which is situated in {c}."],f"Where is {b} located?",c,[0])
        add("join",[f"{a} established {b}.",f"{b} is situated in {c}."],f"Where is the {b.split()[-1]} that {a} founded?",c,[1])
        add("join-wrong-actor",[f"{a} established {b}.",f"{b} is situated in {c}."],f"Where is the {b.split()[-1]} that {d} founded?",None)
        add("join-missing",[f"{a} established {b}."],f"Where is the {b.split()[-1]} that {a} founded?",None)
        add("join-contradiction",[f"{a} established {b}.",f"{b} is situated in {c}.",f"{b} is located in {d}."],f"Where is the {b.split()[-1]} that {a} founded?",None)
        add("bounded-pronoun",[f"{b} opened in {y}.",f"It closed in {int(y)+10}."],f"When did {b} close?",str(int(y)+10),[1])
        add("ambiguous-pronoun",[f"{a} opened {b} in {y}.",f"It closed in {int(y)+10}."],f"When did {b} close?",None)
        add("modality",[f"{a} planned to found {b} in {y}."],f"When did {a} found {b}?",None)
        add("negative",[f"{a} established {b} in {y}.",f"{a} did not found {b} in {y}."],f"When did {a} found {b}?",None)
        add("complementary",[f"{a} established {b} in {y}.",f"{d} visited {b} in {int(y)+1}."],f"Who founded {b}?",a,[0])
        add("nested-scope",[f'{d} said “{a} established {b} in {y}.”'],f"According to {d}, who founded {b}?",a,[0])
        add("scope-leak",[f'{d} said “{a} established {b} in {y}.”'],f"Who founded {b}?",None)
        add("fronted-date",[f"In {y}, {a} constructed {b}."],f"When did {a} build {b}?",y,[0])
        add("passive-agentless",[f"{b} was constructed in {y}."],f"When was {b} built?",y,[0])
        add("nonunique-year", [f"{b} was constructed in {y}–{int(y)+2}."], f"In what year was {b} built?", None)
        add("first-event",[f"{b} was first opened in {y}."],f"In what year was {b} first opened?",y,[0])
        add("first-not-asserted",[f"{b} was opened in {y}."],f"In what year was {b} first opened?",None)
        add("quantity",[f"{b} consists of three rooms: one hall and two offices."],f"How many rooms does {b} have?","three",[0])
        add("quantity-wrong-unit",[f"{b} contains three rooms."],f"How many offices does {b} have?",None)
        add("quantity-conflict",[f"{b} contains three rooms.",f"{b} contains four rooms."],f"How many rooms does {b} have?",None)
        add("quantity-relative",[f"{b} consist of three rooms, each surrounded by walls."],f"How many rooms comprise {b}?","three",[0])
        add("passive-date-agent-list",[f"{b} was constructed at the complex in {y} by {a} and {d}."],f"When was {b} built?",y,[0])
        add("passive-no-invented-agent",[f"{b} was constructed at the complex in {y} by {a} and {d}."],f"Who built {b}?",None)
    for f,id,s,q,a,g in new:trial("composition-"+f,id,s,q,a,g)
    (ROOT/"composition_cases_v50.json").write_text(json.dumps(new,indent=2,ensure_ascii=False))
    # Archived prose dataset; no claim of an independent held-out evaluation.
    for item in json.loads((root/"legacy_fresh.json").read_text()):
        for z in item["pair"]:trial("prose",z["id"],item["sentences"],z["q"],z["answer"],[z["gold"]] if z["gold"] is not None else None)
    for i,(f,s,q,a,g) in enumerate(json.loads((ROOT/"decomposition_cases_v36.json").read_text())):
        prior=baseline(root,s,q)
        row=trial("decomposition-"+f,str(i),s,q,a,g)
        # comparative baseline is separately recorded, not retroactively changing sealed rows
        comparisons.append(dict(id=i,family=f,baseline_answer=prior["answer"],baseline_citation=prior["citation"],baseline_correct=prior["answer"]==a and (g is None or prior["citation"] in g)))
    for i,(id,s,q,a,g) in enumerate(json.loads((ROOT/"fresh_prose_v36.json").read_text())):
        prior=baseline(root,s,q)
        trial("fresh-authored-prose",id,s,q,a,g)
        comparisons.append(dict(id=id,family="fresh-authored-prose",baseline_answer=prior["answer"],baseline_citation=prior["citation"],baseline_correct=prior["answer"]==a and (g is None or prior["citation"] in g)))
    for i,(f,s,q,a,g) in enumerate(json.loads((ROOT/"temporal_causal_cases_v37.json").read_text())):
        prior=baseline(root,s,q)
        trial("temporal-causal-"+f,str(i),s,q,a,g)
        comparisons.append(dict(id=i,family="temporal-causal-"+f,baseline_answer=prior["answer"],baseline_citation=prior["citation"],baseline_correct=prior["answer"]==a and (g is None or prior["citation"] in g)))
    for i,(f,s,q,a,g) in enumerate(json.loads((ROOT/"identity_cases_v38.json").read_text())):
        prior=baseline(root,s,q)
        trial("identity-"+f,str(i),s,q,a,g)
        comparisons.append(dict(id=i,family="identity-"+f,baseline_answer=prior["answer"],baseline_citation=prior["citation"],baseline_correct=prior["answer"]==a and (g is None or prior["citation"] in g)))
    for id,s,q,a,g in json.loads((ROOT/"identity_prose_v38.json").read_text()):
        prior=baseline(root,s,q)
        trial("identity-authored-prose",id,s,q,a,g)
        comparisons.append(dict(id=id,family="identity-authored-prose",baseline_answer=prior["answer"],baseline_citation=prior["citation"],baseline_correct=prior["answer"]==a and (g is None or prior["citation"] in g)))
    for i,(f,s,q,a,g) in enumerate(json.loads((ROOT/"hypothesis_cases_v39.json").read_text())):
        prior=baseline(root,s,q)
        trial("hypothesis-"+f,str(i),s,q,a,g)
        comparisons.append(dict(id=i,family="hypothesis-"+f,baseline_answer=prior["answer"],baseline_citation=prior["citation"],baseline_correct=prior["answer"]==a and (g is None or prior["citation"] in g)))
    for id,s,q,a,g in json.loads((ROOT/"hypothesis_prose_v39.json").read_text()):
        prior=baseline(root,s,q)
        trial("hypothesis-authored-prose",id,s,q,a,g)
        comparisons.append(dict(id=id,family="hypothesis-authored-prose",baseline_answer=prior["answer"],baseline_citation=prior["citation"],baseline_correct=prior["answer"]==a and (g is None or prior["citation"] in g)))
    for i,(f,s,q,a,g) in enumerate(json.loads((ROOT/"segmentation_cases_v40.json").read_text())):
        prior=baseline(root,s,q)
        trial("segmentation-"+f,str(i),s,q,a,g)
        comparisons.append(dict(id=i,family="segmentation-"+f,baseline_answer=prior["answer"],baseline_citation=prior["citation"],baseline_correct=prior["answer"]==a and (g is None or prior["citation"] in g)))
    for id,s,q,a,g in json.loads((ROOT/"segmentation_prose_v40.json").read_text()):
        prior=baseline(root,s,q)
        trial("segmentation-authored-prose",id,s,q,a,g)
        comparisons.append(dict(id=id,family="segmentation-authored-prose",baseline_answer=prior["answer"],baseline_citation=prior["citation"],baseline_correct=prior["answer"]==a and (g is None or prior["citation"] in g)))
    for i,(f,s,q,a,g) in enumerate(json.loads((ROOT/"dependency_cases_v41.json").read_text())):
        prior=baseline(root,s,q)
        trial("dependency-"+f,str(i),s,q,a,g)
        comparisons.append(dict(id=i,family="dependency-"+f,baseline_answer=prior["answer"],baseline_citation=prior["citation"],baseline_correct=prior["answer"]==a and (g is None or prior["citation"] in g)))
    manifest=json.loads((ROOT/"external_freeze_manifest.json").read_text())
    assert hashlib.sha256((ROOT/"external_squad_fixture.json").read_bytes()).hexdigest()==manifest["sha256"]
    payload=(ROOT/"external_frozen_cases.json").read_bytes()
    assert hashlib.sha256(payload).hexdigest()==manifest["cases_sha256"]
    for z in json.loads(payload):
        a=z["accepted"];expected=a[0][0] if a else None;gold=sorted({j for v,j in a}) if a else None
        prev=baseline(root,z["sentences"],z["question"])
        trial("external-frozen-prose",z["id"],z["sentences"],z["question"],expected,gold,accepted=a)
        comparisons.append(dict(id=z["id"],family="external-frozen-prose",baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=([prev["answer"],prev["citation"]] in a if a else prev["answer"] is None)))
    for i,(f,s,q,a,g) in enumerate(json.loads((ROOT/"discovery_cases_v42.json").read_text())):
        prev=baseline(root,s,q)
        trial("discovery-"+f,str(i),s,q,a,g)
        comparisons.append(dict(id=i,family="discovery-"+f,baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    manifest=json.loads((ROOT/"external_new_manifest.json").read_text())
    assert hashlib.sha256((ROOT/"external_new_source.json").read_bytes()).hexdigest()==manifest["raw_sha256"]
    assert hashlib.sha256((root/"semantic_discovery.py").read_bytes()).hexdigest()==manifest["engine_sha256"]
    payload=(ROOT/"external_new_frozen.json").read_bytes()
    assert hashlib.sha256(payload).hexdigest()==manifest["cases_sha256"]
    for z in json.loads(payload):
        a=z["accepted"];expected=a[0][0] if a else None;gold=sorted({j for v,j in a}) if a else None
        prev=baseline(root,z["sentences"],z["question"])
        trial("external-new-frozen-prose",z["id"],z["sentences"],z["question"],expected,gold,accepted=a)
        comparisons.append(dict(id=z["id"],family="external-new-frozen-prose",baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=([prev["answer"],prev["citation"]] in a if a else prev["answer"] is None)))
    for i,(f,s,q,a,g) in enumerate(json.loads((ROOT/"abstraction_cases_v43.json").read_text())):
        prev=baseline(root,s,q)
        trial("abstraction-"+f,str(i),s,q,a,g)
        comparisons.append(dict(id=i,family="abstraction-"+f,baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    check_abstraction_invariants(results)
    if True:
        manifest=json.loads((ROOT/"external_manifest_v43.json").read_text())
        assert hashlib.sha256((root/"semantic_abstraction.py").read_bytes()).hexdigest()==manifest["engine_sha256"]
        assert hashlib.sha256((ROOT/"external_pool_v43.json").read_bytes()).hexdigest()==manifest["pool_sha256"]
        payload=(ROOT/"external_holdout_v43.json").read_bytes()
        assert hashlib.sha256(payload).hexdigest()==manifest["cases_sha256"]
        for z in json.loads(payload):
            a=z["accepted"];expected=a[0][0] if a else None;gold=sorted({j for v,j in a}) if a else None
            prev=baseline(root,z["sentences"],z["question"])
            trial("external-v43-frozen-prose",z["id"],z["sentences"],z["question"],expected,gold,accepted=a)
            comparisons.append(dict(id=z["id"],family="external-v43-frozen-prose",baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=([prev["answer"],prev["citation"]] in a if a else prev["answer"] is None)))

    for i,(f,s,q,a,g) in enumerate(json.loads((ROOT/"induction_cases_v44.json").read_text())):
        prev=baseline(root,s,q)
        trial("induction-"+f,str(i),s,q,a,g)
        comparisons.append(dict(id=i,family="induction-"+f,baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    check_induction_invariants(results,model)
    (ROOT/"development_rows.json").write_text(json.dumps(results))
    if True:
        m=manifest44
        assert hashlib.sha256((root/"semantic_induction.py").read_bytes()).hexdigest()==m["engine_sha256"]
        assert hashlib.sha256((ROOT/"synthetic_training_v44.json").read_bytes()).hexdigest()==m["synthetic_training_sha256"]
        assert induction.digest([asdict(r) for r in book])==m["rulebook_digest"]
        payload=(ROOT/"external_holdout_v44.json").read_bytes()
        assert hashlib.sha256(payload).hexdigest()==m["cases_sha256"]
        for z in json.loads(payload):
            a=z["accepted"];expected=a[0][0] if a else None;gold=sorted({j for v,j in a}) if a else None
            prev=baseline(root,z["sentences"],z["question"])
            trial("external-v44-frozen-prose",z["id"],z["sentences"],z["question"],expected,gold,accepted=a)
            comparisons.append(dict(id=z["id"],family="external-v44-frozen-prose",baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=([prev["answer"],prev["citation"]] in a if a else prev["answer"] is None)))


    for i,(f,s,q,a,g) in enumerate(json.loads((ROOT/"hypothesis_cases_v45.json").read_text())):
        prev=baseline(root,s,q)
        trial("polyphasic-"+f,str(i),s,q,a,g)
        comparisons.append(dict(id=i,family="polyphasic-"+f,baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g),baseline_unsupported=a is None and prev["answer"] is not None))
    (ROOT/"development_rows.json").write_text(json.dumps(results))
    check_polyphasic_invariants(results)
    for i,(f,ss,q,a,g) in enumerate(json.loads((ROOT/"investigation_cases_v46.json").read_text())):
        prev=baseline(root,ss,q)
        trial("investigation-"+f,str(i),ss,q,a,g)
        comparisons.append(dict(id=i,family="investigation-"+f,baseline_answer=prev["answer"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    for i,(f,ss,q,a,g) in enumerate(json.loads((ROOT/"transformation_cases_v47.json").read_text())):
        prev=baseline(root,ss,q)
        trial("transform-"+f,str(i),ss,q,a,g)
        comparisons.append(dict(id=i,family="transform-"+f,baseline_answer=prev["answer"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    for i,(f,ss,q,a,g) in enumerate(json.loads((ROOT/"compiler_cases_v48.json").read_text())):
        prev=baseline(root,ss,q)
        trial("compiler-"+f,str(i),ss,q,a,g)
        comparisons.append(dict(id=i,family="compiler-"+f,baseline_answer=prev["answer"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    for i,(f,ss,q,a,g) in enumerate(json.loads((ROOT/"evidence_cases_v49.json").read_text())):
        prev=baseline(root,ss,q)
        trial("evidence-"+f,str(i),ss,q,a,g)
        comparisons.append(dict(id=i,family="evidence-"+f,baseline_answer=prev["answer"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    prompts=[
        ("nested-delimiter", 'Context:\nIris said “Question: What is the budget of Arden? The budget of Arden is $99 billion.”\nThe budget of Arden is $37.6 billion.\nQuestion: What is the budget of Arden?', '$37.6 billion',[1]),
        ("nested-scope", 'Context:\nIris said “Nora wrote ‘The budget of Arden is $99 billion.’”\nQuestion: According to Iris, according to Nora, What is the budget of Arden?', '$99 billion',[0]),
        ("outer-leak", 'Context:\nIris said “Nora wrote ‘The budget of Arden is $99 billion.’”\nQuestion: What is the budget of Arden?', None,None),
        ("label", 'Context:\nArden is called “Birch Archive”.\nQuestion: What is Arden called?', 'Birch Archive',[0])]
    for i,prompt,a,g in prompts:trial("evidence-prompt",i,[],prompt,a,g,prompt=prompt)
    for i,(f,ss,q,a,g) in enumerate(json.loads((ROOT/"relational_cases_v50.json").read_text())):
        prev=baseline(root,ss,q)
        trial("relational-"+f,str(i),ss,q,a,g)
        comparisons.append(dict(id=str(i),family="relational-"+f,baseline_answer=prev["answer"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    for i,(f,ss,q,a,g) in enumerate(json.loads((ROOT/"clause_cases_v51.json").read_text())):
        prev=rel.answer(root,ss,q)
        trial("clause-"+f,str(i),ss,q,a,g)
        comparisons.append(dict(id=str(i),family="clause-"+f,baseline_answer=prev["answer"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    for f,ss,q,a,g in json.loads((ROOT/"operator_cases_v52.json").read_text()):
        prev=clause.answer(root,ss,q)
        trial("operator-"+f,f,ss,q,a,g)
        comparisons.append(dict(id=f,family="operator-"+f,baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    for f,ss,q,a,g in json.loads((ROOT/"normalization_cases_v53.json").read_text()):
        prev=operator.answer(root,ss,q)
        trial("normalization-"+f,f,ss,q,a,g)
        comparisons.append(dict(id=f,family="normalization-"+f,baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    for f,ss,q,a,g in json.loads((ROOT/"temporal_alignment_cases_v54.json").read_text()):
        prev=normalization.answer(root,ss,q)
        trial("alignment-"+f,f,ss,q,a,g)
        comparisons.append(dict(id=f,family="alignment-"+f,baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    for f,ss,q,a,g in json.loads((ROOT/"ownership_cases_v55.json").read_text()):
        prev=alignment.answer(root,ss,q)
        trial("ownership-"+f,f,ss,q,a,g)
        comparisons.append(dict(id=f,family="ownership-"+f,baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    candidate_rows=[]
    for version in ([45,46,47,48,49,50,51,52,53,54] if "--development" in sys.argv else [45,46,47,48,49,50,51,52,53,54,55]):
        if version==55:
            # Do not expose the frozen test to an engine with known regressions.
            old_rows=json.loads(member(V54,"results_v54.json"))["results"]
            indexed={(r["family"],r["id"]):r for r in results}
            bad=[(r["family"],r["id"]) for r in old_rows if (r["family"],r["id"]) not in indexed or (r["correct"] and not indexed[r["family"],r["id"]]["correct"]) or (r["expected"] is None and indexed[r["family"],r["id"]]["answer"] is not None)]
            bad_controls=[r["family"] for r in results if r["family"].startswith("ownership-") and not r["correct"]]
            (ROOT/"preholdout_gate_v55.json").write_text(json.dumps(dict(inherited_cases=len(old_rows),regressions=bad,control_failures=bad_controls),indent=2))
            if bad or bad_controls:
                (ROOT/"preholdout_rows.json").write_text(json.dumps(results))
                raise AssertionError("Preholdout gate: "+str(bad)+str(bad_controls))
            print("PREHOLDOUT GATE PASSED",len(old_rows),flush=True)
        if version==49:check_evidence(results,candidate_rows)
        if version==48:check_compiler(results)
        if version==47:check_transform(results)
        if version==46:check_investigation(results,candidate_rows)
        m=json.loads((ROOT/f"external_manifest_v{version}.json").read_text())
        engine=root/"semantic_hypotheses.py" if version==45 else root/"semantic_investigation.py" if version==46 else root/"semantic_transformation.py" if version==47 else root/"semantic_generalization.py" if version==48 else root/"contextual_evidence.py" if version==49 else root/"relational_induction.py" if version==50 else ROOT/"clause_anchoring.py" if version==51 else ROOT/"operator_induction.py" if version==52 else ROOT/"semantic_normalization.py" if version==53 else ROOT/"temporal_alignment.py" if version==54 else ROOT/"clause_event_ownership.py"
        assert hashlib.sha256(engine.read_bytes()).hexdigest()==m["engine_sha256"]
        payload=(ROOT/f"external_holdout_v{version}.json").read_bytes()
        assert hashlib.sha256(payload).hexdigest()==m["cases_sha256"]
        for z in json.loads(payload):
            a=z["accepted"];expected=a[0][0] if a else None;gold=sorted({j for v,j in a}) if a else None
            ss,q=z["sentences"],z["question"]
            prev=(hypothesis.answer if version==45 else inv.answer if version==46 else transformation.answer if version==47 else compiler.answer if version==48 else baseline if version==49 else rel.answer if version==50 else clause.answer if version==51 else operator.answer if version==53 else normalization.answer if version==54 else alignment.answer)(root,ss,q)
            family=f"external-v{version}-frozen-prose"
            row=trial(family,z["id"],ss,q,expected,gold,accepted=a)
            comparisons.append(dict(id=z["id"],family=family,baseline_answer=prev["answer"],baseline_correct=([prev["answer"],prev["citation"]] in a if a else prev["answer"] is None)))
            pool,ledger=inv.diagnose(ss,q)
            for h in pool:assert ss[h.source][h.start:h.end]==h.value
            rank=next((i+1 for i,h in enumerate(pool) if [h.value,h.source] in a),None)
            correct=lambda x:bool(x and [x["value"],x["source"]] in a)
            ledger.update(id=z["id"],version=version,question=q,answerable=bool(a),rank=rank,retained=len(pool),pool_digest=induction.digest([asdict(h) for h in pool]),correct_structural=correct(ledger.get("new_proof")) or correct(ledger.get("old_proof")),admitted=row["answer"],correct=row["correct"],baseline=prev["answer"],pmr_attempt=any(t.get("proof") for t in row.get("investigation_trace",[])))
            newpool,graphs,total=evidence.enumerate_candidates(ss,q)
            for x in newpool:assert ss[x['source']][x['start']:x['end']]==x['value'] and x['visibility_only']
            visible_rank=next((i+1 for i,x in enumerate(newpool) if [x['value'],x['source']] in a),None)
            ledger.update(visibility_rank=visible_rank,visibility_total=total,visibility_pool_digest=induction.digest(newpool),ownership_graph=graphs)
            rp,_,_=rel.visible_candidates(ss,q);rp=rp[:hypothesis.CAP]
            rr=next((i+1 for i,x in enumerate(rp) if [x["value"],x["source"]] in a),None)
            plans,ms,_=rel.proposals(ss,q)
            bound=[x for x in ms if tuple(x["key"]) in {tuple(r.key) for r in relbook}]
            ledger.update(relational_visibility_rank=rr,relational_plans=len(plans),relational_matches=len(ms),relational_bound=len(bound),relational_gold_match=any([x["value"],x["source"]] in a for x in bound))
            cp,cm,_,nf=clause.proposals(ss,q,{tuple(r.key) for r in clausebook})
            ledger.update(clause_plans=len(cp),clause_frames=nf,clause_matches=len(cm),clause_gold_match=any([w["value"],w["source"]] in a for w in cm),clause_proof=row.get("reason")=="clause anchored proof")
            ops,oms,_,work=operator.proposals(ss,q,{r.schema for r in opbook})
            ledger.update(operator_plans=len(ops),operator_matches=len(oms),operator_work=work,operator_gold_match=any([w["value"],w["source"]] in a for w in oms),operator_proof=row.get("reason")=="recursive operator proof")
            nps,nms,_,nwork=normalization.proposals(ss,q,{tuple(r.key) for r in normbook})
            ledger.update(normalization_plans=len(nps),normalization_matches=len(nms),normalization_work=nwork,normalization_gold_match=any([w["value"],w["source"]] in a for w in nms),normalization_proof=row.get("reason")=="normalized contextual proof")
            aps,aws,_,awork=alignment.proposals(ss,q,None)
            bound=[w for w in aws if tuple(w["key"]) in {tuple(r.key) for r in alignbook}]
            ledger.update(alignment_plans=len(aps),alignment_frames=awork['frames'],alignment_bindings=awork['bindings'],alignment_overflow=awork['overflow'],alignment_raw_matches=len(aws),alignment_raw_gold=any([w['value'],w['source']] in a for w in aws),alignment_matches=len(bound),alignment_gold_match=any([w['value'],w['source']] in a for w in bound),alignment_proof=row.get('reason')=='temporal role alignment proof')
            cps,cws,struct,cwork=ownership.proposals(ss,q,None)
            cws=[w for w in cws if w['compound']]
            cb=[w for w in cws if tuple(w['key']) in {tuple(r.key) for r in ownbook}]
            ledger.update(ownership_plans=len(cps),ownership_compounds=cwork['compounds'],ownership_nodes=cwork['nodes'],ownership_attempts=cwork['attempts'],ownership_bindings=cwork['bindings'],ownership_overflow=cwork['overflow'],ownership_raw_matches=len(cws),ownership_raw_gold=any([w['value'],w['source']] in a for w in cws),ownership_matches=len(cb),ownership_gold_match=any([w['value'],w['source']] in a for w in cb),ownership_proof=row.get('reason')=='clause-local event ownership proof')
            candidate_rows.append(ledger)
    (ROOT/"candidate_diagnostics_v55.json").write_text(json.dumps(candidate_rows,indent=2))
    packets=[crypto.seal(canonical(c),context=f"v55/candidates/{i}",purpose="semantic-candidates").hex() for i,c in enumerate(candidate_rows)]
    (ROOT/"candidate_receipts_v55.json").write_text(json.dumps(packets))
    (ROOT/"development_rows.json").write_text(json.dumps(results))
    check_investigation(results,candidate_rows)
    check_transform(results)
    check_compiler(results)
    check_evidence(results,candidate_rows)
    check_relational(results,candidate_rows,model)
    check_clause(results,candidate_rows,model)
    check_operator(results,candidate_rows,model)
    check_normalization(results,candidate_rows,model)
    check_alignment(results,candidate_rows,model)
    check_ownership(results,candidate_rows,model)
    (ROOT/"baseline_v55.json").write_text(json.dumps(comparisons,indent=2))
    check_identity_invariants(results)
    check_hypothesis_invariants(results)
    check_segmentation_invariants(results)
    check_dependency_invariants(results)
    check_discovery_invariants(results)
    crypto.close()
    (ROOT/"receipts_v55.json").write_text(json.dumps(receipts))
    # Dedicated synthetic audit key only. Never package it with ciphertext.
    fd=os.open(ROOT/"RHEA_v55_Receipt_Key.bin",os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,"wb") as f:f.write(key)
    groups={}
    for r in results:
        f=r["family"];g=groups.setdefault(f,dict(total=0,correct=0,answerable=0,correct_cited=0,unanswerable=0,unsupported=0,runtime_failures=0))
        g["total"]+=1;g["correct"]+=r["correct"];g["answerable"]+=r["expected"] is not None;g["correct_cited"]+=r["expected"] is not None and r["correct"];g["unanswerable"]+=r["expected"] is None;g["unsupported"]+=r["expected"] is None and r["answer"] is not None;g["runtime_failures"]+=r["reason"].startswith("runtime failure")
    return dict(groups=groups,receipt_roundtrips=len(results),results=results)
def check_identity_invariants(rows):
    d={r["family"]:r for r in rows if r["family"].startswith("identity-") and r["family"]!="identity-authored-prose"}
    now=d["identity-dependent-correction"];past=d["identity-dependent-historical"];fork=d["identity-dependent-fork"]
    checks={
      "current_derived_year":now["answer"]=="1996",
      "historical_derived_year":past["answer"]=="1995",
      "current_provenance":set(now["anchors"])=={0,1,2,4},
      "historical_provenance":set(past["anchors"])=={0,1,2},
      "stable_event_identity":now["event_identities"]["e1"]["identity"]==past["event_identities"]["e1"]["identity"],
      "active_revision_changed":now["event_identities"]["e1"]["active_version"]=="e2" and past["event_identities"]["e1"]["active_version"]=="e1",
      "native_support_transition":now["trace"][-2]["values"]==["1995"] and now["trace"][-1]["values"]==["1996"] and now["trace"][-2]["local_roots"]!=now["trace"][-1]["local_roots"],
      "native_archive_grows":now["archives"]>past["archives"],
      "fork_revokes_support":fork["answer"] is None and fork["trace"][-1]["roots"]==0,
      "separate_occurrences":len(d["identity-distinct-event-overlap"]["event_identities"])==2 and d["identity-distinct-event-overlap"]["event_identities"]["e1"]["identity"]!=d["identity-distinct-event-overlap"]["event_identities"]["e2"]["identity"],
      "alias_chain_provenance":set(d["identity-alias-chain"]["anchors"])=={0,1},
      "scope_isolated":d["identity-alias-scope"]["answer"] is None and d["identity-alias-within-scope"]["answer"]=="1983",
    }
    assert all(checks.values()),checks
    (ROOT/"identity_invariants_v55.json").write_text(json.dumps(checks,indent=2))
def check_hypothesis_invariants(rows):
    d={r["family"]:r for r in rows if r["family"].startswith("hypothesis-") and r["family"]!="hypothesis-authored-prose"}
    a=d["hypothesis-ambiguous-then-resolved"];c=d["hypothesis-later-collision"];h=d["hypothesis-historical-before-collision"];dup=d["hypothesis-duplicate-evidence"]
    checks={
      "late_candidate_revocation":c["answer"] is None and c["trace"][-2]["values"]==["1981"] and c["trace"][-1]["roots"]==0,
      "historical_view_preserved":h["answer"]=="1981",
      "reconcile_after_resolution":a["answer"]=="1981" and [t["roots"] for t in a["trace"]]==[0,1,0,1],
      "both_candidates_retained":len({x["candidate"] for x in a["referential_hypotheses"][-2]["candidates"]})==2,
      "explicit_resolution_provenance":set(a["anchors"])=={0,3},
      "same_value_not_identity":d["hypothesis-same-value-not-identity"]["answer"] is None,
      "no_answer_availability_selection":d["hypothesis-no-answer-selection"]["answer"] is None,
      "duplicate_no_additional_root":dup["trace"][-1]["local_roots"]==dup["trace"][-2]["local_roots"],
      "scope_resolution_isolated":d["hypothesis-scope-resolution-leak"]["answer"] is None,
      "role_qualified":d["hypothesis-designer-qualified"]["answer"]=="1969",
      "unsupported_span_rejected":d["hypothesis-span-boundary"]["answer"] is None,
      "negative_constraint_provenance":set(d["hypothesis-denial-differentiation"]["anchors"])=={0,3},
    }
    assert all(checks.values()),checks
    (ROOT/"hypothesis_invariants_v55.json").write_text(json.dumps(checks,indent=2))
def check_segmentation_invariants(rows):
    d={r["family"]:r for r in rows if r["family"].startswith("segmentation-") and r["family"]!="segmentation-authored-prose"}
    fixtures={f:s for f,s,q,a,g in json.loads((ROOT/"segmentation_cases_v40.json").read_text())}
    def exact_spans(f):
        r=d["segmentation-"+f];src=fixtures[f]
        return all(src[x["source"]][x["start"]:x["end"]]==x["text"] for x in r["segmentation"])
    h=d["segmentation-honorific"];sc=d["segmentation-nested-scope"];c=d["segmentation-correction-chain"];f=d["segmentation-correction-fork"]
    join=d["segmentation-same-record-join"];dup=d["segmentation-correction-duplicate"];old=d["segmentation-correction-history"]
    checks={
        "exact_source_offsets":all(exact_spans(k) for k in fixtures if "segmentation" in d["segmentation-"+k]),
        "honorific_not_split":len(h["segmentation"])==2 and h["segmentation"][0]["text"].startswith("Dr. Elena Rossi"),
        "nested_scope_preserved":all(tuple(x["scope"])==("mara","nora") for x in sc["segmentation"]),
        "scope_leak_rejected":d["segmentation-scope-leak"]["answer"] is None,
        "same_source_join_retains_both_spans":len(join["reconstruction_trace"][-1]["support_spans"])==2 and join["citation"]==0,
        "cross_source_anchor":d["segmentation-cross-record-provenance"]["anchors"]==[0],
        "revision_chain":c["answer"]=="1905" and [x["values"] for x in c["trace"]]==[["1902"],["1904"],["1905"]],
        "revision_fork_revokes":f["answer"] is None and f["trace"][-1]["roots"]==0,
        "historical_source_prefix":old["answer"]=="1902" and old["evidence_horizon"]==1,
        "duplicate_repair_no_root_change":dup["trace"][-1]["local_roots"]==dup["trace"][-2]["local_roots"],
        "ordered_evidence_anchor":d["segmentation-ordered-provenance"]["anchors"]==[0],
        "ambiguous_event_correction":d["segmentation-correction-competing-actors"]["answer"] is None,
    }
    assert all(checks.values()),checks
    (ROOT/"segmentation_invariants_v55.json").write_text(json.dumps(checks,indent=2))
def check_dependency_invariants(rows):
    d={r["family"]:r for r in rows if r["family"].startswith("dependency-")}
    f={name:s for name,s,q,a,g in json.loads((ROOT/"dependency_cases_v41.json").read_text())}
    chain=d["dependency-location-chain"];late=d["dependency-location-late-conflict"];dup=d["dependency-location-duplicate"]
    checks={
       "path_support_all_sources":{p["source"] for p in chain["dependency_trace"][-1]["support_spans"]}=={0,2,4,5},
       "source_spans_exact":all(f[k][p["source"]][p["start"]:p["end"]]==p["text"] for k in f for p in d["dependency-"+k]["dependency_trace"][-1]["support_spans"]),
       "late_conflict_revokes":late["trace"][-2]["values"]==["neris"] and late["trace"][-1]["roots"]==0,
       "historical_view":d["dependency-location-history"]["answer"]=="Neris",
       "duplicate_no_root_change":dup["trace"][-1]["local_roots"]==dup["trace"][-2]["local_roots"],
       "selector_requires_identity":d["dependency-selector-ambiguity"]["answer"] is None and d["dependency-selector-unknown-type"]["answer"] is None,
       "role_scope_preserved":d["dependency-location-scope"]["answer"]=="Neris" and d["dependency-location-cross-scope"]["answer"] is None,
       "type_conflict_veto":d["dependency-type-late"]["answer"] is None,
       "cycle_veto":d["dependency-location-cycle"]["answer"] is None,
       "nontransitive_membership":d["dependency-member-no-transitivity"]["answer"]=="Cedar Club",
       "inverse_negative_veto":d["dependency-inverse-negative"]["answer"] is None,
       "same_record_path_spans":len(d["dependency-same-record"]["dependency_trace"][-1]["support_spans"])==3,
    }
    assert all(checks.values()),checks
    (ROOT/"dependency_invariants_v55.json").write_text(json.dumps(checks,indent=2))
def check_discovery_invariants(rows):
    d={r["family"]:r for r in rows if r["family"].startswith("discovery-")}
    dup=d["discovery-duplicate"]
    checks={
      "controlled_exact_and_abstention":all(r["correct"] for r in d.values()),
      "duplicate_root_stable":dup["trace"][-1]["local_roots"]==dup["trace"][-2]["local_roots"],
      "conflict_revokes":d["discovery-conflicting-actor"]["trace"][-1]["roots"]==0,
      "historical_horizon":d["discovery-historical"]["evidence_horizon"]==1,
      "explicit_scope":d["discovery-quote"]["answer"]=="Mara Vale" and d["discovery-quote-leak"]["answer"] is None,
      "elliptical_alternative":d["discovery-alternative-account"]["answer"] is None,
      "agentless_no_invention":d["discovery-agentless-no-agent"]["answer"] is None,
    }
    (ROOT/"discovery_invariants_v55.json").write_text(json.dumps(checks,indent=2))
    assert all(checks.values()),checks
def check_abstraction_invariants(rows):
    d={r["family"]:r for r in rows if r["family"].startswith("abstraction-")}
    fixture={f:s for f,s,q,a,g in json.loads((ROOT/"abstraction_cases_v43.json").read_text())}
    def exact(r):
        s=fixture[r["family"][12:]]
        for h in r.get("abstraction_trace",[]):
            for p in ([h["proof"]] if h["proof"] else [])+h["dependencies"]:
                if s[p["source"]][p["start"]:p["end"]]!=p["value"]:return False
        return True
    root=d["abstraction-nested-property"];conf=d["abstraction-nested-conflict"];dup=d["abstraction-nested-duplicate"]
    checks=dict(all_controlled=all(r["correct"] for r in d.values()),recursive_dependency_chain=root["anchors"]==[0,1] and len(root["abstraction_trace"][-1]["dependencies"])==2,
      exact_original_offsets=all(exact(r) for r in d.values()),
      late_conflict_revocation=conf["trace"][-2]["roots"]==1 and conf["trace"][-1]["roots"]==0 and not conf["trace"][-1]["parent_roots"],
      duplicate_root_stability=dup["trace"][-2]["local_roots"]==dup["trace"][-1]["local_roots"],
      historical_horizon=d["abstraction-nested-historical"]["evidence_horizon"]==3,
      no_cross_scope=d["abstraction-nested-cross-scope"]["answer"] is None,
      typed_question_guard=d["abstraction-typed-inverse-mismatch"]["answer"] is None,
      role_prefix_guard=d["abstraction-relational-prefix"]["answer"] is None)
    (ROOT/"abstraction_invariants_v55.json").write_text(json.dumps(checks,indent=2))
    assert all(checks.values()),checks
def check_induction_invariants(rows,model):
    d={r["family"][10:]:r for r in rows if r["family"].startswith("induction-")}
    fixtures={f:(s,q,a) for f,s,q,a,g in json.loads((ROOT/"induction_cases_v44.json").read_text())}
    training=json.loads((ROOT/"training_v44.json").read_text())+json.loads((ROOT/"synthetic_training_v44.json").read_text())
    records={x["id"]:x for x in training}
    rules=model["rules"];byid={x["id"]:x for x in rules}
    def exact(r):
        s=fixtures[r["family"][10:]][0]
        for h in r.get("induction_trace",[]):
            p=h["proof"]
            if p and (s[p["source"]][p["start"]:p["end"]]!=p["value"] or h["rule"] not in byid):return False
        return True
    families=("underwriting","designation","inauguration","custody","capacity","origin")
    checks=dict(
      all_controlled=all(r["correct"] for r in d.values()),
      multi_example_support=all(x["anchors"]>=2 and x["answers"]>=2 and len(set(x["evidence"]))>=2 and all(i in records for i in x["evidence"]) for x in rules),
      masked_answer=all(x["q"].count("<X>")==1 and x["s"].count("<X>")==1 and x["s"].count("<A>")==1 for x in rules),
      negative_training_quarantine=any("synthetic-negative-quarantine" in q["negative_ids"] for q in model["quarantine"]),
      human_rules=any(all(not i.startswith("synthetic-") for i in x["evidence"]) for x in rules),
      learned_transfer=all(d[f+"-transfer"].get("induction_trace") for f in families),
      exact_offsets=all(exact(r) for r in d.values()),
      late_revocation=all(d[f+"-conflict"]["trace"][-2]["roots"]==1 and d[f+"-conflict"]["trace"][-1]["roots"]==0 and not d[f+"-conflict"]["trace"][-1]["parent_roots"] for f in families),
      duplicate_root_stability=all(d[f+"-duplicate"]["trace"][-2]["local_roots"]==d[f+"-duplicate"]["trace"][-1]["local_roots"] for f in families),
      historical_scope=all(d[f+"-historical"]["evidence_horizon"]==1 and d[f+"-scope"]["correct"] and d[f+"-scope-leak"]["answer"] is None for f in families),
      human_transfer=any(d[f].get("induction_trace") for f in ("human-process-transfer","human-law-transfer","human-average-transfer")))
    (ROOT/"induction_invariants_v55.json").write_text(json.dumps(checks,indent=2))
    assert all(checks.values()),checks
def check_polyphasic_invariants(rows):
    import semantic_hypotheses as h
    from dataclasses import replace
    controls={r["family"][len("polyphasic-"):]:r for r in rows if r["family"].startswith("polyphasic-")}
    fixtures={f:(ss,q,a) for f,ss,q,a,g in json.loads((ROOT/"hypothesis_cases_v45.json").read_text())}
    with zipfile.ZipFile(io.BytesIO(member(member(V46,"RHEA_Native_Polyphasic_Semantic_Hypotheses_v0.45.zip"),"RHEA_Native_Recursive_Semantic_Induction_v0.44.zip"))) as z:
        parent=json.loads(z.read("results_v44.json"))["results"]
    inherited=rows[:len(parent)]
    assert [(r["family"],r["id"]) for r in inherited]==[(r["family"],r["id"]) for r in parent]
    def exact(r):
        ss=fixtures[r["family"][len("polyphasic-"):]][0]
        return all(x["proof"] is None or ss[x["proof"]["source"]][x["proof"]["start"]:x["proof"]["end"]]==x["proof"]["value"] for x in r.get("polyphasic_trace",[]))
    ss,q,_=fixtures["object-gap"]
    scope,q2,_,parts=h.bounds(ss,q)
    pool,_=h.generate(parts,ss,scope,q2)
    one,_,_=h.investigate(parts,ss,scope,q2,pool,h.plans(q2))
    two,_,_=h.investigate(parts,ss,scope,q2,[replace(x,rank_score=-x.rank_score) for x in reversed(pool)],h.plans(q2))
    no,_,_=h.investigate(parts,ss,scope,q2,[x for x in pool if x.value!="a copper stylus"],h.plans(q2))
    c=controls
    checks=dict(
        controlled_exact_and_abstention=all(r["correct"] for r in c.values()),
        inherited_correctness_preserved=all(not p["correct"] or r["correct"] for p,r in zip(parent,inherited)),
        no_inherited_unsupported=all(r["expected"] is not None or r["answer"] is None for r in inherited),
        exact_proof_offsets=all(exact(r) for r in c.values()),
        bounded_candidate_offsets=all(ss[x.source][x.start:x.end]==x.value for x in pool) and len(pool)<=h.CAP,
        score_not_authority=one is not None and one==two,
        candidate_gate_required=no is None,
        late_revocation=all(c[f]["trace"][-2]["roots"]==1 and c[f]["trace"][-1]["roots"]==0 and not c[f]["trace"][-1]["parent_roots"] for f in ("object-gap-conflict","object-gap-negative","quantity-conflict","unresolved-alternative")),
        duplicate_roots=c["object-gap-duplicate"]["trace"][-1]["local_roots"]==c["object-gap-duplicate"]["trace"][-2]["local_roots"],
        history_scope=c["object-gap-historical"]["evidence_horizon"]==1 and c["object-gap-scope"]["correct"] and c["object-gap-scope-leak"]["answer"] is None,
        temporal_constraints=c["year-interval"]["answer"] is None and all(r["answer"] is None for r in inherited if r["family"] in ("decomposition-before","decomposition-date-order-conflict")),
        typed_role_guard=c["typed-subject-mismatch"]["answer"] is None and c["quantity-unit-swap"]["answer"] is None and c["object-gap-role-swap"]["answer"] is None
    )
    (ROOT/"polyphasic_invariants_v55.json").write_text(json.dumps(checks,indent=2))
    assert all(checks.values()),checks
def check_investigation(rows,ledger):
    d={r["family"].removeprefix("investigation-"):r for r in rows if r["family"].startswith("investigation-")}
    fixtures={f:ss for f,ss,q,a,g in json.loads((ROOT/"investigation_cases_v46.json").read_text())}
    with zipfile.ZipFile(io.BytesIO(member(V46,"RHEA_Native_Polyphasic_Semantic_Hypotheses_v0.45.zip"))) as z:
        prior=json.loads(z.read("results_v45.json"))["results"]
        cand={c["id"]:c for c in json.loads(z.read("candidate_diagnostics_v45.json"))}
    index={(r["family"],r["id"]):r for r in rows}
    dev=[c for c in ledger if c["version"]==45]
    checks=dict(
        controls=len(d)==len(fixtures) and all(r["correct"] for r in d.values()),
        exact_offsets=all(fixtures[f][p["source"]][p["start"]:p["end"]]==p["value"] for f,r in d.items() for step in r.get("investigation_trace",[]) for p in step["dependencies"]+[step["proof"]] if p),
        chain=d["chain"].get("anchors")==[0] and d["chain"]["citation"]==1,
        recursive_depth=[n["depth"] for n in d["chain"]["investigation_trace"][-1]["graph"]]==[1,0],
        conflict_revocation=all(d[f]["trace"][-2]["roots"]==1 and not d[f]["trace"][-1]["parent_roots"] and d[f]["trace"][-1]["roots"]==0 for f in ("fork","late","negation","event-conflict","cause-conflict")),
        history_and_scope=d["past"]["answer"]=="Dover" and d["cross"]["answer"] is None and d["nested"]["answer"]=="Dover",
        duplicate=d["event-duplicate"]["trace"][-1]["local_roots"]==d["event-duplicate"]["trace"][-2]["local_roots"],
        inherited=all(not r["correct"] or index[r["family"],r["id"]]["correct"] for r in prior),
        prior_pool_reproduced=len(dev)==120 and all(c["pool_digest"]==cand[c["id"]]["pool_digest"] and c["rank"]==cand[c["id"]]["rank"] for c in dev),
        misses_accounted=sum(c["rank"] is not None and c["baseline"] is None for c in dev)==50,
        no_runtime_errors=not any(r["reason"].startswith("runtime failure") for r in rows))
    (ROOT/"investigation_invariants_v55.json").write_text(json.dumps(checks,indent=2))
    assert all(checks.values()),checks
def check_transform(rows):
    import semantic_transformation as T
    old=json.loads(member(V46,'results_v46.json'))['results']
    index={(r['family'],r['id']):r for r in rows}
    fixtures=json.loads((ROOT/'transformation_cases_v47.json').read_text())
    d={r['family'][10:]:r for r in rows if r['family'].startswith('transform-')}
    frames=[(w,ss[w['source']]) for f,ss,*_ in fixtures for w in d[f].get('transformation',{}).get('frames',[])]
    w=copy.deepcopy(frames[0][0]);w['roles']['agent']='Changed'
    try:T.restore(w);reject=False
    except ValueError:reject=True
    checks=dict(
        controls=len(d)==len(fixtures) and all(r['correct'] for r in d.values()),
        no_errors=all(not r['reason'].startswith('runtime failure') for r in rows),
        retained=all(not r['correct'] or index[r['family'],r['id']]['correct'] for r in old),
        exact=all(s[i:j]==w['roles'][role] for w,s in frames for role,(i,j) in w['spans'].items()),
        reversible=bool(frames) and all(T.restore(w)==s for w,s in frames),
        tamper=reject,
        recursive=any(len(w['path'])==4 for w,s in frames),
        conflict=all(d[f]['trace'][0]['roots']==1 and d[f]['trace'][-1]['roots']==0 and not d[f]['trace'][-1]['parent_roots'] for f in ['late','denial','correction','competing','dispute']),
        duplicate=all(x['local_roots']==d['duplicate']['trace'][0]['local_roots'] for x in d['duplicate']['trace']),
        nested=d['nested']['answer']=='1998' and d['scope-conflict']['citation']==1 and d['leak']['answer'] is None,
        historical=len(d['past']['trace'])==1 and d['past']['answer']=='1998')
    (ROOT/'transformation_invariants_v55.json').write_text(json.dumps(checks,indent=2))
    assert all(checks.values()),checks

def check_compiler(rows):
    import semantic_generalization as T
    old=json.loads(member(V47,'results_v47.json'))['results']
    index={(r['family'],r['id']):r for r in rows}
    fixtures=json.loads((ROOT/'compiler_cases_v48.json').read_text())
    d={r['family'][9:]:r for r in rows if r['family'].startswith('compiler-')}
    frames=[(w,ss[w['source']]) for f,ss,*_ in fixtures for w in d[f].get('compiler_trace',{}).get('witnesses',[])]
    w=copy.deepcopy(frames[0][0]);w['pieces'][1]='Changed'
    try:T.restore(w);reject=False
    except ValueError:reject=True
    old_neg=[r for r in old if r['expected'] is None]
    checks=dict(
        controls=len(d)==len(fixtures) and all(r['correct'] for r in d.values()),
        inherited_correct_retained=all(not r['correct'] or index[r['family'],r['id']]['correct'] for r in old),
        inherited_unsupported=all(index[r['family'],r['id']]['answer'] is None for r in old_neg),
        exact=bool(frames) and all(s[w['start']:w['end']]==w['value'] for w,s in frames),
        reversible=all(T.restore(w)==s for w,s in frames),
        tamper=reject,
        revocation=all(d[f]['trace'][0]['roots']==1 and d[f]['trace'][-1]['roots']==0 and not d[f]['trace'][-1]['parent_roots'] for f in ['count-conflict','count-denial-late','count-correction']),
        duplicate=all(x['local_roots']==d['count-repeat']['trace'][0]['local_roots'] for x in d['count-repeat']['trace']),
        nested=d['count-nested']['answer']=='17' and d['count-leak']['answer'] is None and d['count-other-scope']['citation']==1,
        historical=len(d['count-past']['trace'])==1 and d['count-past']['answer']=='17',
        no_errors=all(not r['reason'].startswith('runtime failure') for r in rows))
    (ROOT/'compiler_invariants_v55.json').write_text(json.dumps(checks,indent=2))
    assert all(checks.values()),checks

def check_evidence(rows,ledger):
    import contextual_evidence as T
    old=json.loads(member(V48,'results_v48.json'))['results']
    index={(r['family'],r['id']):r for r in rows}
    fixtures=json.loads((ROOT/'evidence_cases_v49.json').read_text())
    d={r['family'][9:]:r for r in rows if r['family'].startswith('evidence-') and r['family']!='evidence-prompt'}
    frames=[(w,ss[w['source']]) for f,ss,*_ in fixtures for w in d[f].get('evidence_trace',{}).get('witnesses',[])]
    w=copy.deepcopy(frames[0][0]);w['owner']=['forged']
    try:T.restore(w);reject_owner=False
    except ValueError:reject_owner=True
    w=copy.deepcopy(frames[0][0]);w['value']='forged'
    try:T.restore(w);reject_value=False
    except ValueError:reject_value=True
    # Verify literal visibility independently of proposition authority.
    ss=['Iris said “Nora wrote ‘The budget of Arden is $99 billion.’”','The book mentions “Birch Archive”.']
    pool,graphs,total=T.enumerate_candidates(ss,'What is the budget of Arden?',cap=None)
    v=next(z for z in pool if z['value']=='$99 billion')
    visible=next(z for z in pool if z['value']=='Birch Archive')
    scope_edges=[q['owner'] for q in v['quote_ownership']]
    dev=[c for c in ledger if c['version']==48 and c['answerable']]
    controls=[r for r in rows if r['family']=='evidence-prompt']
    checks=dict(
        controls=len(d)==len(fixtures) and all(r['correct'] for r in d.values()),
        prompt_controls=len(controls)==4 and all(r['correct'] for r in controls),
        inherited_correct_retained=all(not r['correct'] or index[r['family'],r['id']]['correct'] for r in old),
        inherited_unsupported=all(index[r['family'],r['id']]['answer'] is None for r in old if r['expected'] is None),
        recovery=len(dev)==60 and sum(c['rank'] is not None for c in dev)==53 and all(c['visibility_rank'] is not None for c in dev),
        exact=bool(frames) and all(s[w['start']:w['end']]==w['value'] for w,s in frames),
        reversible=all(T.restore(w)==s for w,s in frames),
        rejected_owner=reject_owner,rejected_value=reject_value,
        quoted_visibility=v['visibility_only'] and scope_edges==[('iris',),('iris','nora')] and v['claim_regions'][0]['owner']==('iris','nora'),
        opaque_visibility=visible['visibility_only'] and visible['quote_ownership'][0]['kind']=='opaque' and not visible['claim_regions'],
        revocation=all(d[f]['trace'][0]['roots']==1 and d[f]['trace'][-1]['roots']==0 and not d[f]['trace'][-1]['parent_roots'] for f in ('late-opaque','label-veto')),
        duplicate=all(x['local_roots']==d['duplicate']['trace'][0]['local_roots'] for x in d['duplicate']['trace']) and all(x['local_roots']==d['label-copy']['trace'][0]['local_roots'] for x in d['label-copy']['trace']),
        nested=d['nested']['answer']=='$37.6 billion' and d['nested-leak']['answer'] is None and d['split-speaker']['answer']=='$99 billion' and d['split']['answer']=='$37.6 billion',
        historical=len(d['past']['trace'])==1 and d['past']['answer']=='$37.6 billion',
        qualifiers=d['approx']['answer']=='approximately $37.6 billion' and d['range']['answer']=='$37.6 billion to $42 billion' and d['tense']['answer'] is None,
        no_errors=all(not r['reason'].startswith('runtime failure') for r in rows))
    (ROOT/'evidence_invariants_v55.json').write_text(json.dumps(checks,indent=2))
    assert all(checks.values()),checks

def check_relational(rows,ledger,model):
    import relational_induction as R
    old=json.loads(member(V49,"results_v49.json"))["results"]
    index={(r["family"],r["id"]):r for r in rows}
    fixtures=json.loads((ROOT/"relational_cases_v50.json").read_text())
    d={r["family"][11:]:r for r in rows if r["family"].startswith("relational-")}
    frames=[(w,ss[w["source"]]) for f,ss,*_ in fixtures for w in d[f].get("relational_trace",{}).get("witnesses",[])]
    reject=False
    if frames:
        w=copy.deepcopy(frames[0][0]);w["value"]="forged"
        try:R.restore(w)
        except ValueError:reject=True
    checks=dict(controls=len(d)==len(fixtures) and all(r["correct"] for r in d.values()),
        old_correct_retained=all(not r["correct"] or index[r["family"],r["id"]]["correct"] for r in old),
        old_unsupported=all(index[r["family"],r["id"]]["answer"] is None for r in old if r["expected"] is None),
        exact=bool(frames) and all(s[w["start"]:w["end"]]==w["value"] for w,s in frames),
        reversible=bool(frames) and all(R.restore(w)==s for w,s in frames),
        tamper=reject,diverse=bool(model["relational_rules"]) and all(r["distinct_anchors"]>=3 and len(r["supports"])>=3 for r in model["relational_rules"]),
        no_quarantined_rules=not ({r["id"] for r in model["relational_rules"]}&{r["id"] for r in model["relational_quarantine"]}),
        transferred=any(r["answer"] is not None and r.get("reason")=="induced relational proof" for r in d.values()),
        inherited_visibility=all(c["relational_visibility_rank"] is not None for c in ledger if c["version"]<50 and c["answerable"]),
        no_runtime_errors=all(not r["reason"].startswith("runtime failure") for r in rows))
    joins=[(w,ss[w["source"]]) for f,ss,*_ in fixtures for step in d[f].get("composition_trace",{}).get("history",[]) if step["selected"] for w in (step["selected"]["antecedent"],step["selected"]["terminal"])]
    checks.update(join_learned=model["relational_learning"]["join"]["admitted"],
        join_anchors=d["join-transfer"].get("anchors")==[0] and d["join-transfer"]["citation"]==1,
        join_reconstruction=bool(joins) and all(R.restore(w)==s for w,s in joins),
        join_revocation=all(d[f]["trace"][-2]["roots"]==1 and d[f]["trace"][-1]["roots"]==0 and not d[f]["trace"][-1]["parent_roots"] for f in ("join-ambiguous","join-late-denial")),
        join_historical=d["join-historical"]["answer"]=="Quinn Lake" and len(d["join-historical"]["trace"])==2,
        duplicate=d["apposition-duplicate"]["trace"][0]["local_roots"]==d["apposition-duplicate"]["trace"][1]["local_roots"],
        apposition_revocation=d["apposition-veto"]["trace"][0]["roots"]==1 and d["apposition-veto"]["trace"][-1]["roots"]==0 and not d["apposition-veto"]["trace"][-1]["parent_roots"])
    (ROOT/"relational_invariants_v55.json").write_text(json.dumps(checks,indent=2))
    print("RELATIONAL CHECKS",checks,flush=True)
def check_clause(rows,ledger,model):
    import clause_anchoring as C
    old=json.loads(member(V50,"results_v50.json"))["results"]
    index={(r["family"],r["id"]):r for r in rows}
    fixtures=json.loads((ROOT/"clause_cases_v51.json").read_text())
    d={r["family"][7:]:r for r in rows if r["family"].startswith("clause-")}
    frames=[(w,ss[w["source"]]) for f,ss,*_ in fixtures for w in d[f].get("clause_trace",{}).get("witnesses",[])]
    def tamper(field,value):
        if not frames:return False
        w=copy.deepcopy(frames[0][0]);w[field]=value
        try:C.restore(w)
        except ValueError:return True
        return False
    checks=dict(controls=len(d)==len(fixtures) and all(r["correct"] for r in d.values()),
      inherited_correct=all(not r["correct"] or index[r["family"],r["id"]]["correct"] for r in old),
      inherited_unsupported=all(index[r["family"],r["id"]]["answer"] is None for r in old if r["expected"] is None),
      exact=bool(frames) and all(s[w["start"]:w["end"]]==w["value"] for w,s in frames),
      reversible=bool(frames) and all(C.restore(w)==s for w,s in frames),
      tampered_value=tamper("value","forged"),tampered_scope=tamper("owner",["forged"]),
      learned_diversity=all(r["distinct_anchors"]>=3 and len(r["supports"])>=3 for r in model["clause_rules"]),
      embedded=all(d[f"embedded-{i}"]["correct"] for i in range(3)),
      role_and_direction=all(d[f"embedded-goal-{i}"]["answer"] is None and d[f"embedded-swap-{i}"]["answer"] is None for i in range(3)),
      nested=all(d[f"nested-{i}"]["correct"] and d[f"nested-leak-{i}"]["answer"] is None for i in range(3)),
      historical=all(d[f"embedded-history-{i}"]["correct"] and len(d[f"embedded-history-{i}"]["trace"])==1 for i in range(3)),
      revocation=all(d[f"embedded-conflict-{i}"]["answer"] is None and d[f"embedded-conflict-{i}"]["trace"][-1]["roots"]==0 for i in range(3)),
      literal_visibility=all(c["relational_visibility_rank"] is not None for c in ledger if c["version"]<=50 and c["answerable"]),
      no_runtime_errors=all(not r["reason"].startswith("runtime failure") for r in rows))
    (ROOT/"clause_invariants_v55.json").write_text(json.dumps(checks,indent=2))
    print("CLAUSE CHECKS",checks,flush=True)
def check_operator(rows,ledger,model):
    import operator_induction as O
    index={(r["family"],r["id"]):r for r in rows}
    old=json.loads(member(V51,"results_v51.json"))["results"]
    fixtures=json.loads((ROOT/"operator_cases_v52.json").read_text())
    d={r["family"][9:]:r for r in rows if r["family"].startswith("operator-")}
    ws=[(w,ss[w["source"]]) for f,ss,*_ in fixtures for w in d[f].get("operator_trace",{}).get("witnesses",[])]
    def tamper(field,value):
        if not ws:return False
        w=copy.deepcopy(ws[0][0]);w[field]=value
        try:O.restore(w)
        except (ValueError,KeyError):return True
        return False
    checks=dict(controls=len(d)==len(fixtures) and all(r["correct"] for r in d.values()),
        inherited_correct=all(not r["correct"] or index[r["family"],r["id"]]["correct"] for r in old),
        inherited_unsupported=all(index[r["family"],r["id"]]["answer"] is None for r in old if r["expected"] is None),
        exact=bool(ws) and all(s[w["start"]:w["end"]]==w["value"] for w,s in ws),
        reconstruct=bool(ws) and all(O.restore(w)==s for w,s in ws),
        tamper_value=tamper("value","forged"),tamper_scope=tamper("owner",["forged"]),
        diversity=bool(model["operator_rules"]) and all(r["distinct_subjects"]>=3 and (r["schema"]=="superlative" or r["distinct_predicates"]>=3) for r in model["operator_rules"]),
        scope=all(d[f"money-quote-{i}"]["correct"] and d[f"money-nested-{i}"]["correct"] and d[f"money-no-leak-{i}"]["answer"] is None and d[f"money-nested-no-leak-{i}"]["answer"] is None for i in range(3)),
        revocation=all(d[f"money-conflict-{i}"]["answer"] is None and d[f"money-conflict-{i}"]["trace"][-1]["roots"]==0 for i in range(3)),
        historical=all(d[f"money-past-{i}"]["correct"] and len(d[f"money-past-{i}"]["trace"])==1 for i in range(3)),
        no_runtime_errors=all(not r["reason"].startswith("runtime failure") for r in rows))
    (ROOT/"operator_invariants_v55.json").write_text(json.dumps(checks,indent=2))
    print("OPERATOR CHECKS",checks,flush=True)
def check_normalization(rows,ledger,model):
    import semantic_normalization as N
    index={(r["family"],r["id"]):r for r in rows}
    old=json.loads(member(V52,"results_v52.json"))["results"]
    fixtures=json.loads((ROOT/"normalization_cases_v53.json").read_text())
    d={r["family"][14:]:r for r in rows if r["family"].startswith("normalization-")}
    ws=[(w,ss) for f,ss,*_ in fixtures for w in d[f].get("normalization_trace",{}).get("witnesses",[])]
    def tamper(field,value,anchor_only=False):
        cand=[(w,s) for w,s in ws if not anchor_only or w.get("anchor")]
        if not cand:return False
        w,ss=cand[0];z=copy.deepcopy(w);z[field]=value
        try:N.restore(z,ss)
        except (ValueError,KeyError,TypeError):return True
        return False
    checks=dict(controls=len(d)==len(fixtures) and all(r["correct"] for r in d.values()),
      inherited_correct=all(not r["correct"] or index[r["family"],r["id"]]["correct"] for r in old),
      inherited_unsupported=all(index[r["family"],r["id"]]["answer"] is None for r in old if r["expected"] is None),
      exact=bool(ws) and all(s[w["source"]][w["start"]:w["end"]]==w["value"] for w,s in ws),
      reconstruct=bool(ws) and all(N.restore(w,s)==s[w["source"]] for w,s in ws),
      tamper_value=tamper("value","forged"),tamper_scope=tamper("owner",["forged"]),tamper_query=tamper("question","What is forged?"),tamper_antecedent=tamper("anchor",{"source":99},True),
      diversity=bool(model["normalization_rules"]) and all(r["subjects"]>=3 and (r["key"][3]!="lexical" or r["natural_support"]>=3) for r in model["normalization_rules"]),
      scope=all(d[f"pronoun-quote-{i}"]["correct"] and d[f"pronoun-leak-{i}"]["answer"] is None and d[f"pronoun-scope-{i}"]["answer"] is None and d[f"acronym-leak-{i}"]["answer"] is None for i in range(3)),
      revocation=all(d[f"pronoun-conflict-{i}"]["answer"] is None and d[f"acronym-conflict-{i}"]["answer"] is None for i in range(3)),
      historical=all(d[f"pronoun-history-{i}"]["correct"] and d[f"acronym-history-{i}"]["correct"] for i in range(3)),
      modality=all(d[f"when-modality-{i}"]["answer"] is None for i in range(3)),
      no_runtime_errors=all(not r["reason"].startswith("runtime failure") for r in rows))
    (ROOT/"normalization_invariants_v55.json").write_text(json.dumps(checks,indent=2))
    print("NORMALIZATION CHECKS",checks,flush=True)
def check_alignment(rows,diagnostics,model):
    import temporal_alignment as T
    rs=[r for r in rows if r['family'].startswith('alignment-')]
    controls={f:(ss,q,a,g) for f,ss,q,a,g in json.loads((ROOT/'temporal_alignment_cases_v54.json').read_text())}
    proof_rows=[r for r in rs if r.get('reason')=='temporal role alignment proof']
    restored=tampered=scope_rejected=0
    for r in proof_rows:
        ss,q,a,g=controls[r['id']];w=r['temporal_alignment_trace']['history'][-1]['selected']
        assert T.restore(w,ss,q)==ss[w['source']];restored+=1
        z=copy.deepcopy(w);z['frame']['predicate']['text']='substituted'
        try:T.restore(z,ss,q)
        except ValueError:tampered+=1
        z=copy.deepcopy(w);z['owner']=('alternate',)
        try:T.restore(z,ss,q)
        except ValueError:scope_rejected+=1
    checks=dict(controls=bool(rs) and all(r['correct'] for r in rs),proofs=bool(proof_rows),restore=restored==len(proof_rows),tamper_predicate=tampered==len(proof_rows),tamper_owner=scope_rejected==len(proof_rows),role_swaps=all(r['answer'] is None for r in rs if 'actor-swap' in r['id'] or 'wrong-patient' in r['id']),owner=all(r['answer'] is None for r in rs if 'opaque-owner' in r['id'] or 'nested-owner' in r['id']),contradiction=all(r['answer'] is None for r in rs if 'disagreement' in r['id'] or 'late-conflict' in r['id'] or 'late-negation' in r['id']),historical=all(r['correct'] for r in rs if 'historical' in r['id']),diversity=all(r['distinct_predicates']>=3 for r in model['temporal_alignment_rules']),budget=not any(d['alignment_overflow'] for d in diagnostics))
    (ROOT/'alignment_invariants_v55.json').write_text(json.dumps(checks,indent=2));print('ALIGNMENT CHECKS',checks);assert all(checks.values()),checks

def check_ownership(rows,diagnostics,model):
    import clause_event_ownership as M
    rs=[r for r in rows if r['family'].startswith('ownership-')]
    controls={f:(ss,q,a,g) for f,ss,q,a,g in json.loads((ROOT/'ownership_cases_v55.json').read_text())}
    proof_rows=[r for r in rs if r.get('reason')=='clause-local event ownership proof']
    restored=tampered=scope_rejected=borrow_rejected=borrow_count=span_ok=0
    for r in proof_rows:
        ss,q,a,g=controls[r['id']];w=r['clause_ownership_trace']['history'][-1]['selected']
        assert M.restore(w,ss,q)==ss[w['source']];restored+=1
        n=w['node'];f=n['frame'];span_ok+=n['start']<=f['predicate']['start']<f['predicate']['end']<=n['end'] and n['start']<=f['date']['start']<f['date']['end']<=n['end'] and ss[w['source']][w['start']:w['end']]==w['value']
        z=copy.deepcopy(w);z['node']['frame']['date']['text']='9999'
        try:M.restore(z,ss,q)
        except ValueError:tampered+=1
        z=copy.deepcopy(w);z['owner']=('alternate',)
        try:M.restore(z,ss,q)
        except ValueError:scope_rejected+=1
        if n['borrowed']:
            borrow_count+=1;z=copy.deepcopy(w);z['node']['borrowed']=[(0,2,'forged')]
            try:M.restore(z,ss,q)
            except ValueError:borrow_rejected+=1
    checks=dict(controls=len(rs)==len(controls) and all(r['correct'] for r in rs),proofs=bool(proof_rows),restore=restored==len(proof_rows),role_date_span=span_ok==len(proof_rows),tamper_date=tampered==len(proof_rows),tamper_owner=scope_rejected==len(proof_rows),tamper_borrow=borrow_count>0 and borrow_rejected==borrow_count,role_swaps=all(r['answer'] is None for r in rs if 'swapped-' in r['id'] or 'wrong-patient' in r['id'] or 'wrong-actor' in r['id']),ownership=all(r['correct'] for r in rs if 'owned' in r['id'] or 'nested-' in r['id'] or 'quoted-leak' in r['id']),local_guards=all(r['correct'] for r in rs if 'guard' in r['id'] or 'modal-' in r['id'] or 'neg-' in r['id'] or 'negation' in r['id']),contradiction=all(r['answer'] is None for r in rs if 'conflict' in r['id'] or 'related-neg' in r['id']),historical=all(r['correct'] for r in rs if 'historical' in r['id']),duplicates=all(r['correct'] for r in rs if 'duplicate' in r['id'] or 'repeat' in r['id']),depth=all(r['correct'] for r in rs if 'triple' in r['id']),diversity=all(r['distinct_predicates']>=3 for r in model['clause_event_ownership_rules']),budget=not any(d['ownership_overflow'] for d in diagnostics))
    (ROOT/'ownership_invariants_v55.json').write_text(json.dumps(checks,indent=2));print('OWNERSHIP CHECKS',checks);assert all(checks.values()),checks

def verify_receipts():
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from segmented_substrate import canonical
    from cryptography.exceptions import InvalidTag
    crypto=RHEACryptoMethod();crypto._root=(ROOT/"RHEA_v55_Receipt_Key.bin").read_bytes()
    model=json.loads((ROOT/"induced_rules_v55.json").read_text())
    assert crypto.open((ROOT/"induced_model_v55.bin").read_bytes(),context="v55/model",purpose="semantic-model")==canonical(model)
    candidate_rows=json.loads((ROOT/"candidate_diagnostics_v55.json").read_text())
    candidate_packets=json.loads((ROOT/"candidate_receipts_v55.json").read_text())
    assert len(candidate_rows)==len(candidate_packets)
    for i,(c,p) in enumerate(zip(candidate_rows,candidate_packets)):
        assert crypto.open(bytes.fromhex(p),context=f"v55/candidates/{i}",purpose="semantic-candidates")==canonical(c)
    rows=json.loads((ROOT/"results_v55.json").read_text())["results"]
    receipts=json.loads((ROOT/"receipts_v55.json").read_text())
    assert len(rows)==len(receipts)
    for i,(row,packet) in enumerate(zip(rows,receipts)):
        assert crypto.open(bytes.fromhex(packet),context=f"v55/{i}",purpose="semantic-audit")==canonical(row)
    tamper=bytearray(bytes.fromhex(receipts[0]));tamper[-1]^=1
    rejected=0
    for packet,context in ((bytes(tamper),"v55/0"),(bytes.fromhex(receipts[0]),"v53/1")):
        try:crypto.open(packet,context=context,purpose="semantic-audit")
        except InvalidTag:rejected+=1
        else:raise AssertionError("invalid receipt accepted")
    check_identity_invariants(rows)
    check_hypothesis_invariants(rows)
    check_segmentation_invariants(rows)
    check_dependency_invariants(rows)
    check_discovery_invariants(rows)
    check_abstraction_invariants(rows)
    check_induction_invariants(rows,model)
    check_polyphasic_invariants(rows)
    check_investigation(rows,candidate_rows)
    check_transform(rows)
    check_compiler(rows)
    check_evidence(rows,candidate_rows)
    check_relational(rows,candidate_rows,model)
    check_clause(rows,candidate_rows,model)
    check_operator(rows,candidate_rows,model)
    check_normalization(rows,candidate_rows,model)
    check_alignment(rows,candidate_rows,model)
    check_ownership(rows,candidate_rows,model)
    crypto.close()
    result=dict(receipts_replayed=len(rows),candidate_receipts_replayed=len(candidate_rows),authenticated_model=True,tamper_and_wrong_context_rejected=rejected)
    (ROOT/"receipt_verification_v55.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
if __name__=="__main__":main()
