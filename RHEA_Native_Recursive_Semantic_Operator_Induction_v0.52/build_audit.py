from pathlib import Path
import zipfile
P=Path(__file__).resolve().parent
old=zipfile.ZipFile(P/'RHEA_Native_Clause_Level_Relational_Anchoring_v0.51.zip').read('audit_v51.py').decode()
s=old
s=s.replace('"""Persistent native interpreter and v0.22 transport integration audit."""','"""v0.52 native operator induction: independent holdout & inherited audit."""')
s=s.replace('V50=(ROOT/"RHEA_Native_Recursive_Relational_Induction_v0.50.zip").read_bytes()', '''V51=(ROOT/"RHEA_Native_Clause_Level_Relational_Anchoring_v0.51.zip").read_bytes()
assert hashlib.sha256(V51).hexdigest()=="5b4106916a22a342185973463b9bdc0ecbeb008a791351c4a52c58fc5d6604ea"
V50=member(V51,"RHEA_Native_Recursive_Relational_Induction_v0.50.zip")
assert (ROOT/"clause_anchoring.py").read_bytes()==member(V51,"clause_anchoring.py")''')
s=s.replace('from clause_anchoring import answer,answer_prompt','from operator_induction import answer,answer_prompt\n    import operator_induction as operator')
start=s.index('    if "--quick" in sys.argv:\n        oldmodel')
end=s.index('    if "--development" not in sys.argv',start)
s=s[:start]+'''    oldmodel=json.loads(member(V51,"induced_rules_v51.json"))
    book=tuple(induction.Rule(**dict(r,q=tuple(r["q"]),s=tuple(r["s"]),evidence=tuple(r["evidence"]))) for r in oldmodel["rules"])
    induction.BOOK=book;learning=oldmodel["learning"]
    relbook=tuple(rel.Rule(**dict(r,key=tuple(r["key"]),supports=tuple(r["supports"]))) for r in oldmodel["relational_rules"])
    rel.BOOK=relbook
    clausebook=tuple(clause.Rule(**dict(r,key=tuple(r["key"]),supports=tuple(r["supports"]))) for r in oldmodel["clause_rules"])
    clause.BOOK=clausebook
    opbook,opstats,opquarantine=operator.fit(root,examples+json.loads((ROOT/"operator_seed_v52.json").read_text()))
    operator.BOOK=opbook
    print("OPERATOR LEARNING",opstats,[(r.schema,r.distinct_predicates,r.natural_support) for r in opbook],flush=True)
    model=dict(oldmodel,operator_rules=[asdict(r) for r in opbook],operator_learning=opstats,operator_quarantine=opquarantine)
'''+s[end:]
# Output filenames, cryptographic contexts. Preserve inherited fixture/manifest names.
for name in ('results','runtime','induced_model','induced_rules','candidate_diagnostics','candidate_receipts','baseline','receipts','receipt_verification','preholdout_gate'):
    s=s.replace(name+'_v51.',name+'_v52.')
# oldmodel read above must remain exact inherited
s=s.replace('member(V51,"induced_rules_v52.json")','member(V51,"induced_rules_v51.json")')
s=s.replace('invariants_v51.json','invariants_v52.json').replace('RHEA_v51_Receipt_Key.bin','RHEA_v52_Receipt_Key.bin').replace('"v51/','"v52/')
s=s.replace('    raw=canonical(model)\n    sealed=', '''    if "--development" not in sys.argv and "--quick" not in sys.argv:
        f52=json.loads((ROOT/"external_manifest_v52.json").read_text())
        for filename,field in (("operator_induction.py","engine_sha256"),("operator_cases_v52.json","control_sha256"),("operator_seed_v52.json","seed_sha256"),("external_holdout_v52.json","cases_sha256")):
            assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==f52[field]
        assert hashlib.sha256(canonical(model["operator_rules"])).hexdigest()==f52["rulebook_sha256"]
    raw=canonical(model)
    sealed=''',1)
