"""Native research-only loader. Frozen parent reconstructed in temporary root."""
import os,sys,json,pathlib,time,contextlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v57'))
sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
from native_meaning_graph_v58 import from_selected
from authority_state_v57 import classify, State

def configure():
    import contextual_evidence as E,temporal_alignment as T,relational_induction as R
    N,M,modes,root=A.setup()
    m=modes['qualified']
    m.BOOK=tuple(m.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in A.read('variant_rulebooks_v56.json')['qualified']['rules'])
    return N,M,m,root,E,T,R

def answer(ss,q,context,strict_veto=True,prompt=None):
    N,M,m,root,E,T,R=context
    if prompt is not None:
        from semantic_investigation import core
        try:ss,q=core.split_prompt(prompt)
        except ValueError:
            base=M.answer_prompt(root,prompt)
            return base,base,base,dict(typed_before='INVALID_PROMPT',typed_after='INVALID_PROMPT',can_enter=False,graph=dict(state='INVALID_PROMPT'))
        base=M.answer_prompt(root,prompt)
    else:base=M.answer(root,ss,q)
    selected=N.apply(root,m,ss,q,base)
    st=classify(ss,q,base,selected,bounds=E.bounds,graph=E.graph,frames=T.frames,morph=R.morph,plans=T.qplans,align=T.align,strict_veto=strict_veto)
    # Typed state is an input to whether more semantic investigation is allowed;
    # the lexical reason string never confers output authority.
    can_enter=(st.state==State.NO_REPRESENTATION and selected['answer'] is None and not selected.get('withheld') and not any(t.get('roots') for t in selected.get('trace',[])) and not selected.get('referential_hypotheses'))
    from semantic_investigation import core
    result,trace=from_selected(root,ss,q,selected,graph=E.graph,bounds=E.bounds,gate=core.gate,can_enter=can_enter)
    new=classify(ss,q,base,result,bounds=E.bounds,graph=E.graph,frames=T.frames,morph=R.morph,plans=T.qplans,align=T.align,strict_veto=strict_veto)
    if new.state!=State.PROOF_READY and result.get('answer') is not None:
        raise AssertionError('PMR output bypassed typed authority: '+new.state.value)
    if new.state in (State.CONTRADICTORY_EVIDENCE,State.AMBIGUOUS_REPRESENTATION,State.OUTPUT_TYPE_MISMATCH,State.AUTHORITY_REVOKED) and result.get('answer') is not None:
        result=dict(result,answer=None,citation=None,reason='authority vetoed v58')
    return base,selected,result,dict(typed_before=st.state.value,typed_after=new.state.value,can_enter=can_enter,graph=trace)

def run():
    context=configure()
    cases=json.loads((P/'dev_cases_v58.json').read_text())+json.loads((P/'complex_dev_v58.json').read_text())+json.loads((P/'adversarial_new_v58.json').read_text())
    rows=[]
    for c in cases:
        start=time.perf_counter_ns()
        base,prior,result,tr=answer(c['sentences'],c['question'],context)
        elapsed=(time.perf_counter_ns()-start)/1e6
        expected=c['accepted']
        norm=lambda r:dict(answer=r['answer'],citation=r['citation'],reason=r['reason'])
        row=dict(id=c['id'],base=norm(prior),after=norm(result),before_ok=[prior['answer'],prior['citation']] in expected if expected else prior['answer'] is None,after_ok=[result['answer'],result['citation']] in expected if expected else result['answer'] is None,ms=elapsed,state=tr['typed_after'],compiler=tr['graph']['state'],opaque=tr['graph'].get('opaque'),events=tr['graph'].get('events'),query=tr['graph'].get('query'))
        rows.append(row)
        print(c['id'], 'BEFORE',prior['answer'], 'AFTER',result['answer'], 'EXPECTED',expected, 'ok',row['after_ok'], 'state',row['compiler'], 'ms',round(elapsed,1),flush=True)
    (P/'probe_results_v58.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
    print('SUMMARY',len(cases),sum(z['before_ok'] for z in rows),sum(z['after_ok'] for z in rows),flush=True)

if __name__=='__main__':
    A.A.verify_receipts=run
    sys.argv.append('--verify')
    A.A.main()
