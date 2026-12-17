"""Separate negative-fixture recovery audit (the model remains frozen).
Uses exact frozen model/rules and native PMR. Not part of release gate.
"""
import json,sys,hashlib,time
import audit_v55 as A
from dataclasses import asdict

def run_challenge():
    import clause_event_ownership as M,temporal_alignment as T,semantic_normalization as N,operator_induction as O,clause_anchoring as C,relational_induction as R,semantic_induction as I
    from segmented_substrate import canonical
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    import pathlib
    root=pathlib.Path.cwd();p=A.ROOT;read=lambda f:json.loads((p/f).read_text());m=read('induced_rules_v55.json')
    I.BOOK=tuple(I.Rule(**dict(r,q=tuple(r['q']),s=tuple(r['s']),evidence=tuple(r['evidence']))) for r in m['rules']);R.BOOK=tuple(R.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in m['relational_rules']);C.BOOK=tuple(C.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in m['clause_rules']);O.BOOK=tuple(O.Learned(**dict(r,supports=tuple(r['supports']))) for r in m['operator_rules']);N.BOOK=tuple(N.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in m['normalization_rules']);T.BOOK=tuple(T.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in m['temporal_alignment_rules']);M.BOOK=tuple(M.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in m['clause_event_ownership_rules'])
    meta=read('negative_recovery_manifest_v55.json');assert hashlib.sha256((p/'recovered_negative_holdout_v55.json').read_bytes()).hexdigest()==meta['cases_sha256']
    crypto=RHEACryptoMethod();crypto._root=(p/'RHEA_v55_Receipt_Key.bin').read_bytes();rows=[];packets=[]
    if '--seal' in sys.argv:
        for i,e in enumerate(read('recovered_negative_holdout_v55.json')):
            ss,q,g=e['sentences'],e['question'],e['accepted'];b=T.answer(root,ss,q);t=time.perf_counter_ns();r=M.answer(root,ss,q);dt=(time.perf_counter_ns()-t)/1e6
            ok=lambda x:[x['answer'],x['citation']] in g if g else x['answer'] is None
            ps,ws,_,w=M.proposals(ss,q,{tuple(r.key) for r in M.BOOK});cw=[h for h in ws if h['compound']]
            row=dict(id=e['id'],question=q,accepted=g,baseline_answer=b['answer'],baseline_citation=b['citation'],baseline_correct=ok(b),answer=r['answer'],citation=r['citation'],correct=ok(r),reason=r['reason'],latency_ms=dt,source_compounds=w['compounds'],plans=len(ps),aligned=len(cw),gold_aligned=any([h['value'],h['source']] in g for h in cw))
            rows.append(row);packets.append(crypto.seal(canonical(row),context=f'v55/recovered-negative/{i}',purpose='semantic-audit').hex())
        (p/'negative_recovery_results_v55.json').write_text(json.dumps(rows,indent=2));(p/'negative_recovery_receipts_v55.json').write_text(json.dumps(packets))
    else:rows=read('negative_recovery_results_v55.json');packets=read('negative_recovery_receipts_v55.json')
    assert len(rows)==len(packets)==len(read('recovered_negative_holdout_v55.json'))
    for i,(r,z) in enumerate(zip(rows,packets)):assert crypto.open(bytes.fromhex(z),context=f'v55/recovered-negative/{i}',purpose='semantic-audit')==canonical(r)
    pos=[r for r in rows if r['accepted']];neg=[r for r in rows if not r['accepted']]
    out=dict(total=len(rows),answerable=len(pos),unanswerable=len(neg),correct_cited=sum(r['correct'] for r in pos),parent_cited=sum(r['baseline_correct'] for r in pos),unsupported=sum(r['answer'] is not None for r in neg),parent_unsupported=sum(r['baseline_answer'] is not None for r in neg),correct=sum(r['correct'] for r in rows),partitions=sum(bool(r['source_compounds']) for r in pos),raw_gold=sum(r['gold_aligned'] for r in pos),receipts_replayed=len(rows))
    (p/'negative_recovery_summary_v55.json').write_text(json.dumps(out,indent=2));crypto.close();print(json.dumps(out,indent=2))
A.verify_receipts=run_challenge
if '--verify' not in sys.argv:sys.argv.append('--verify')
A.main()
