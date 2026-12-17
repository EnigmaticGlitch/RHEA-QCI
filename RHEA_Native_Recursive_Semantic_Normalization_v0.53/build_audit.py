from pathlib import Path
import zipfile
P=Path(__file__).resolve().parent
s=zipfile.ZipFile(P/'RHEA_Native_Recursive_Semantic_Operator_Induction_v0.52.zip').read('audit_v52.py').decode()
s=s.replace('"""v0.52 native operator induction: independent holdout & inherited audit."""','"""v0.53 scoped semantic normalization: native inheritance & independent holdout."""')
s=s.replace('V51=(ROOT/"RHEA_Native_Clause_Level_Relational_Anchoring_v0.51.zip").read_bytes()', '''V52=(ROOT/"RHEA_Native_Recursive_Semantic_Operator_Induction_v0.52.zip").read_bytes()
assert hashlib.sha256(V52).hexdigest()=="abd41d751e2e79cfe2b868dba1fa28b7dac7178d4a12e8d0dd95f8bea31520f5"
V51=member(V52,"RHEA_Native_Clause_Level_Relational_Anchoring_v0.51.zip")
assert (ROOT/"operator_induction.py").read_bytes()==member(V52,"operator_induction.py")''')
s=s.replace('from operator_induction import answer,answer_prompt','from semantic_normalization import answer,answer_prompt\n    import semantic_normalization as normalization')
s=s.replace('oldmodel=json.loads(member(V51,"induced_rules_v51.json"))','oldmodel=json.loads(member(V52,"induced_rules_v52.json"))')
a=s.index('    opbook,opstats,opquarantine=operator.fit')
b=s.index('    if "--development" not in sys.argv',a)
s=s[:a]+'''    opbook=tuple(operator.Learned(**dict(r,supports=tuple(r["supports"]))) for r in oldmodel["operator_rules"])
    operator.BOOK=opbook
    norm_examples=json.loads((ROOT/"training_v44.json").read_text())+json.loads((ROOT/"normalization_derived_v53.json").read_text())+json.loads((ROOT/"normalization_seed_v53.json").read_text())
    normbook,normstats,normquarantine,norminsufficient=normalization.fit(root,norm_examples)
    normalization.BOOK=normbook
    print("NORMALIZATION LEARNING",normstats,[(r.key,len(r.supports),r.natural_support) for r in normbook],flush=True)
    model=dict(oldmodel,normalization_rules=[asdict(r) for r in normbook],normalization_learning=normstats,normalization_quarantine=normquarantine,normalization_insufficient=norminsufficient)
'''+s[b:]
for name in ('results','runtime','induced_model','induced_rules','candidate_diagnostics','candidate_receipts','baseline','receipts','receipt_verification','preholdout_gate'):
    s=s.replace(name+'_v52.',name+'_v53.')
s=s.replace('member(V52,"induced_rules_v53.json")','member(V52,"induced_rules_v52.json")')
s=s.replace('invariants_v52.json','invariants_v53.json').replace('RHEA_v52_Receipt_Key.bin','RHEA_v53_Receipt_Key.bin').replace('"v52/','"v53/')
s=s.replace('    raw=canonical(model)\n    sealed=', '''    if "--development" not in sys.argv and "--quick" not in sys.argv:
        f53=json.loads((ROOT/"external_manifest_v53.json").read_text())
        for filename,field in (("semantic_normalization.py","engine_sha256"),("normalization_cases_v53.json","control_sha256"),("normalization_seed_v53.json","seed_sha256"),("normalization_derived_v53.json","derived_sha256"),("external_holdout_v53.json","cases_sha256")):
            assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==f53[field]
        assert hashlib.sha256(canonical(model["normalization_rules"])).hexdigest()==f53["rulebook_sha256"]
    raw=canonical(model)
    sealed=''',1)
a=s.index('    if "--quick" in sys.argv:\n        for f,ss,q,a,g');b=s.index('    for voice,pair in stress.challenge()',a)
s=s[:a]+'''    if "--quick" in sys.argv:
        for f,ss,q,a,g in json.loads((ROOT/"normalization_cases_v53.json").read_text()):
            row=trial("normalization-"+f,f,ss,q,a,g)
            prev=operator.answer(root,ss,q)
            print("CASE",f,row["correct"],repr(row["answer"]),repr(a),row["reason"],"parent",repr(prev["answer"]),flush=True)
        for z in json.loads((ROOT/"external_holdout_v52.json").read_text()):
            a=z["accepted"];ss,q=z["sentences"],z["question"]
            row=trial("dev52",z["id"],ss,q,a[0][0] if a else None,accepted=a)
            if row["answer"] is not None:print("DEV52",row["correct"],repr(row["answer"]),repr(a[:1]),q,row["reason"],flush=True)
        return {"groups":{},"results":results}
'''+s[b:]
s=s.replace('    candidate_rows=[]\n    for version in ([45,46,47,48,49,50,51] if "--development" in sys.argv else [45,46,47,48,49,50,51,52]):','''    for f,ss,q,a,g in json.loads((ROOT/"normalization_cases_v53.json").read_text()):
        prev=operator.answer(root,ss,q)
        trial("normalization-"+f,f,ss,q,a,g)
        comparisons.append(dict(id=f,family="normalization-"+f,baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    candidate_rows=[]
    for version in ([45,46,47,48,49,50,51,52] if "--development" in sys.argv else [45,46,47,48,49,50,51,52,53]):''')
s=s.replace('        if version==52:\n            # Do not expose','        if version==53:\n            # Do not expose')
s=s.replace('old_rows=json.loads(member(V51,"results_v51.json"))["results"]','old_rows=json.loads(member(V52,"results_v52.json"))["results"]',1)
s=s.replace('r["family"].startswith("operator-") and not r["correct"]','r["family"].startswith("normalization-") and not r["correct"]',1)
s=s.replace('else ROOT/"operator_induction.py"\n        assert','else ROOT/"operator_induction.py" if version==52 else ROOT/"semantic_normalization.py"\n        assert')
s=s.replace('else clause.answer)(root,ss,q)','else clause.answer if version==51 else operator.answer)(root,ss,q)')
s=s.replace('            candidate_rows.append(ledger)','''            nps,nms,_,nwork=normalization.proposals(ss,q,{tuple(r.key) for r in normbook})
            ledger.update(normalization_plans=len(nps),normalization_matches=len(nms),normalization_work=nwork,normalization_gold_match=any([w["value"],w["source"]] in a for w in nms),normalization_proof=row.get("reason")=="normalized contextual proof")
            candidate_rows.append(ledger)''',1)
s=s.replace('    check_operator(results,candidate_rows,model)','    check_operator(results,candidate_rows,model)\n    check_normalization(results,candidate_rows,model)',1)
s=s.replace('    check_operator(rows,candidate_rows,model)\n    crypto.close()','    check_operator(rows,candidate_rows,model)\n    check_normalization(rows,candidate_rows,model)\n    crypto.close()')
pos=s.index('def verify_receipts():')
s=s[:pos]+'''def check_normalization(rows,ledger,model):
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
    (ROOT/"normalization_invariants_v53.json").write_text(json.dumps(checks,indent=2))
    print("NORMALIZATION CHECKS",checks,flush=True)
'''+s[pos:]
(P/'audit_v53.py').write_text(s)
