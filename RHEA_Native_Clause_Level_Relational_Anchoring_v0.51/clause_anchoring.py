"""RHEA v0.51 — source-offset clause anchoring, bounded native proof ingress.

Grammar is explicitly authored; learned lexical transitions are separately
admitted through native PMR. No retrieval score is a truth assertion.
"""
import re,collections
from dataclasses import dataclass,asdict
import relational_induction as R
import contextual_evidence as E
from semantic_investigation import core
from semantic_hypotheses import CAP

WORD=R.WORD
NP=r"[^,;:!?“”‘’\[\]{}()]{1,180}?"
DATE=r"(?:\d{4}(?:[–-]\d{2,4}|s)?|(?:the )?\d{1,2}(?:st|nd|rd|th) century|\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4}|(?:January|February|March|April|May|June|July|August|September|October|November|December) (?:\d{1,2},? )?\d{4})"
NUM=R.NUM
# Contextual polarity is checked on the enclosing claim, not just a slice.
BLOCK=R.BLOCK
EXTRA=re.compile(r"\b(?:report(?:ed|edly)|suggest(?:ed|s)?|hypothesi[sz]ed|fictional|hypothetical|alleged|purported|counterfactual|possibly|potentially|would|could|might|unless|if|rumor(?:ed)?|seem(?:ed|s)?|suppos(?:ed|edly)|considered|pretended|imagined|doubted|refused|denied|promised|planned|expected|hoped|forecast|projected|estimated|approximately|roughly)\b",re.I)
PROF=r"(?:physician|mathematician|historian|scientist|engineer|architect|composer|author|writer|poet|philosopher|astronomer|physicist|chemist|biologist|botanist|geologist|inventor|manufacturer|company|economist|explorer|artist|painter|sculptor|professor|scholar|archeologist|archaeologist|journalist|researcher)"
HUMAN=PROF.replace("|manufacturer|company","")
NAME=r"[A-Z][\w'’.-]*(?: (?:[A-Z][\w'’.-]*|the|of|de|van|von|da|di|la)){0,9}"
LINK=re.compile(r"\b(?:when|after|before|which|who|where|while|because|although|if|unless|that|but|and|or)\b",re.I)
BAD_ROLE=re.compile(r"\b(?:when|after|before|which|who|where|while|because|although|if|unless|that|but|or|is|was|are|were|has|have|had|will|said|reported|did|do|does)\b",re.I)
BOOK=()
@dataclass(frozen=True)
class Plan:
    op:str
    anchor:str
    pred:str=''
    patient:str=''
    prep:str=''
    goal:str=''
    time:str=''
    typ:str=''
    tense:str='past'
@dataclass(frozen=True)
class Rule:
    key:tuple
    id:str
    supports:tuple
    distinct_anchors:int

def norm(s):
    return ' '.join(s.casefold().replace('’',"'").split())
def compound_nominal(s):
    # A coordinated finite assertion must not be accepted as part of a
    # patient's nominal or an adjunct value. Restrict to attested finite
    # forms; unknown constructions remain a limitation of this grammar.
    for m in re.finditer(r'\b(?:and|or|but)\s+',s,re.I):
        tail=re.split(r'[,;.!?]|\b(?:when|where|which|who|because|that|while)\b',s[m.end():],maxsplit=1,flags=re.I)[0]
        if any(w.lower() in R.grammar.PAST or w.lower() in R.IR for w in re.findall(WORD,tail)[:6]):return True
    return bool(re.search(r'\b(?:and|or|but)\s*$',s,re.I))
def nominal(s):
    return bool(s and len(s)<=180 and len(s.split())<=22 and not BAD_ROLE.search(s) and not BLOCK.search(s) and not re.search(r'(?<=[.!?])\s+(?=[A-Z0-9])',s) and not compound_nominal(s) and re.fullmatch(r"[\w][\w .&'’–/%-]*",s))
def strip(s):
    return re.sub(r'^(?:the|a|an)\s+','',s.strip(),flags=re.I)
def eq(a,b):
    # Articles do not create alias equivalence or change a named identity.
    return norm(a)==norm(b) or norm(strip(a))==norm(strip(b))
def exact_name(v):return bool(re.fullmatch(NAME,v))
def predmatch(p,v,op):
    # Directional inflection handles the find/found homograph.
    return R.key_for(R.Query('agent' if op=='agent' else 'time-active','x',p),'anchor',v)[2]=='morphology'
def dateval(v):
    return re.sub(r'^the\s+','',v.strip(),flags=re.I)
def tense(c):
    return 'past' if c.lower() in ('was','were','did','had') else 'present'
