"""Native encrypted model loader and bounded Level 0 JSONL responder."""
from pathlib import Path
import os,sys,json,contextlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'));sys.path.insert(0,str(P.parent/'v61'))
import audit_v56 as A

def controller_trace(trace):
    c=dict(trace['v62'])
    mapping={'COMPETING_PROPOSITIONS':'AMBIGUOUS_REFERENTS','UNRESOLVED_CONTEXT':'AMBIGUOUS_REFERENTS',
      'NO_QUERY_LAYOUT':'NO_ADMISSIBLE_QUERY_PLAN'}
    c['state']=mapping.get(c['state'],c['state'])
    if c['state']=='INHERITED_OR_PROTECTED' and trace.get('v61'):c=trace['v61']
    return dict(v61=c)

def action_trace(ss,q,out,trace,ctx,model):
    # Protected authority may still permit investigating a representation.
    # This diagnostic changes action selection only, never output permission.
    if out.get('answer') is None and trace['v62']['state']=='INHERITED_OR_PROTECTED':
        from typed_structure_v62 import compile_hypotheses
        extra=compile_hypotheses(ss,q,model,bounds=ctx[4].bounds,graph=ctx[4].graph)
        if extra['state'] in ('COMPETING_PROPOSITIONS','UNRESOLVED_CONTEXT'):
            trace=dict(trace,v62=extra)
    return controller_trace(trace)

def run():
    from probe_v62 import configure,answer
    from typed_structure_v62 import load_authenticated
    from level_zero_controller_v61 import LevelZeroController
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    crypto=RHEACryptoMethod();crypto._root=(P.parent/'RHEA_v62_Receipt_Key.bin').read_bytes()
    expected=json.loads((P/'freeze_v62.json').read_text())['model_id'] if (P/'freeze_v62.json').exists() else None
    model=load_authenticated(P/'model_v62.json',crypto,expected_id=expected);crypto.close()
    ctx=configure();ctrl=LevelZeroController()
    s='The western conservatory was officially repainted by Cobalt Cultural Board in 1964.'
    q='When was the western conservatory repainted by Cobalt Cultural Board?'
    examples=[dict(sentences=[s],question=q),dict(sentences=[s,'That date was wrong.'],question=q),
      dict(sentences=[s],question=q),dict(sentences=[s,s.replace('1964','1975')],question=q),
      dict(sentences=['The northern depot remained quiet.'],question='When was the northern depot repainted?')]
    stream=map(json.dumps,examples) if '--demo' in sys.argv else sys.stdin
    for n,line in enumerate(stream):
        if n>=128:break
        try:
            if len(line.encode())>60000:raise ValueError('input byte limit')
            req=json.loads(line);ss,q=req['sentences'],req['question']
            if not isinstance(ss,list) or not all(isinstance(s,str) for s in ss) or not isinstance(q,str):raise ValueError('input types')
            if len(q)>2048 or len(ss)>256 or sum(map(len,ss))>24000:raise ValueError('context bounds')
            parent,out,tr=answer(ss,q,ctx,model)
            state=ctrl.step(ss,q,parent,out,action_trace(ss,q,out,tr,ctx,model))
            reply=dict(turn=state.turn,action=state.action,answer=state.answer,citation=state.citation,
              authority=state.authority,reason=state.reason,representation_state=tr['v62']['state'],model_id=model['model_id'],state_hash=state.digest)
        except (ValueError,KeyError,TypeError,json.JSONDecodeError) as exc:
            reply=dict(action='REJECT_INPUT',error=type(exc).__name__,message=str(exc)[:160])
        print(json.dumps(reply),file=sys.__stdout__,flush=True)
    assert ctrl.verify()
if __name__=='__main__':
    A.A.verify_receipts=run;sys.argv.append('--verify')
    with open(os.devnull,'w') as sink:
        with contextlib.redirect_stdout(sink):A.A.main()
