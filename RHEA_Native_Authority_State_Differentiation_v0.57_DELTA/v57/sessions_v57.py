"""Read-only session-ledger transitions; creates local experimental evidence."""
import pathlib,sys,json
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
from authority_state_v57 import classify,OutputLedger

def run():
    import contextual_evidence as E,temporal_alignment as T,relational_induction as R
    N,M,modes,root=A.setup();m=modes['qualified']
    m.BOOK=tuple(m.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in A.read('variant_rulebooks_v56.json')['qualified']['rules'])
    first='The Aster Society built the gallery in 1931.'
    q='When did the Aster Society build the gallery?'
    scenarios={
       'deictic-revocation':([first,'That date was wrong.','The correct date was 1942.'],['1931',None,None],['PROOF_READY','AUTHORITY_REVOKED','AUTHORITY_REVOKED']),
       'exact-negation-revocation':([first,'The Aster Society did not build the gallery in 1931.'],['1931',None],['PROOF_READY','AUTHORITY_REVOKED']),
       'quoted-correction-scope':([first,"Maya reported 'That date was wrong.'"],['1931','1931'],['PROOF_READY','PROOF_READY']),
       'quoted-negation-scope':([first,"Maya reported 'The Aster Society did not build the gallery in 1931.'"],['1931','1931'],['PROOF_READY','PROOF_READY']),
       'changed-actor':([first,'The Kiva Trust did not build the gallery in 1931.'],['1931','1931'],['PROOF_READY','PROOF_READY']),
       'changed-patient':([first,'The Aster Society did not build the archive in 1931.'],['1931','1931'],['PROOF_READY','PROOF_READY']),
       'complementary-observation':([first,'The Kiva Trust repaired the archive in 1942.'],['1931','1931'],['PROOF_READY','PROOF_READY']),
    }
    result=[]
    for label,(records,answers,states) in scenarios.items():
       led=OutputLedger();steps=[]
       for i in range(len(records)):
          ss=records[:i+1];base=M.answer(root,ss,q);selected=N.apply(root,m,ss,q,base)
          stat=classify(ss,q,base,selected,bounds=E.bounds,graph=E.graph,frames=T.frames,morph=R.morph,plans=T.qplans,align=T.align)
          decision=led.append(stat)
          steps.append(dict(source_count=len(ss),answer=decision.answer,citation=decision.citation,state=decision.state.value,cause=decision.cause.value,ledger_hash=decision.ledger_hash))
       assert [s['answer'] for s in steps]==answers,(label,'answers',steps)
       assert [s['state'] for s in steps]==states,(label,'states',steps)
       assert led.verify()==len(steps)
       result.append(dict(scenario=label,steps=steps,ledger=list(led.records),passed=True))
    (P/'session_results_v57.json').write_text(json.dumps(result,indent=2))
    print('SESSION_SUITE',len(result),'scenarios',sum(len(r['steps']) for r in result),'transitions',flush=True)

if __name__=='__main__':
    A.A.verify_receipts=run
    sys.argv.append('--verify')
    A.A.main()