def finite(v,t='past'):
    return R.verbword(v) and (R.past_shape(v) if t=='past' else not R.past_shape(v) or v.lower().endswith('s'))
def roleparts(text):
    """Explicit trailing qualifiers are independent roles. No token deletion."""
    x=text.strip();date='';origin='';goal='';prep=''
    m=re.fullmatch(r'(?:(.+?) )?(?:in|on|during) ('+DATE+r')',x,re.I)
    if m:x,date=m[1] or '',m[2]
    m=re.fullmatch(r'(.+?) from (.+?) to (.+)',x,re.I)
    if m and all(nominal(m[i]) for i in (1,2,3)):x,origin,goal=m[1],m[2],m[3];prep='to'
    elif (m:=re.fullmatch(r'(.+?) (to|from|in|at|on) (.+)',x,re.I)) and all(nominal(m[i]) for i in (1,3)):
        x,prep,goal=m[1],m[2].lower(),m[3]
    return x,prep,goal,date,origin

def plans(question):
    q=question.strip().rstrip('?');out=set()
    if not q or len(q)>260 or BLOCK.search(q) or EXTRA.search(q):return []
    time=''
    m=re.match(r'(?:In|By|As of|On) ('+DATE+r'),?\s+',q,re.I)
    if m:time=m[1];q=q[m.end():]
    def add(op,anchor,pred='',patient='',prep='',goal='',date='',typ='',t='past'):
        if nominal(anchor) and (not patient or nominal(patient)) and (not goal or nominal(goal)) and (not pred or R.verbword(pred) or op=='count' and pred.lower()=='have') and (not typ or nominal(typ)):
            out.add(Plan(op,anchor,pred,patient,prep,goal,date or time,typ,t))
    # Typed agent question. The requested object is kept intact.
    m=re.fullmatch(r'(Who|What|Which) (.+)',q,re.I)
    if m:
        w=m[2].split()
        for j,v in enumerate(w[:-1][:12]):
            if not finite(v):continue
            typ=' '.join(w[:j])
            if m[1].lower()=='who' and j!=0:continue
            if m[1].lower()!='who' and (not typ or any(t.lower() in R.CLOSED for t in w[:j])):continue
            patient,p,g,d,o=roleparts(' '.join(w[j+1:]))
            if o:continue
            add('agent',patient,v,prep=p,goal=g,date=d,typ=typ)
    # Time / means / cause and object wh-gap with explicit auxiliary.
    m=re.fullmatch(r'(When|What year|In what year|How|Why|What|Which(?: .+?)?|What .+?) (did|does|do) (.+)',q,re.I)
    if m:
        wh=m[1].lower();w=m[3].split();t=tense(m[2])
        for j in range(1,min(len(w),17)):
            v=w[j];a=' '.join(w[:j]);tail=' '.join(w[j+1:])
            if not R.verbword(v):continue
            if wh in ('when','what year','in what year','how','why'):
                op='time' if wh in ('when','what year','in what year') else 'means' if wh=='how' else 'cause'
                if tail:
                    patient,p,g,d,o=roleparts(tail)
                    if o:continue
                else:patient=p=g=d=''
                add(op,a,v,patient,p,g,d,'year' if 'year' in wh else '',t)
            elif not tail:
                typ=m[1].split(' ',1)[1] if ' ' in m[1] else ''
                add('object',a,v,typ=typ,t=t)
    m=re.fullmatch(r'(When|What year|In what year) (was|were) (.+)',q,re.I)
    if m:
        w=m[3].split()
        for j in range(1,min(len(w),17)):
            if finite(w[j]):
                if j==len(w)-1:add('passive-time',' '.join(w[:j]),w[j],typ='year' if 'year' in m[1].lower() else '')
        # Bare named event + explicit date only; no projection of time from an unrelated sentence.
        add('event-time',m[3],typ='year' if 'year' in m[1].lower() else '')
    m=re.fullmatch(r'When (?:was|were) (.+?) (born|died)',q,re.I)
    if m:add('lifespan',m[1],m[2])
    m=re.fullmatch(r'When did (.+?) (die|pass away)',q,re.I)
    if m:add('lifespan',m[1],'die')
    m=re.fullmatch(r'(?:What|Who) (is|was|are|were) (the .+)',q,re.I)
    if m:
        add('descriptor',m[2],t=tense(m[1]))
        z=re.fullmatch(r'the (.+?) of (.+)',m[2],re.I)
        if z:add('attribute',z[2],patient=z[1],t=tense(m[1]))
    m=re.fullmatch(r'(?:What|Who) (is|was|are|were) (.+?) (?:known as|called|named)',q,re.I)
    if m:add('label',m[2],t=tense(m[1]))
    m=re.fullmatch(r'(?:Who|What) (is|was|are|were) (.+?) (open|available|accessible) (to|for)',q,re.I)
    if m:add('prepositional',m[2],m[3],prep=m[4],t=tense(m[1]))
    m=re.fullmatch(r'Where (did|does|do) (.+)',q,re.I)
    if m:
        w=m[2].split()
        for j in range(1,min(len(w),17)):
            add('action-location',' '.join(w[:j]),w[j],' '.join(w[j+1:]),t=tense(m[1]))
    m=re.fullmatch(r'Where (is|was|are|were) (.+?)(?: (?:located|situated|based))?',q,re.I)
    if m:add('location',m[2],t=tense(m[1]))
    m=re.fullmatch(r'How many (.+?) (did|does|do) (.+?) (have|contain|hold)',q,re.I)
    if m:add('count',m[3],m[4],typ=m[1],t=tense(m[2]))
    m=re.fullmatch(r'How many (.+?) (are|were) (?:there )?(in|at|on) (.+)',q,re.I)
    if m:add('count-location',m[4],prep=m[3],typ=m[1],t=tense(m[2]))
    return sorted(out,key=lambda x:tuple(asdict(x).values()))[:64]

