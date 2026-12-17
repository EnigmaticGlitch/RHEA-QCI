"""Verify exact archived decisions, model bytes and final evaluation coverage.

Does not refit, rerun inference, or change inherited source files.
The authenticated receipt key is supplied separately from the research ZIP.
"""
from pathlib import Path
import hashlib,json,sys,os,contextlib,collections
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'));sys.path.insert(0,str(P.parent/'v61'));sys.path.insert(0,str(P.parent/'v58'))
import audit_v56 as A
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
FINAL=('development_final','audit_final','regression_final','legacy_final','prospective_final')
HISTORY={'development_initial':'initial','development_context':'context','audit_context':'context',
 'audit_review':'review','regression_review':'review','development_final':'final_development','audit_final':'final_development'}

def run():
    from typed_structure_v62 import canonical,load_authenticated,verify_model
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from cryptography.exceptions import InvalidTag
    crypto=RHEACryptoMethod();key=P.parent/'RHEA_v62_Receipt_Key.bin';assert key.stat().st_size==32;crypto._root=key.read_bytes()
    frozen=read(P/'freeze_v62.json');model=load_authenticated(P/'model_v62.json',crypto,frozen['model_id'])
    assert sha(P/'model_v62.json')==frozen['model_sha256']
    for n,h in (frozen['code_sha256']|frozen['ancillary_code_sha256']).items():assert sha(P/n)==h,n
    for n in ('training','negative_training','development','prospective'):
        assert sha(P/(n+'_v62.json'))==frozen[n+'_sha256'],n
    assert sha(P/'audit_controls_v62.json')==frozen['audit_sha256']
    parent={}
    for f in sorted((P.parent/'v61/runs_v61').glob('regression_*.json')):
        if '.sealed.' in f.name or '.summary.' in f.name:continue
        for r in read(f):parent[r['index']]=r
    assert len(parent)==4518
    counts={};all_records=0;primary=collections.Counter();sample=None
    for d in sorted((P/'runs_v62').iterdir()):
        if not (d/'summary.json').exists():continue
        meta=read(d/'summary.json');rows=read(d/'records.json');packets=read(d/'receipts.sealed.json')
        start,stop=meta['range'];assert len(rows)==len(packets)==stop-start==meta['records']
        source_dir=P/'development_history'/HISTORY[d.name] if d.name in HISTORY else P
        for n,h in meta['code_sha256'].items():assert sha(source_dir/n)==h,(d.name,n)
        tally=collections.Counter()
        for i,(row,packet) in enumerate(zip(rows,packets),start):
            assert row['index']==i and row['code_sha256']==meta['code_sha256'] and row['model_id']==meta['model_id']
            ctx=f'v62/{d.name}/{i}';raw=bytes.fromhex(packet)
            assert crypto.open(raw,context=ctx,purpose='semantic-audit')==canonical(row),(d.name,i)
            if sample is None:sample=(raw,ctx)
            if d.name=='regression_final':
                ar=parent[i];assert (row['parent']['answer'],row['parent']['citation'])==(ar['after_answer'],ar['after_citation'])
            a,b=row['parent'],row['methods']['typed']
            tally.update(records=1,parent_correct=int(a['correct']),selected_correct=int(b['correct']),
              new_correct=int(not a['correct'] and b['correct']),lost_correct=int(a['correct'] and not b['correct']),
              parent_unsupported=int(not row['positive'] and a['answer'] is not None),
              selected_unsupported=int(not row['positive'] and b['answer'] is not None),
              selected_wrong_positive=int(row['positive'] and b['answer'] is not None and not b['correct']),
              selected_cited_correct=int(row['positive'] and b['correct']),
              positives=int(row['positive']),negatives=int(not row['positive']),
              newly_wrong_emissions=int(b['changed'] and b['answer'] is not None and not b['correct']))
        assert tally['parent_correct']==meta['methods']['parent']['correct'] and tally['selected_correct']==meta['methods']['typed']['correct']
        counts[d.name]=dict(tally);all_records+=len(rows)
        if d.name in FINAL:primary.update(tally)
    assert set(FINAL)<=counts.keys() and counts['regression_final']['records']==4518
    assert primary['records']==5351
    # Authenticate all preserved model versions. The original pilot predates
    # the stronger structural validator; do not misrepresent retrospective fit.
    versions=[]
    for file in (P/'development_history/initial/model_v62.json',P/'development_history/context/model_v62.json',P/'model_v62.json',P/'lifecycle_model_v62.json'):
        m=read(file);packet=file.with_suffix('.sealed.bin').read_bytes()
        assert crypto.open(packet,context='v62/model/'+m['model_id'],purpose='semantic-model')==canonical(m)
        if file.parent.name!='initial':verify_model(m)
        versions.append(dict(model_id=m['model_id'],rules=len(m['payload']['rules']),artifact=str(file.relative_to(P))))
    integrity=read(P/'integrity_controller_results_v62.json');assert integrity['passed']
    assert crypto.open((P/'integrity_controller_results_v62.sealed.bin').read_bytes(),context='v62/integrity-controller',purpose='semantic-audit')==canonical(integrity)
    assert all(sha(P/n)==h for n,h in integrity['code_sha256'].items())
    assert all(c['passed'] for c in integrity['checks']) and len(integrity['controller_steps'])==5
    packet,ctx=sample;bad=bytearray(packet);bad[-1]^=1;rejections=0
    for blob,context,purpose in ((bytes(bad),ctx,'semantic-audit'),(packet,ctx+'-bad','semantic-audit'),(packet,ctx,'wrong-purpose')):
        try:crypto.open(blob,context=context,purpose=purpose)
        except InvalidTag:rejections+=1
        else:raise AssertionError('receipt authentication bypass')
    crypto.close()
    result=dict(status='verified',promotion='rejected-full-candidate-retained-as-experimental',final_decisions=dict(primary),
     final_runs=list(FINAL),all_authenticated_decision_receipts=all_records,final_authenticated_decision_receipts=primary['records'],
     development_pilot_receipts=all_records-primary['records'],authenticated_model_versions=versions,authenticated_integrity_controller_bundles=1,
     receipt_tamper_context_purpose_rejections=rejections,checks_passed=len(integrity['checks']),controller_steps_passed=len(integrity['controller_steps']),
     runs=counts,freeze_model_id=model['model_id'],freeze_code_sha256=frozen['code_sha256'])
    (P/'verification_v62.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2),file=sys.__stdout__,flush=True)

if __name__=='__main__':
    A.A.verify_receipts=run;sys.argv.append('--verify')
    with open(os.devnull,'w') as sink:
        with contextlib.redirect_stdout(sink):A.A.main()
