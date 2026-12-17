"""v0.54: bounded, source-independent temporal role graph and alignment.

Each source frame is constructed before query matching. Date adjuncts are
owned by one finite event; actor and patient are separate, ordered slots.
The inherited native PMR gate alone authorizes output. No external NLP.
"""
from dataclasses import dataclass,asdict
import re,collections
import semantic_normalization as N
import relational_induction as R
import clause_anchoring as C
import contextual_evidence as E
from semantic_investigation import core
from semantic_hypotheses import CAP

MONTH=r'January|February|March|April|May|June|July|August|September|October|November|December'
DATE=rf'(?:\d{{1,2}} (?:{MONTH}) \d{{4}}|(?:{MONTH}) (?:\d{{1,2}},? )?\d{{4}}|\d{{4}})'
ADJ=re.compile(rf'\b(?:in|on|during)\s+(?P<date>{DATE})(?![\w–/-])',re.I)
BARE_YEAR=re.compile(r'(?<!\d)\d{4}(?!\d)')
# A clause-embedding, temporal range, coordination or modal boundary is
# not equivalent to a single directly asserted event. Fail closed.
BARRIER=re.compile(r'\b(?:and|or|but|although|because|that|who|which|when|while|whereas|before|after|until|since|between|throughout|whether|if|as soon as|respectively|again|formerly|previously|later|earlier|then|reported|said|claimed|believed|thought|according|appeared|seemed|announced that|planned|expected|hoped|estimated|would|could|may|might|should|not|never|no|without|denied|retracted|correction|corrected|instead|alternative|superseded)\b',re.I)
# These tokens may occur inside a role only as fixed literal text; not as
# free adjuncts. Unresolved pronouns cannot identify an event participant.
PRONOUN=re.compile(r'^(?:he|she|it|they|we|you|i|this|that|these|those|there)$',re.I)
MAX_FRAMES=256;MAX_BINDINGS=2048
BOOK=()
@dataclass(frozen=True)
class Query:
    voice:str
    actor:str
    pred:str
    patient:str
    year_only:bool
@dataclass(frozen=True)
class Role:
    text:str
    start:int
    end:int
@dataclass(frozen=True)
class Frame:
    voice:str
    actor:Role|None
    predicate:Role
    patient:Role|None
    date:Role
    preposition:Role
    position:str
    clause:tuple
    auxiliary:Role|None
    qualifier:Role|None=None
    path:tuple=()
    assertion:str='affirmative-finite-past'
@dataclass(frozen=True)
class Rule:
    key:tuple
    supports:tuple
    human_support:int
    distinct_predicates:int
    id:str

def nominal(x):
    x=x.strip()
    return bool(C.nominal(x) and not BARRIER.search(x) and not PRONOUN.fullmatch(C.strip(x)) and C.strip(x).casefold() not in R.CLOSED and not re.search(r'\b(?:by|during)\b',x,re.I))
def finite(x):
    w=x.casefold()
    return R.verbword(w) and (w in R.IR or w in R.grammar.PAST or w.endswith('ed')) and w not in ('was','were','had','did','been')
def qplans(question):
    q=question.strip().rstrip('?').strip();m=re.fullmatch(r'(When|In (?:what|which) year|(?:What|Which) year) (did|was|were) (.+)',q,re.I)
    if not m or len(q)>260:return []
    wh,aux,body=m.groups();year='year' in wh.casefold();w=body.split();out=set()
    if N.BLOCK.search(body) or N.EXTRA.search(body) or BARRIER.search(body):return []
    if aux.lower()=='did':
        for j in range(1,min(len(w),18)):
            a=' '.join(w[:j]);p=w[j];b=' '.join(w[j+1:])
            if nominal(a) and R.verbword(p) and (not b or nominal(b)):
                # Complex verbal complements are not treated as a nominal.
                if b and b.split()[0].lower() in ('to','be','been','being','going'):continue
                out.add(Query('active',a,p,b,year))
    else:
        for j in range(1,min(len(w),18)):
            b=' '.join(w[:j]);p=w[j];t=w[j+1:]
            a=' '.join(t[1:]) if t and t[0].lower()=='by' else ''
            if nominal(b) and finite(p) and (not t or a and nominal(a)):
                out.add(Query('passive',a,p,b,year))
    return sorted(out,key=lambda x:tuple(asdict(x).values()))[:24]

def role(s,toks,a,b):
    if a>=b:return None
    lo,hi=toks[a][0],toks[b-1][1]
    # A removed adjunct cannot split a lexical role. All roles contiguous.
    if any(not s[toks[k][1]:toks[k+1][0]].isspace() for k in range(a,b-1)):return None
    x=s[lo:hi]
    return Role(x,lo,hi)