@dataclass(frozen=True)
class View:
    start:int
    end:int
    path:tuple=()
    date:tuple=()
    cause:tuple=()
    means:tuple=()
    antecedent:tuple=()
def views(source,start,end,depth=0,path=(),date=(),cause=(),means=(),antecedent=()):
    """A graph of exact source slices; edges retain their grammatical owner."""
    while start<end and source[start].isspace():start+=1
    while end>start and source[end-1] in ' .':end-=1
    if end-start<4:return
    x=source[start:end]
    yield View(start,end,path,date,cause,means,antecedent)
    if depth>=3:return
    def child(lo,hi,kind,**kw):
        return views(source,lo,hi,depth+1,path+((kind,start,end),),kw.get('date',date),kw.get('cause',cause),kw.get('means',means),kw.get('antecedent',antecedent))
    # Scope-neutral discourse markers. NOT contrastive/conditional markers.
    m=re.match(r'(?:However|Normally|In fact|Indeed|Additionally|Furthermore|Thus|Consequently),\s+',x,re.I)
    if m:yield from child(start+m.end(),end,'discourse')
    m=re.match(r'(?:In|On|During|By|As of) ('+DATE+r')(?:,\s*|\s+)',x,re.I)
    if m and not date:yield from child(start+m.end(),end,'date-front',date=(start+m.start(1),start+m.end(1)))
    m=re.match(r'(?:Through|By means of) ('+NP+r'),\s+',x,re.I)
    if m and not means:yield from child(start+m.end(),end,'means-front',means=(start+m.start(1),start+m.end(1)))
    m=re.match(r'((?:Due to|Because of) '+NP+r'),\s+',x,re.I)
    if m and not cause:yield from child(start+m.end(),end,'cause-front',cause=(start+m.start(1),start+m.end(1)))
    # Factive temporal subclause only when the matrix contains a past
    # finite assertion. Conditional/uncertain claims were rejected globally.
    for m in list(re.finditer(r'\bwhen\s+',x,re.I))[:4]:
        pre=x[:m.start()].strip(' ,')
        if len(pre.split())>=3 and any(v.lower() in R.grammar.PAST or v.lower() in R.IR or v.lower() in ('was','were','had') for v in re.findall(WORD,pre)):
            yield from child(start+m.end(),end,'temporal-child')
    # A bounded supplementary relative clause; the antecedent must be
    # the immediately preceding full named NP, not a nearest-token guess.
    m=re.fullmatch(r'('+NAME+r'),\s*(?:who|which)\s+(.+?),\s*.+',x)
    if m:yield from child(start+m.start(2),start+m.end(2),'relative-child',antecedent=(start+m.start(1),start+m.end(1)))
    m=re.fullmatch(r'('+NAME+r')\s*\((?:who|which)\s+([^()]+)\)\s+.+',x)
    if m:yield from child(start+m.start(2),start+m.end(2),'parenthetical-relative',antecedent=(start+m.start(1),start+m.end(1)))
    # Nonrestrictive supplementary tail never becomes evidence for the main
    # assertion. It is removed only at an explicit clause boundary.
    for m in list(re.finditer(r',\s*(?:which|who|where)\s+',x,re.I))[:4]:
        if m.start()>8:yield from child(start,start+m.start(),'supplement-tail')
    # Explicit trailing temporal adjunct is preserved as a separate date
    # slot; extra contextual "during the reign ..." is not an answer.
    m=re.fullmatch(r'(.+? (?:in|on|during) '+DATE+r')\s+during the (?:reign|administration|tenure) of '+NP,x,re.I)
    if m:yield from child(start,start+m.end(1),'temporal-context-tail')

