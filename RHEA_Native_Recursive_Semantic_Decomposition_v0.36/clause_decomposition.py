"""Bounded recursive decomposition with explicit clause lineage. No language model."""
import re
from dataclasses import dataclass, asdict

MAX_DEPTH=8
MAX_LEAVES=32
MAX_VISITS=128
@dataclass(frozen=True)
class Leaf:
    text:str
    span:tuple
    inherited_subject:str|None=None

def decompose(text, simple, term, past, scope, index):
    """All-or-nothing decomposition: each reconstructed clause must parse.
    Ambiguous operators are not promoted. Spans address the exact scoped body."""
    def parse(s):return simple(s,scope,index)
    visits=0
    def descend(s,offset,depth,subject=None):
        nonlocal visits
        visits+=1
        if visits>MAX_VISITS or depth>MAX_DEPTH or len(s)>8192:return None
        # Condition, disjunction, modal and reported-subclause boundaries.
        if re.search(r"\b(?:if|unless|or|either|neither|nor|might|may|could|would|should|whether|allegedly|reportedly|planned to|intended to|said|claimed|denied)\b",s,re.I):return None
        # Conservative temporal ordering: explicit after, both asserted dated
        # events, and the dates must be strictly consistent.
        m=re.fullmatch(r"After (.+?),\s+(.+)",s,re.I)
        if m:
            x,y=parse(m[1]),parse(m[2])
            if len(x)==len(y)==1 and x[0].time and y[0].time and re.fullmatch(r"\d{4}",x[0].time) and re.fullmatch(r"\d{4}",y[0].time) and int(x[0].time)<int(y[0].time) and x[0].polarity and y[0].polarity:
                return [Leaf(m[1],(offset+m.start(1),offset+m.end(1))),Leaf(m[2],(offset+m.start(2),offset+m.end(2)))]
            return None
        if re.match(r"^(?:Before|When|While|Although|Because|Since)\b",s,re.I):return None
        # Explicit subject-relative attachment; inherited actor is recorded.
        m=re.fullmatch(r"(.+?), who (.+?),\s+(.+)",s,re.I)
        if m and term(m[1]):
            a=m[1];left=descend(m[2],offset+m.start(2),depth+1,a)
            right=descend(m[3],offset+m.start(3),depth+1,a)
            if left and right:return left+right
            return None
        # Consider conjunction only at explicit candidate boundaries.
        for m in re.finditer(r"(?:,\s*|\s+)(?:and|but)\s+",s,re.I):
            left=descend(s[:m.start()],offset,depth+1,subject)
            if not left:continue
            right=descend(s[m.end():],offset+m.end(),depth+1)
            if not right:
                prior=parse(left[-1].text)
                # Share subject only from an explicit active frame. No passive
                # subject promotion or cross-scope/pronominal guessing.
                if len(prior)==1 and prior[0].polarity and re.match(rf"^{re.escape(prior[0].subject_surface)} (?:{past})\b",left[-1].text,re.I) and not prior[0].relation.startswith("passive:") and re.match(rf"^(?:{past})\b",s[m.end():],re.I):
                    a=prior[0].subject_surface
                    right=descend(s[m.end():],offset+m.end(),depth+1,a)
            if right and len(left)+len(right)<=MAX_LEAVES:return left+right
        original=s
        if subject:s=subject+" "+s
        if parse(s):return [Leaf(s,(offset,offset+len(original)),subject)]
        return None
    out=descend(text,0,0)
    if out and len(out)>1 and len(out)<=MAX_LEAVES:return out
    return None
