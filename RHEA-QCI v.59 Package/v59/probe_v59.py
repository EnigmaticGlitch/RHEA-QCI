"""Pure research adapter: v0.59 only when selected v56 + v58 both abstain."""
import sys,pathlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v58'))
from probe_v58 import configure,answer as answer_v58
from compositional_span_v59 import from_selected
from authority_state_v57 import classify,State

def answer(ss,q,context,prompt=None):
    N,M,m,root,E,T,R=context
    base,selected,r58,tr58=answer_v58(ss,q,context,prompt=prompt)
    can_enter=(r58.get('answer') is None and tr58['can_enter'] and tr58['typed_after']==State.NO_REPRESENTATION.value)
    from semantic_investigation import core
    out,tr=from_selected(root,ss,q,r58,bounds=E.bounds,gate=core.gate,can_enter=can_enter)
    if out.get('answer') is not None:
        new=classify(ss,q,base,out,bounds=E.bounds,graph=E.graph,frames=T.frames,morph=R.morph,plans=T.qplans,align=T.align)
        if new.state!=State.PROOF_READY:raise AssertionError('PMR bypass')
    return base,selected,r58,out,dict(v58=tr58,v59=tr)