def actor_boundary(s,a,b):
    raw=s[a:b]
    if exact_name(raw):return a,b,''
    # Deliberately exclude ranks/honorifics, which may form annotated names.
    m=re.fullmatch(r'(?:[Tt]he |[Aa]n? )?(?:(?:[A-Z][\w-]*|[a-z][\w-]*) ){0,5}('+PROF+r') ('+NAME+r')',raw)
    if m:return a+m.start(2),a+m.end(2),raw[:m.start(2)].strip()
    return a,b,''

def frame(source,v):
    """Generate complete typed frames before querying them."""
    a,b=v.start,v.end;x=source[a:b]
    def span(m,k):return (a+m.start(k),a+m.end(k))
    def make(op,**roles):
        return dict(op=op,view=asdict(v),roles={k:tuple(z) for k,z in roles.items() if z},surface={k:source[z[0]:z[1]] for k,z in roles.items() if z})
    # Explicit human biographical notation, not an arbitrary parenthesized interval.
    m=re.match(r'(?:[Tt]he |[Aa]n? )?(?:(?:[A-Z][\w-]*|[a-z][\w-]*) ){0,4}('+HUMAN+r') ('+NAME+r')\s*\((\d{4})[–—-](\d{4})\)\s+('+WORD+r')\b',x)
    if m and 0<int(m[4])-int(m[3])<=125 and finite(m[5]):
        yield make('lifespan',subject=span(m,2),born=span(m,3),die=span(m,4),title=span(m,1))
    # Full clause active/passive: syntactic slots, including prepositions.
    # Enumerate candidate finite positions, then require exact query binding.
    for m in list(re.finditer(r'\b'+WORD+r'\b',x))[:50]:
        verb=m[0];pre=x[:m.start()].strip();after=x[m.end():].strip()
        if not after and not v.antecedent:continue
        if not finite(verb,'past') and not finite(verb,'present'):continue
        # Require an explicit subject, or a source-bound antecedent.
        if not pre and v.antecedent:sub=v.antecedent
        elif nominal(pre):sub=(a,a+len(pre))
        else:continue
        if re.search(r'[,;()]',after) or BAD_ROLE.search(after):continue
        if pre and re.search(r'\b(?:in|at|on|by|from|to|during|through)\b',pre,re.I):continue
        role_start=a+m.end()+len(x[m.end():])-len(x[m.end():].lstrip())
        # The suffix role split is deterministic and source-bound.
        patient,prep,goal,d,origin=roleparts(after)
        # A second explicit event-date expression inside the residue
        # signals a compound or unresolved temporal construction.
        if d and (re.search(r'\b(?:in|on|during) '+DATE,patient,re.I) or (goal and re.search(DATE,goal,re.I))):continue
        if d and v.date and not eq(d,source[v.date[0]:v.date[1]]):continue
        if patient and not nominal(patient):continue
        roles=dict(subject=sub,predicate=(a+m.start(),a+m.end()))
        if patient:roles['patient']=(role_start,role_start+len(patient))
        if prep:
            mm=re.search(r'\b'+re.escape(prep)+r' '+re.escape(goal)+r'(?=\s|$)',source[role_start:b],re.I)
            if mm:roles['goal']=(role_start+mm.end()-len(goal),role_start+mm.end());roles['prep']=(role_start+mm.start(),role_start+mm.start()+len(prep))
        if origin:
            mm=re.search(r'\bfrom '+re.escape(origin)+r'(?=\s|$)',source[role_start:b],re.I)
            if mm:roles['origin']=(role_start+mm.end()-len(origin),role_start+mm.end())
        if d:
            mm=re.search(re.escape(d)+r'$',source[role_start:b])
            if mm:roles['date']=(role_start+mm.start(),role_start+mm.end())
        elif v.date:roles['date']=v.date
        if v.means:roles['means']=v.means
        if v.cause:roles['cause']=v.cause
        yield make('active',**roles)
    # Passive and copular forms require exact auxiliary and nominal slots.
    for m in list(re.finditer(r'\b(is|are|was|were)\b',x,re.I))[:8]:
        left=x[:m.start()].strip();right=x[m.end():].strip()
        if not left and v.antecedent:sub=v.antecedent
        elif nominal(left):sub=(a,a+len(left))
        else:continue
        if not right:continue
        rstart=a+m.end()+len(x[m.end():])-len(x[m.end():].lstrip())
        aux=span(m,1)
        mat=re.fullmatch(r'('+WORD+r')(?: by ('+NP+r'))?(?: (?:in|on|during) ('+DATE+r'))?',right,re.I)
        if mat and finite(mat[1]) and (mat[2] is None or nominal(mat[2])):
            roles=dict(subject=sub,aux=aux,predicate=(rstart+mat.start(1),rstart+mat.end(1)))
            if mat[2]:roles['actor']=(rstart+mat.start(2),rstart+mat.end(2))
            if mat[3]:roles['date']=(rstart+mat.start(3),rstart+mat.end(3))
            elif v.date:roles['date']=v.date
            yield make('passive',**roles)
        if nominal(right):
            roles=dict(subject=sub,aux=aux,complement=(rstart,b))
            if v.date:roles['date']=v.date
            elif (dm:=re.fullmatch(r'(?:in|on|during) ('+DATE+r')',right,re.I)):roles['date']=(rstart+dm.start(1),rstart+dm.end(1))
            yield make('copula',**roles)
        mat=re.fullmatch(r'(?:located |situated |based )?(in|at|on|within) ('+NP+r')',right,re.I)
        if mat and nominal(mat[2]):yield make('location',subject=sub,aux=aux,place=(rstart+mat.start(2),rstart+mat.end(2)),date=v.date)
        mat=re.fullmatch(r'(open|available|accessible) (to|for) ('+NP+r')',right,re.I)
        if mat and nominal(mat[3]):yield make('prepositional',subject=sub,aux=aux,predicate=(rstart+mat.start(1),rstart+mat.end(1)),prep=(rstart+mat.start(2),rstart+mat.end(2)),object=(rstart+mat.start(3),rstart+mat.end(3)),date=v.date)
        mat=re.fullmatch(r'(?:also )?(?:known as|called|named) ('+NP+r')',right,re.I)
        if mat and nominal(mat[1]):yield make('label',subject=sub,aux=aux,label=(rstart+mat.start(1),rstart+mat.end(1)),date=v.date)
    # Explicit quantity list: each count is bound to its own category.
    m=re.fullmatch(r'('+NP+r') (has|had|contains|contained|holds|held) (.+)',x,re.I)
    if m and nominal(m[1]):
        rest=m[3];off=a+m.start(3)
        pts=list(re.finditer(r'(?:^|,\s*| and )('+NUM+r') ([A-Za-z][\w -]{0,65}?)(?=,| and |$)',rest,re.I))
        if pts and ''.join(rest[t.start():t.end()] for t in pts)==rest:
            for t in pts:
                if nominal(t[2]):yield make('count',subject=span(m,1),predicate=span(m,2),count=(off+t.start(1),off+t.end(1)),category=(off+t.start(2),off+t.end(2)),date=v.date)
    m=re.fullmatch(r'There (are|were) ('+NUM+r') ('+NP+r') (in|at|on) ('+NP+r')',x,re.I)
    if m and nominal(m[3]) and nominal(m[5]):yield make('count-location',aux=span(m,1),count=span(m,2),category=span(m,3),prep=span(m,4),subject=span(m,5),date=v.date)

