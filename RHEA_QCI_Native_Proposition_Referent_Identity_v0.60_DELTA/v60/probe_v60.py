"""Read-only v60 wrapper around exact v59 fallback and native PMR gate."""
from __future__ import annotations
import pathlib,sys
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v59'))
sys.path.insert(0,str(P.parent/'v58'))
sys.path.insert(0,str(P.parent/'v57'))
sys.path.insert(0,str(P.parent/'v56'))
from probe_v59 import answer as answer_v59,configure
from authority_state_v57 import classify,State
from referent_proposition_v60 import from_selected

def answer(ss,q,context,prompt=None,*,with_alias=True,with_nominals=True,with_relatives=True):
    N,M,m,root,E,T,R=context
    base,sel,r58,r59,tr=answer_v59(ss,q,context,prompt=prompt)
    can_enter=(r59.get('answer') is None and tr['v58']['can_enter'] and tr['v58']['typed_after']==State.NO_REPRESENTATION.value and tr['v59'].get('state') in ('NO_REPRESENTATION','NO_MATCH','NO_QUERY_PLAN','INVALID_BOUNDS'))
    from semantic_investigation import core
    # v60 creates a traceable candidate only when the selected prior build
    # truly had no proof; never amend a previously cited RHEA answer.
    out,c=from_selected(root,ss,q,r59,bounds=E.bounds,graph=E.graph,gate=core.gate,can_enter=can_enter,with_alias=with_alias,with_nominals=with_nominals,with_relatives=with_relatives)
    if out.get('answer') is not None:
        st=classify(ss,q,base,out,bounds=E.bounds,graph=E.graph,frames=T.frames,morph=R.morph,plans=T.qplans,align=T.align)
        if st.state!=State.PROOF_READY:raise AssertionError('PMR bypass')
    return base,sel,r58,r59,out,dict(v58=tr['v58'],v59=tr['v59'],v60=c)