def _frames(s,c,path=()):
    lo,hi=c['start'],c['end'];text=s[lo:hi];dates=list(ADJ.finditer(text))
    if len(dates)!=1 or len(text)>400 or N.BLOCK.search(text) or N.EXTRA.search(text) or BARRIER.search(text):return []
    d=dates[0];date=Role(d['date'],lo+d.start('date'),lo+d.end('date'))
    if len(BARE_YEAR.findall(text))!=1:return []
    pre=Role(text[d.start():d.start('date')].strip(),lo+d.start(),lo+d.start()+len(text[d.start():d.start('date')].strip()))
    # Only one explicit temporal adjunct. Remove exclusively its span and
    # adjacent punctuation, then reconstruct each role at original offsets.
    a,b=lo+d.start(),lo+d.end()
    while a>lo and s[a-1].isspace():a-=1
    if a>lo and s[a-1]==',':a-=1
    while b<hi and s[b].isspace():b+=1
    if b<hi and s[b]==',':b+=1
    toks=[]
    for u,v in ((lo,a),(b,hi)):
        toks.extend((u+m.start(),u+m.end(),m[0]) for m in re.finditer(r'\S+',s[u:v]))
    n=len(toks);cut=sum(t[1]<=a for t in toks)
    if not 2<=n<=35 or any(re.search(r'[,;:!?()\[\]{}“”]',t[2]) for t in toks):return []
    def position(pred,aux=None):
        if cut==0:return 'front'
        if cut==n:return 'tail'
        if cut==pred+1:return 'post-predicate'
        if cut==(aux if aux is not None else pred):return 'pre-predicate'
        return None
    out=[]
    def add(voice,actor,pred,patient,pos,aux=None,qual=None):
        if pos and (actor is None or nominal(actor.text)) and (patient is None or nominal(patient.text)):
            out.append(Frame(voice,actor,pred,patient,date,pre,pos,(lo,hi),aux,qual,path))
    for j in range(1,n):
        pred=role(s,toks,j,j+1)
        if not pred or not finite(pred.text):continue
        if toks[j-1][2].lower() in ('was','were') and j>=2:
            pat=role(s,toks,0,j-1);aux=role(s,toks,j-1,j)
            if not pat:continue
            if j+1==n:add('passive',None,pred,pat,position(j,j-1),aux)
            elif toks[j+1][2].lower()=='by' and j+2<n:
                act=role(s,toks,j+2,n)
                if act:add('passive',act,pred,pat,position(j,j-1),aux)
            elif toks[j+1][2].lower() in ('at','in') and j+2<n:
                # A passive spatial adjunct is independently retained. It
                # cannot be confused with an actor or patient.
                by=[k for k in range(j+2,n) if toks[k][2].lower()=='by']
                if len(by)>1:continue
                stop=by[0] if by else n
                loc=role(s,toks,j+2,stop);qual=role(s,toks,j+1,stop);act=role(s,toks,stop+1,n) if by else None
                if loc and qual and nominal(loc.text) and (not by or act):
                    if any(finite(x) for x in loc.text.split()):continue
                    pp=position(j,j-1) or ('post-qualifier' if cut==stop else None)
                    add('passive',act,pred,pat,pp,aux,qual)
        else:
            act=role(s,toks,0,j);pat=role(s,toks,j+1,n) if j+1<n else None
            if act and (j+1==n or pat) and (not pat or pat.text.split()[0].lower() not in ('to','be','been','being')):
                add('active',act,pred,pat,position(j))
    # Independent role decomposition; no question used. Ambiguous event
    # segmentation is not resolved by the desired answer span.
    return out if len(out)<=12 else []

def frames(s,c):
    lo,hi=c['start'],c['end'];body=s[lo:hi]
    out=_frames(s,c)
    if out:return out
    if N.BLOCK.search(body) or N.EXTRA.search(body):return []
    # A nonrestrictive relative supplement is not a participant of the
    # matrix event. Keep its exact offsets; don't extract a date from it.
    rel=re.search(r', (?:who|which) ',body,re.I)
    if rel and len(BARE_YEAR.findall(body))==1:
        cut=lo+rel.start();tail=body[rel.end():]
        if any(finite(w) for w in re.findall(R.WORD,tail)):
            out=_frames(s,dict(c,end=cut),path=(('relative-supplement',cut,hi),))
            if out:return out
    # Explicit parent-bound nonfinite passive clause: X, founded in DATE,
    # [finite matrix]. The date belongs only to the asserted child, not to
    # the matrix event. Record the parent, child and remaining span.
    m=re.fullmatch(r'(?P<patient>[^,]{2,160}), (?P<pred>[A-Za-z-]+) (?P<prep>in|on|during) (?P<date>'+DATE+r'), (?P<matrix>.+)',body,re.I)
    if not m or len(BARE_YEAR.findall(body))!=1 or not nominal(m['patient']) or not finite(m['pred']):return []
    if not re.match(r'(?:is|are|was|were|has|have|had|consists?|contains?|includes?|comprises?|(?:[A-Za-z]+ed))\b',m['matrix'],re.I):return []
    if BARRIER.search(m['patient']+' '+m['pred']+' '+m['matrix']):return []
    # Explicit participial marker: regular -ed, or known past participle.
    if not (m['pred'].lower().endswith('ed') or m['pred'].lower() in {'built','written','given','known','held','made','born','taken','found','seen','chosen','sent','sold'}):return []
    r=lambda k:Role(m[k],lo+m.start(k),lo+m.end(k))
    return [Frame('passive',None,r('pred'),r('patient'),r('date'),r('prep'),'child', (lo,hi),None,None,(('parent-bound-participle',lo+m.start('pred'),lo+m.end('date')),('matrix',lo+m.start('matrix'),hi)))]