def compat(a,b,book,kind):
    if eq(a,b):return ('exact',)
    # One differing lower-case lexical token in an otherwise identical
    # descriptor, not a fuzzy entity match or global synonym dictionary.
    aa=norm(strip(a)).split();bb=norm(strip(b)).split()
    if kind!='descriptor' or len(aa)!=len(bb) or len(aa)<4:return None
    diff=[i for i,(x,y) in enumerate(zip(aa,bb)) if x!=y]
    if len(diff)!=1:return None
    i=diff[0];x,y=aa[i],bb[i]
    if min(len(x),len(y))<3 or x in R.CLOSED or y in R.CLOSED or not x.isalpha() or not y.isalpha():return None
    key=('descriptor-token',x,y)
    return key if book is None or key in book else None

def bind(p,f,src,book):
    s=f['surface'];z=f['roles'];op=f['op'];matched=[];value=None;full=None
    def same(a,b,k='entity'):
        r=compat(a,b,book,k)
        if r:matched.append(r)
        return bool(r)
    def pred():
        return 'predicate' in s and predmatch(p.pred,s['predicate'],p.op)
    def requested_date():
        return not p.time or ('date' in s and eq(dateval(p.time),dateval(s['date'])))
    def temporal():
        return 'date' in s and (not p.typ=='year' or re.fullmatch(r'\d{4}',s['date']))
    def t_ok():
        if 'aux' in s and tense(s['aux'])!=p.tense:return False
        if p.tense=='present' and 'date' in s:return False
        return True
    def extra_roles():
        return not p.prep or ('prep' in s and p.prep==s['prep'].lower() and same(p.goal,s.get('goal','')))
    if p.op=='agent' and op in ('active','passive') and pred() and requested_date() and extra_roles():
        target='patient' if op=='active' else 'subject'
        actor='subject' if op=='active' else 'actor'
        if target in s and actor in s and same(p.anchor,s[target]) and (op!='active' or finite(s['predicate'])) and (op!='passive' or tense(s['aux'])=='past'):
            lo,hi,title=actor_boundary(src,*z[actor])
            if p.typ and not (title and norm(strip(title)).endswith(norm(p.typ))):return None
            if exact_name(src[lo:hi]):value=(lo,hi);full=z[actor]
    elif p.op in ('time','means','cause','object') and op=='active' and pred() and same(p.anchor,s['subject']) and finite(s['predicate'],p.tense) and (p.tense!='present' or 'date' not in s) and requested_date() and extra_roles():
        if p.op=='object':
            if 'patient' in s and (not p.typ or norm(p.typ) in norm(s['patient']).split()):value=z['patient']
        elif (not p.patient and 'patient' not in s) or (p.patient and same(p.patient,s.get('patient',''))):
            if p.op=='time' and temporal():value=z['date']
            elif p.op in ('means','cause') and p.op in z:value=z[p.op]
    elif p.op=='passive-time' and op=='passive' and pred() and same(p.anchor,s['subject']) and t_ok() and temporal():value=z['date']
    elif p.op=='event-time' and op=='copula' and same(p.anchor,s['subject']) and t_ok() and temporal() and re.fullmatch(r'(?:in|on|during) '+DATE,s['complement'],re.I) and not f['view']['date']:value=z['date']
    elif p.op=='event-time' and op=='active' and same(p.anchor,s['subject']) and s['predicate'].lower() in ('occurred','happened') and 'patient' not in s and temporal():value=z['date']
    elif p.op=='lifespan' and op=='lifespan' and same(p.anchor,s['subject']):
        value=z['born' if p.pred=='born' else 'die']
    elif p.op=='descriptor' and op=='copula' and t_ok():
        # A definite description can have an explicit nominal referent.
        if same(p.anchor,s['complement'],'descriptor'):value=z['subject']
        elif same(p.anchor,s['subject'],'descriptor'):value=z['complement']
    elif p.op=='attribute' and op=='copula' and t_ok():
        a='the '+p.patient+' of '+p.anchor
        b=p.anchor+"'s "+p.patient
        if same(a,s['subject']) or same(b,s['subject']):value=z['complement']
    elif p.op=='prepositional' and op=='prepositional' and t_ok() and same(p.anchor,s['subject']) and eq(p.pred,s['predicate']) and p.prep==s['prep'].lower():value=z['object']
    elif p.op=='action-location' and op=='active' and same(p.anchor,s['subject']) and pred() and finite(s['predicate'],p.tense) and s.get('prep','').lower() in ('in','at','on') and ((not p.patient and 'patient' not in s) or (p.patient and same(p.patient,s.get('patient','')))):value=z['goal']
    elif p.op=='location' and op=='location' and t_ok() and same(p.anchor,s['subject']):value=z['place']
    elif p.op=='label' and op=='label' and t_ok() and same(p.anchor,s['subject']):value=z['label']
    elif p.op=='count' and op=='count' and same(p.anchor,s['subject']) and same(p.typ,s['category']) and requested_date() and ((s['predicate'].lower() in ('had','contained','held'))==(p.tense=='past')):
        # have/contain/hold question expects the same operator, not a different measure.
        if predmatch(p.pred,s['predicate'],'time'):value=z['count']
    elif p.op=='count-location' and op=='count-location' and t_ok() and p.prep==s['prep'].lower() and same(p.anchor,s['subject']) and same(p.typ,s['category']):value=z['count']
    if value is None:return None
    lo,hi=value;v=src[lo:hi]
    if not v or len(v)>180 or BLOCK.search(v) or EXTRA.search(v):return None
    # Date ranges and qualifiers remain literal; no trimming article except
    # century marker if exact digit span is separately represented (not here).
    return dict(query=asdict(p),frame=f,span=(lo,hi),start=lo,end=hi,value=v,full_actor=full,lexical_keys=[r for r in matched if r!=('exact',)])

