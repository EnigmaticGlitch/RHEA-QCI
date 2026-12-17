"""100% native RHEA-QCI v0.61 research integration; no parent mutation."""
from __future__ import annotations
import pathlib,sys
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v60'))
from probe_v60 import answer as answer_v60,configure
from referential_hypotheses_v61 import from_selected
from authority_state_v57 import classify,State

def answer(ss,q,context,prompt=None):
    N,M,m,root,E,T,R=context
    base,selected,r58,r59,r60,tr=answer_v60(ss,q,context,prompt=prompt)
    s=tr['v58']
    can_enter=(r60.get('answer') is None and s['can_enter'] and
        s['typed_after']==State.NO_REPRESENTATION.value and
        tr['v59'].get('state') in ('NO_REPRESENTATION','NO_MATCH','NO_QUERY_PLAN','INVALID_BOUNDS') and
        tr['v60'].get('state') in ('NO_REPRESENTATION','NO_MATCH','NO_QUERY_PLAN','INVALID_BOUNDS'))
    from semantic_investigation import core
    new,c=from_selected(root,ss,q,r60,bounds=E.bounds,graph=E.graph,
        gate=core.gate,can_enter=can_enter)
    if new.get('answer') is not None:
        st=classify(ss,q,base,new,bounds=E.bounds,graph=E.graph,
            frames=T.frames,morph=R.morph,plans=T.qplans,align=T.align)
        if st.state!=State.PROOF_READY:raise AssertionError('Native PMR authority not maintained')
    return r60,new,dict(v61=c,v60=tr['v60'],allowed=can_enter)