def predmatch(q,f):
    a=q.pred.lower();b=f.predicate.text.lower()
    if q.voice=='active':
        # Directional finite inflection (found/founded vs find/found).
        if a=='found':return b=='founded'
        if b=='found':return a=='find'
        if R.past_shape(a) and a not in ('set','put','read'):return a==b
        return b in R.forms(a)
    if a=='found' or b=='found':return a=='found' and b=='found'
    return R.morph(a,b)
def align(q,f):
    if not predmatch(q,f):return False
    if q.actor and (not f.actor or not C.eq(q.actor,f.actor.text)):return False
    if q.patient and (not f.patient or not C.eq(q.patient,f.patient.text)):return False
    if q.voice=='active' and not q.patient and f.patient:return False
    return True

def proposals(ss,q,keys=None):
    b=E.bounds(ss,q)
    if not b:return [],[],[],dict(frames=0,bindings=0,overflow=False)
    scope,question,h=b;ps=qplans(question);gs=[E.graph(s,i) for i,s in enumerate(ss[:h])] if ps else []
    ws=[];nf=nb=0
    for i,g in enumerate(gs):
        if g['malformed']:continue
        for c in g['claims']:
            if c['owner']!=scope or c['kind']!='plain':continue
            s=ss[i];fs=frames(s,c);nf+=len(fs)
            if nf>MAX_FRAMES:return ps,[],gs,dict(frames=nf,bindings=nb,overflow=True)
            # Require the whole assertion to have a unique event analysis.
            # A second incompatible parse is grounds to abstain.
            if len(fs)!=1:continue
            f=fs[0]
            for p in ps:
                nb+=1
                if nb>MAX_BINDINGS:return ps,[],gs,dict(frames=nf,bindings=nb,overflow=True)
                if not align(p,f):continue
                k=(p.voice,f.voice,f.position, 'relative' if f.path and f.path[0][0]=='relative-supplement' else 'child' if f.path else 'direct', 'spatial' if f.qualifier else 'plain')
                if keys is not None and k not in keys:continue
                a,b=f.date.start,f.date.end
                if p.year_only:a=b-4
                w=dict(query=asdict(p),frame=asdict(f),key=k,source=i,owner=scope,claim=c,digest=g['digest'],question=question,start=a,end=b,value=s[a:b],pieces=[s[:a],s[a:b],s[b:]])
                ws.append(w)
    return ps,ws,gs,dict(frames=nf,bindings=nb,overflow=False)

def fit(root,examples):
    pos=collections.defaultdict(dict);neg=collections.defaultdict(set);stats=collections.Counter()
    for e in examples:
        ps,ws,_,work=proposals(e['sentences'],e['question']);stats['examples']+=1;stats['planned']+=bool(ps);stats['framed']+=bool(work['frames']);stats['aligned']+=bool(ws)
        gold={tuple(x) for x in e['accepted']}
        for w in ws:
            k=tuple(w['key']);s=e['sentences'][w['source']]
            if (w['value'],w['source']) not in gold:neg[k].add(e['id']);continue
            pos[k].setdefault(core.digest(s),(e['id'],s,w['query']['pred'].casefold(),w['query']['actor'] or w['query']['patient'],e.get('origin','human')=='human'))
    rules=[];rejected=[]
    for k,d in sorted(pos.items()):
        v=list(d.values());preds={x[2] for x in v};anchors={C.norm(x[3]) for x in v};nat=sum(x[4] for x in v)
        if len(v)<3 or len(preds)<3 or len(anchors)<3 or neg.get(k):
            rejected.append(dict(key=k,support=len(v),human_support=nat,counterexamples=sorted(neg[k])));continue
        rid=core.digest(k);sources=[x[1] for x in v[:8]]
        proof=dict(value=rid,citation=0,anchors=list(range(1,len(sources))),key=core.digest([k,[x[0] for x in v]]))
        r=core.gate(root,[[proof]],'native temporal alignment induction',sources,'Induce '+rid)
        if r['answer']==rid:rules.append(Rule(k,tuple(x[0] for x in v),nat,len(preds),rid))
    stats.update(keys_proposed=len(pos),keys_counterexample=len(neg),admitted=len(rules),rejected=len(rejected))
    return tuple(rules),dict(stats),rejected