def proposals(ss,q,book=()):
    bounds=E.bounds(ss,q)
    if not bounds:return [],[],[],0
    scope,question,h=bounds;ps=plans(question);graphs=[E.graph(s,i) for i,s in enumerate(ss[:h])]
    if not ps:return ps,[],graphs,0
    matches=[];nframes=0;seen=set()
    for g in graphs:
        i=g['source'];src=ss[i]
        if g['malformed']:continue
        for claim in g['claims']:
            if claim['owner']!=scope or claim['kind']!='plain':continue
            body=src[claim['start']:claim['end']]
            # Multiple independent statements in one source record are not a
            # nominal argument. Prior segmentation retains responsibility
            # for their conflict; never splice them into one new frame.
            if re.search(r'(?<=[.!?])\s+(?=[A-Z0-9])',body):continue
            if BLOCK.search(body) or EXTRA.search(body) or re.search(r'\b(?:although|unless|if|either|neither)\b',body,re.I):continue
            for v in views(src,claim['start'],claim['end']):
                for f in frame(src,v):
                    nframes+=1
                    if nframes>1024:return ps,[],graphs,nframes
                    for p in ps:
                        w=bind(p,f,src,book)
                        if w is None:continue
                        k=core.digest([i,w['query'],w['span'],w['frame']])
                        if k in seen:continue
                        seen.add(k)
                        matches.append(dict(w,source=i,owner=scope,claim=claim,digest=g['digest'],pieces=[src[:w['start']],w['value'],src[w['end']:]]))
    return ps,matches,graphs,nframes

