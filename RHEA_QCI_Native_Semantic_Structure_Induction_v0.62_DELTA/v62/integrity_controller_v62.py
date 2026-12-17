"""Native model lifecycle, authentication and actual responder checks."""
from pathlib import Path
import sys,os,json,tempfile,copy,contextlib,hashlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'));sys.path.insert(0,str(P.parent/'v61'))
import audit_v56 as A

def run():
    from probe_v62 import configure,answer
    from typed_structure_v62 import load_authenticated,verify_model,validate_example,fit,canonical,digest,compile_hypotheses
    from model_journal_v62 import ModelJournal
    from cli_v62 import action_trace
    from level_zero_controller_v61 import LevelZeroController
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from cryptography.exceptions import InvalidTag
    from semantic_investigation import core
    crypto=RHEACryptoMethod();crypto._root=(P.parent/'RHEA_v62_Receipt_Key.bin').read_bytes()
    model=load_authenticated(P/'model_v62.json',crypto);ctx=configure();checks=[]
    def rejected(name,func):
        try:func()
        except (ValueError,InvalidTag,KeyError,IndexError,TypeError):checks.append(dict(test=name,passed=True))
        else:raise AssertionError('accepted invalid '+name)
    verify_model(model);checks.append(dict(test='authenticated-model-reload',passed=True))
    rejected('wrong-active-model-id',lambda:load_authenticated(P/'model_v62.json',crypto,expected_id='0'*64))
    packet=(P/'model_v62.sealed.bin').read_bytes();context='v62/model/'+model['model_id']
    for label,ctx0,purpose in [('context',context+'x','semantic-model'),('purpose',context,'semantic-audit')]:
        rejected('wrong-'+label,lambda ctx0=ctx0,purpose=purpose:crypto.open(packet,context=ctx0,purpose=purpose))
    corrupt=bytearray(packet);corrupt[-1]^=1
    rejected('ciphertext-tamper',lambda:crypto.open(bytes(corrupt),context=context,purpose='semantic-model'))
    wrong=RHEACryptoMethod()
    rejected('wrong-key',lambda:wrong.open(packet,context=context,purpose='semantic-model'));wrong.close()
    for label,field,value in [('rule-id','id','forged'),('source-hash','source_hashes',['forged']),('role-diversity','role_diversity',{}),('empty-supports','support_ids',[])]:
        forged=copy.deepcopy(model);forged['payload']['rules'][0][field]=value;forged['model_id']=digest(forged['payload'])
        rejected('semantic-'+label,lambda forged=forged:verify_model(forged))
    example=copy.deepcopy(model['payload']['exact_memory'][0]);example['source_roles']['actor']=example['source_roles']['time']
    rejected('invalid-overlapping-grounding',lambda:validate_example(example))
    example=copy.deepcopy(model['payload']['exact_memory'][0]);example['asserted']=False
    rejected('unlicensed-training-example',lambda:validate_example(example))
    with tempfile.TemporaryDirectory(prefix='rhea_v62_integrity_') as td:
        path=Path(td)/'model.json'
        forged=copy.deepcopy(model);forged['payload']['supervision']='forged';forged['model_id']=digest(forged['payload'])
        path.write_text(json.dumps(forged));path.with_suffix('.sealed.bin').write_bytes(packet)
        rejected('rehashed-plaintext-forgery',lambda:load_authenticated(path,crypto))
        additions=[]
        for e in model['payload']['exact_memory'][:2]:
            a=copy.deepcopy(e);a['id']='lifecycle-'+a['id'];insert=a['source_roles']['predicate'][0];text='thoroughly '
            a['source']=a['source'][:insert]+text+a['source'][insert:]
            a['source_roles']={role:[start+(len(text) if start>=insert else 0),end+(len(text) if end>insert else 0)] for role,(start,end) in a['source_roles'].items()}
            additions.append(a)
        upgraded=fit(ctx[3],model['payload']['exact_memory']+additions,core.gate,predecessor=model['model_id'],negatives=model['payload']['negative_training'])
        verify_model(upgraded);assert len(upgraded['payload']['rules'])==len(model['payload']['rules'])+1
        journal=ModelJournal(Path(td)/'journal',crypto)
        old_id=journal.install(model);new_id=journal.install(upgraded)
        h0=journal.activate(old_id,'initial accepted grammar');h1=journal.activate(new_id,'controlled grounded extension')
        assert journal.active(expected_id=new_id)['model_id']==new_id
        rejected('implicit-rollback',lambda:journal.activate(old_id,'unrequested old model'))
        h2=journal.activate(old_id,'explicit test rollback',rollback=True)
        assert canonical(journal.active(expected_id=old_id,expected_head=h2['digest']))==canonical(model)
        rejected('stale-head',lambda:journal.active(expected_head=h1['digest']))
        checks.extend([dict(test='native-grounded-model-extension',passed=True),dict(test='byte-identical-explicit-rollback',passed=True)])
        source=additions[0]['source'];query=additions[0]['question']
        first=compile_hypotheses([source],query,model,bounds=ctx[4].bounds,graph=ctx[4].graph)
        second=compile_hypotheses([source],query,upgraded,bounds=ctx[4].bounds,graph=ctx[4].graph)
        third=compile_hypotheses([source],query,journal.active(),bounds=ctx[4].bounds,graph=ctx[4].graph)
        assert first['state']=='NO_REPRESENTATION' and second['state']=='PROOF_CANDIDATE' and third==first
        checks.append(dict(test='acquire-and-rollback-new-layout',passed=True,states=[first['state'],second['state'],third['state']]))
        (P/'lifecycle_model_v62.json').write_text(json.dumps(upgraded,indent=2))
        (P/'lifecycle_model_v62.sealed.bin').write_bytes(crypto.seal(canonical(upgraded),context='v62/model/'+new_id,purpose='semantic-model'))
        transitions=journal.history()
        (P/'lifecycle_history_v62.json').write_text(json.dumps(transitions,indent=2))
        blob=bytearray((Path(td)/'journal/transition_000002.sealed').read_bytes());blob[-1]^=1
        (Path(td)/'journal/transition_000002.sealed').write_bytes(blob)
        rejected('journal-ciphertext-tamper',journal.history)
    ctrl=LevelZeroController();s='The western conservatory was officially repainted by Cobalt Cultural Board in 1964.'
    q='When was the western conservatory repainted by Cobalt Cultural Board?'
    scenarios=[('new-learned-answer',[s],q,'ANSWER'),('correction-revocation',[s,'That event is an invented example.'],q,'REVOKE'),
      ('revoked-proof-replay',[s],q,'REVOKE'),('competing-propositions',[s,s.replace('1964','1975')],q,'REQUEST_DISAMBIGUATION'),
      ('missing-evidence',['The northern depot remained quiet.'],'When was the northern depot repainted?','REQUEST_EVIDENCE')]
    steps=[]
    for label,ss,query,expected in scenarios:
        prior,out,tr=answer(ss,query,ctx,model)
        state=ctrl.step(ss,query,prior,out,action_trace(ss,query,out,tr,ctx,model))
        assert state.action==expected,(label,state.action,expected,tr)
        steps.append(dict(scenario=label,expected=expected,actual=state.action,answer=state.answer,citation=state.citation,authority=state.authority,state_digest=state.digest))
    assert ctrl.verify()
    checks.append(dict(test='controller-hash-chain',passed=True))
    result=dict(model_id=model['model_id'],checks=checks,controller_steps=steps,passed=True,
      code_sha256={n:hashlib.sha256((P/n).read_bytes()).hexdigest() for n in ('typed_structure_v62.py','model_journal_v62.py','cli_v62.py','integrity_controller_v62.py')},
      lifecycle_test_model_id=new_id,lifecycle_test_model_is_selected=False)
    (P/'integrity_controller_results_v62.json').write_text(json.dumps(result,indent=2))
    seal=crypto.seal(canonical(result),context='v62/integrity-controller',purpose='semantic-audit')
    assert crypto.open(seal,context='v62/integrity-controller',purpose='semantic-audit')==canonical(result)
    (P/'integrity_controller_results_v62.sealed.bin').write_bytes(seal);crypto.close()
    print(json.dumps(dict(checks=len(checks),controller_steps=len(steps),passed=True)),file=sys.__stdout__,flush=True)
if __name__=='__main__':
    A.A.verify_receipts=run;sys.argv.append('--verify')
    with open(os.devnull,'w') as sink:
        with contextlib.redirect_stdout(sink):A.A.main()