# Fast development suite with comparator and v51 fresh now reused.
start=s.index('    if "--quick" in sys.argv:\n        print("RULES"')
end=s.index('    for voice,pair in stress.challenge()',start)
s=s[:start]+'''    if "--quick" in sys.argv:
        for f,ss,q,a,g in json.loads((ROOT/"operator_cases_v52.json").read_text()):
            row=trial("operator-"+f,f,ss,q,a,g)
            prev=clause.answer(root,ss,q)
            print("CASE",f,row["correct"],repr(row["answer"]),repr(a),row["reason"],"parent",repr(prev["answer"]),flush=True)
        for z in json.loads((ROOT/"external_holdout_v51.json").read_text()):
            a=z["accepted"];ss,q=z["sentences"],z["question"]
            row=trial("dev51",z["id"],ss,q,a[0][0] if a else None,accepted=a)
            if row["answer"] is not None:print("DEV51",row["correct"],repr(row["answer"]),repr(a[:1]),q,row["reason"],flush=True)
        return {"groups":{},"results":results}
'''+s[end:]
# add controls before candidate loops, gate v52 after all prior
s=s.replace('    candidate_rows=[]\n    for version in ([45,46,47,48,49,50] if "--development" in sys.argv else [45,46,47,48,49,50,51]):','''    for f,ss,q,a,g in json.loads((ROOT/"operator_cases_v52.json").read_text()):
        prev=clause.answer(root,ss,q)
        trial("operator-"+f,f,ss,q,a,g)
        comparisons.append(dict(id=f,family="operator-"+f,baseline_answer=prev["answer"],baseline_citation=prev["citation"],baseline_correct=prev["answer"]==a and (g is None or prev["citation"] in g)))
    candidate_rows=[]
    for version in ([45,46,47,48,49,50,51] if "--development" in sys.argv else [45,46,47,48,49,50,51,52]):''')
s=s.replace('        if version==51:\n            # Do not expose', '        if version==52:\n            # Do not expose')
s=s.replace('old_rows=json.loads(member(V50,"results_v50.json"))["results"]','old_rows=json.loads(member(V51,"results_v51.json"))["results"]',1)
s=s.replace('r["family"].startswith("clause-") and not r["correct"]','r["family"].startswith("operator-") and not r["correct"]',1)
s=s.replace('else ROOT/"clause_anchoring.py"\n        assert','else ROOT/"clause_anchoring.py" if version==51 else ROOT/"operator_induction.py"\n        assert')
s=s.replace('else rel.answer)(root,ss,q)','else rel.answer if version==50 else clause.answer)(root,ss,q)')
s=s.replace('            candidate_rows.append(ledger)','''            ops,oms,_,work=operator.proposals(ss,q,{r.schema for r in opbook})
            ledger.update(operator_plans=len(ops),operator_matches=len(oms),operator_work=work,operator_gold_match=any([w["value"],w["source"]] in a for w in oms),operator_proof=row.get("reason")=="recursive operator proof")
            candidate_rows.append(ledger)''',1)
# extra invariants added below
s=s.replace('    check_clause(results,candidate_rows,model)','    check_clause(results,candidate_rows,model)\n    check_operator(results,candidate_rows,model)',1)
s=s.replace('    check_clause(rows,candidate_rows,model)\n    crypto.close()', '    check_clause(rows,candidate_rows,model)\n    check_operator(rows,candidate_rows,model)\n    crypto.close()')
pos=s.index('def verify_receipts():')
s=s[:pos]+'''def check_operator(rows,ledger,model):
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
    (ROOT/"operator_invariants_v52.json").write_text(json.dumps(checks,indent=2))
    print("OPERATOR CHECKS",checks,flush=True)
'''+s[pos:]
# enforce candidate output version in original baseline comparison for v51/v52.
(P/'audit_v52.py').write_text(s)