def fit(root,examples):
    pos=collections.defaultdict(dict);neg=collections.defaultdict(set);stats=collections.Counter()
    for e in examples:
        ps,ms,gs,n=proposals(e['sentences'],e['question'],None)
        stats['examples']+=1;stats['planned']+=bool(ps);stats['matched']+=bool(ms)
        gold={(v,i) for v,i in e['accepted']}
        for w in ms:
            for key in w['lexical_keys']:
                key=tuple(key)
                if (w['value'],w['source']) not in gold:neg[key].add(e['id']);continue
                src=e['sentences'][w['source']]
                pos[key].setdefault(core.digest(src),(e['id'],w['query']['anchor'],w['value'],src))
    admitted=[];quarantine=[]
    for key,ds in sorted(pos.items()):
        vals=list(ds.values());anchors={norm(x[1]) for x in vals}
        if len(vals)<3 or len(anchors)<3 or len({norm(x[2]) for x in vals})<3:
            stats['insufficient']+=1;continue
        if neg[key]:
            quarantine.append(dict(key=key,counterexamples=sorted(neg[key]),supports=[x[0] for x in vals]));continue
        rid=core.digest(key);src=[x[3] for x in vals[:8]]
        proof=dict(value=rid,citation=0,anchors=list(range(1,len(src))),key=core.digest([key,[x[0] for x in vals[:8]]]))
        r=core.gate(root,[[proof]],'clause lexical operator induction',src,'Induce '+rid)
        if r['answer']==rid:admitted.append(Rule(key,rid,tuple(x[0] for x in vals),len(anchors)))
    stats.update(positive_keys=len(pos),negative_keys=len(neg),admitted=len(admitted),quarantined=len(quarantine))
    return tuple(admitted),dict(stats),quarantine

def related(p,b):
    anchor=strip(p.anchor)
    if not re.search(r'(?<!\w)'+re.escape(anchor)+r'(?!\w)',b,re.I):return False
    # Quantitative correction relation includes the requested category, not
    # merely the entity and possession verb. An unrelated count of teachers
    # cannot erase an earlier count of schools.
    if p.op in ('count','count-location') and not re.search(r'(?<!\w)'+re.escape(p.typ)+r'(?!\w)',b,re.I):return False
    if not p.pred:return True
    return any(predmatch(p.pred,x,p.op) for x in re.findall(WORD,b))

def solve(ss,q,book=None):
    keys={tuple(r.key) for r in BOOK} if book is None else book
    ps,ms,gs,n=proposals(ss,q,keys)
    bounds=E.bounds(ss,q);h=bounds[2] if bounds else 0;scope=bounds[0] if bounds else ()
    pool,_,_=R.visible_candidates(ss,q) if ms else ([],[],0)
    timeline=[];history=[]
    for j in range(h):
        ws=[w for w in ms if w['source']<=j]
        active={Plan(**w['query']) for w in ws}
        veto=[]
        for g in gs[:j+1]:
            i=g['source']
            for c in g['claims']+g['opaque']:
                if c['owner']!=scope:continue
                if any(related(p,ss[i][c['start']:c['end']]) for p in active) and not any(w['source']==i and w['claim']==c for w in ws):veto.append(i)
        vals={norm(w['value']) for w in ws}
        selected=min(ws,key=lambda w:(w['source'],w['start'],w['end'],core.digest(w['frame']))) if len(vals)==1 and not veto else None
        allowed={(x['source'],x['start'],x['end']) for x in [x for x in pool if x['source']<=j][:CAP]}
        if selected and (selected['source'],selected['start'],selected['end']) not in allowed:selected=None
        timeline.append([dict(value=selected['value'],citation=selected['source'],anchors=[],key=core.digest([scope,q,selected]))] if selected else [])
        history.append(dict(values=sorted(vals),veto=sorted(set(veto)),selected=selected))
    return timeline,dict(plans=[asdict(p) for p in ps],frames=n,witnesses=ms,history=history)