def relevant(p,text):
    # Contradiction, correction or uncertain relation in the same owner;
    # exact participants AND morphological predicate; no lexical proximity
    # authorizes a proof. A conservative related-veto can cost liveness.
    words=re.findall(R.WORD,text)
    anchor=lambda a: bool(re.search(r'(?<!\w)'+re.escape(C.strip(a))+r'(?!\w)',text,re.I))
    if (p.actor and not anchor(p.actor)) or (p.patient and not anchor(p.patient)):return False
    def related_pred(w):
        if w.lower()==p.pred.lower():return True
        if p.pred.lower()=='found':return w.lower() in ('find','found','founded')
        return R.morph(p.pred,w)
    return any(related_pred(w) for w in words)

def solve(ss,q,keys=None):
    keys={tuple(r.key) for r in BOOK} if keys is None else keys
    ps,ws,gs,work=proposals(ss,q,keys);b=E.bounds(ss,q)
    tr=dict(plans=[asdict(p) for p in ps],witnesses=ws,work=work,history=[])
    if not ws or not b:return [],tr
    scope,_,h=b;pool,_,_=R.visible_candidates(ss,q);tl=[]
    for j in range(h):
        act=[w for w in ws if w['source']<=j];veto=set()
        for i,g in enumerate(gs[:j+1]):
            for c in g['claims']+g['opaque']:
                if c['owner']!=scope:continue
                body=ss[i][c['start']:c['end']]
                if any(relevant(Query(**w['query']),body) for w in act) and not any(w['source']==i and w['claim']==c for w in act):veto.add(i)
        # Dates must agree at full precision, even for year-only queries.
        vals={C.norm(w['frame']['date']['text']) for w in act}
        w=min(act,key=lambda x:(x['source'],x['start'],core.digest(x))) if len(vals)==1 and not veto else None
        allowed={(x['source'],x['start'],x['end']) for x in [x for x in pool if x['source']<=j][:CAP]}
        if w and (w['source'],w['start'],w['end']) not in allowed:w=None
        tl.append([dict(value=w['value'],citation=w['source'],anchors=[],key=core.digest([scope,q,w]))] if w else [])
        tr['history'].append(dict(values=sorted(vals),veto=sorted(veto),selected=w))
    return tl,tr

def restore(w,ss,q):
    ps,ws,_,_=proposals(ss,q,None)
    if any(core.digest(x)==core.digest(w) for x in ws):return ss[w['source']]
    raise ValueError('temporal role graph reconstruction')

def answer_from_base(root,ss,q,base):
    if base['answer'] is not None:
        # Specific typed-answer correction: the inherited route occasionally
        # emits a spatial qualifier plus a date and the by-agent as one answer
        # to a temporal question. Project ONLY the date from the same source
        # when the independently reconstructed admitted graph proves the full
        # composite span and all contextual history agrees. No arbitrary
        # parent-answer override or changing the inherited confidence gate.
        if not qplans(E.bounds(ss,q)[1] if E.bounds(ss,q) else '') or re.fullmatch(DATE,base['answer'],re.I):return base
        tl,tr=solve(ss,q)
        if not tl or not tl[-1]:return base
        w=tr['history'][-1]['selected'];f=w['frame'];v=base['answer']
        if f['qualifier'] and f['actor'] and w['query']['voice']=='passive' and w['source']==base['citation'] and w['value'] in v and f['actor']['text'] in v and f['qualifier']['text'].split(' ',1)[-1] in v and v in ss[w['source']]:
            r=core.gate(root,tl,'temporal role alignment proof',ss,q)
            r['temporal_alignment_trace']=tr;r['typed_projection']={'prior':v,'citation':base['citation']};return r
        return base
    if any(t.get('roots') for t in base.get('trace',[])) or base.get('evidence_trace') or base.get('composition_trace') or base.get('transformation') or base.get('referential_hypotheses') or re.search(r'conflict|contradict|ambig|negative|unresolved|invalid|malformed|bound|equivocation|revok|veto',base.get('reason',''),re.I):return base
    tl,tr=solve(ss,q)
    if not any(tl):return base
    r=core.gate(root,tl,'temporal role alignment proof' if tl[-1] else 'temporal role alignment revoked',ss,q);r['temporal_alignment_trace']=tr;return r

def answer(root,ss,q):return answer_from_base(root,ss,q,N.answer(root,ss,q))
def answer_prompt(root,prompt):
    try:ss,q=core.split_prompt(prompt)
    except ValueError:return N.answer_prompt(root,prompt)
    return answer(root,ss,q)