def restore(w):
    src=''.join(w['pieces'])
    if core.digest(src)!=w['digest'] or src[w['start']:w['end']]!=w['value']:raise ValueError('literal witness')
    g=E.graph(src,w['source'])
    if not any(core.digest(c)==core.digest(w['claim']) for c in g['claims']) or tuple(w['owner'])!=tuple(w['claim']['owner']):raise ValueError('claim ownership')
    p=Plan(**w['query']);c=w['claim']
    for v in views(src,c['start'],c['end']):
        for f in frame(src,v):
            if core.digest(f)!=core.digest(w['frame']):continue
            r=bind(p,f,src,{tuple(k) for k in w['lexical_keys']})
            if r and all(core.digest(r[k])==core.digest(w[k]) for k in r):return src
    raise ValueError('frame witness')

def invalid_coordinated_date(ss,q,base):
    """Veto inherited incomplete date fragments in a bounded same-record
    coordinated repeated-event assertion. A complete explicit list of dates
    is not reinterpreted by this narrow veto."""
    if base['answer'] is None or base.get('citation') is None:return False
    bounds=E.bounds(ss,q)
    if not bounds:return False
    scope,question,h=bounds;i=base['citation']
    if not 0<=i<h:return False
    value=base['answer'].strip()
    if re.fullmatch(DATE+r'(?:\s+(?:and|or)\s+'+DATE+r')*',value,re.I):return False
    for p in plans(question):
        if p.op!='time' or p.prep or p.time or not p.patient:continue
        for c in E.graph(ss[i],i)['claims']:
            if c['owner']!=scope or c['kind']!='plain':continue
            b=ss[i][c['start']:c['end']]
            ent=R.entity(p.anchor);pat=R.entity(p.patient)
            m=re.fullmatch(ent+r' ('+WORD+r') '+pat+r' in ('+DATE+r') and (?:(?:'+ent+r' )?('+WORD+r') '+pat+r' )?in ('+DATE+r')',b,re.I)
            if m and predmatch(p.pred,m[1],p.op) and (not m[3] or predmatch(p.pred,m[3],p.op)) and not eq(m[2],m[4]):return True
    return False

def answer(root,ss,q):
    base=R.answer(root,ss,q)
    if invalid_coordinated_date(ss,q,base):
        h=E.bounds(ss,q)[2]
        return core.gate(root,[[] for _ in range(h)],'clause temporal ambiguity veto',ss,q)
    # Never use a fallback to bypass an inherited unresolved or revoked proof.
    protected=base.get('evidence_trace') or base.get('transformation') or base.get('referential_hypotheses') or base.get('composition_trace') or (base['answer'] is None and any(t.get('roots') for t in base.get('trace',[]))) or re.search(r'conflict|contradict|ambig|negative|unresolved|invalid|malformed|bound|equivocation|revok|veto',base.get('reason',''),re.I)
    if protected:return base
    if base['answer'] is not None:
        # The sole override: exact actor title decomposition of the inherited
        # literal full span. New answer must be a verified subspan, same source.
        if not re.match(r'^(?:Who|What |Which )',q,re.I) or not re.search(PROF,base['answer'],re.I):return base
    timeline,trace=solve(ss,q)
    if base['answer'] is not None:
        w=trace['history'][-1]['selected'] if trace['history'] else None
        if not w or not w['full_actor'] or w['source']!=base['citation']:return base
        a,b=w['full_actor']
        if ss[w['source']][a:b]!=base['answer'] or w['value']==base['answer']:return base
    if not any(timeline):return base
    r=core.gate(root,timeline,'clause anchored proof' if timeline[-1] else 'clause anchored revoked',ss,q)
    r['clause_trace']=trace;return r

def answer_prompt(root,prompt):
    try:ss,q=core.split_prompt(prompt)
    except ValueError:return R.answer_prompt(root,prompt)
    return answer(root,ss,q)
