"""RHEA v0.55 — bounded recursive clause-local event ownership.
Source partition precedes query matching; native PMR is the only admission gate.
No pretrained parser, synonym model, neural model, or external inference.
"""
from dataclasses import asdict,dataclass,replace
import collections,re
import temporal_alignment as T
import clause_anchoring as C
import relational_induction as R
import contextual_evidence as E
from semantic_investigation import core
from semantic_hypotheses import CAP

BOOK=()
# Uncertain global syntactic envelopes must not be distributed into apparently
# affirmative children. Local guards below are much narrower and explicit.
ENVELOPE=re.compile(r'\b(?:if|unless|whether|suppose|imagine|according to|reported|reportedly|claimed|said|believed|thought|rumou?red|allegedly|purported|hypothesized|suggested|appeared|seemed|not only|either|neither|respectively|because|although|whereas|while|when|until|before|after|since)\b',re.I)
SEP=re.compile(r'(?:,\s*(?:and|but)\s+|;\s*|\s+(?:and|but)\s+)',re.I)
ADVERB=re.compile(r'\b(?:first|also)\s+(?=[A-Za-z][A-Za-z-]*\b)',re.I)
GUARD=re.compile(r'\b(?:did not|was not|were not|was never|were never|may|might|could|would|should|will|never)\b',re.I)
BORROW_GUARD=re.compile(r'^(?:not|did not|was not|were not|was never|were never|may|might|could|would|should|will|never)\b',re.I)
MAX_CUTS=8;MAX_DEPTH=5;MAX_SEARCH=192;MAX_NODES=256;MAX_BINDINGS=2048
@dataclass(frozen=True)
class Event:
    start:int
    end:int
    frame:T.Frame|None
    assertion:str
    inherited:str
    parent:tuple|None
    borrowed:tuple
    qualifiers:tuple
    expanded:str
    edge:tuple
@dataclass(frozen=True)
class Rule:
    key:tuple
    supports:tuple
    human_support:int
    distinct_predicates:int
    id:str
@dataclass(frozen=True)
class Plan:
    query:T.Query
    first:bool=False

def qplans(question):
    out={Plan(q) for q in T.qplans(question)}
    # First is a scoped event qualifier, not part of a subject. Require the
    # removed token to stand directly before the selected verbal predicate.
    for m in re.finditer(r'\bfirst\s+(?=\w)',question,re.I):
        token=re.match(R.WORD,question[m.end():])
        if not token:continue
        clean=question[:m.start()]+question[m.end():]
        for q in T.qplans(clean):
            if q.pred.casefold()==token[0].casefold():out.add(Plan(q,True))
    return sorted(out,key=lambda x:(tuple(asdict(x.query).values()),x.first))[:32]

def trim(s,a,b):
    while a<b and s[a].isspace():a+=1
    while b>a and s[b-1].isspace():b-=1
    return a,b

def mapped_role(s,r,mp):
    if r is None:return None
    ix=mp[r.start:r.end]
    if not ix or ix[0] is None or any(x is None or x!=ix[0]+j for j,x in enumerate(ix)):raise ValueError('role crossed a virtual/borrowed boundary')
    a,b=ix[0],ix[-1]+1
    if s[a:b]!=r.text:raise ValueError('role source mismatch')
    return T.Role(s[a:b],a,b)

def virtual(s,a,b,prev=None,kind='direct'):
    prefix='';mp=[];bor=[]
    if kind!='direct':
        if not prev or prev.frame is None or prev.assertion!='affirmed':return None
        f=prev.frame
        if kind=='shared-actor':roles=[f.actor]
        elif kind=='shared-passive-patient':roles=[f.patient,f.auxiliary]
        else:return None
        if not all(roles):return None
        for role in roles:
            prefix+=role.text+' ';mp.extend(range(role.start,role.end));mp.append(None);bor.append((role.start,role.end,role.text))
    return prefix+s[a:b],mp+list(range(a,b)),tuple(bor)

def direct_frames(s,a,b,prev=None,kind='direct'):
    v=virtual(s,a,b,prev,kind)
    if not v:return []
    x,mp,borrowed=v;out=[]
    # The identified modifier is retained as an explicit source span. Do not
    # delete arbitrary tokens or let a modifier be part of the nominal role.
    opts=[(x,mp,())]
    for m in ADVERB.finditer(x):
        word=re.match(R.WORD,x[m.end():]);
        if not word or not T.finite(word[0]):continue
        ix=mp[m.start():m.start()+len(m[0].strip())]
        if not ix or ix[0] is None or any(k is None or k!=ix[0]+j for j,k in enumerate(ix)):continue
        opts.append((x[:m.start()]+x[m.end():],mp[:m.start()]+mp[m.end():],((m[0].strip().casefold(),ix[0],ix[-1]+1),)))
    for y,mm,quals in opts:
        fs=T._frames(y,dict(start=0,end=len(y)))
        if len(fs)!=1:continue
        f=fs[0]
        if quals and not re.match(r'(?i)^(?:first|also)\s+'+re.escape(f.predicate.text)+r'\b',s[quals[0][1]:b]):continue
        if not quals and any(re.search(r'\b(?:first|also)\s+'+re.escape(f.predicate.text)+r'\b',y,re.I) for _ in [0]):continue
        try:
            f=replace(f,actor=mapped_role(s,f.actor,mm),patient=mapped_role(s,f.patient,mm),predicate=mapped_role(s,f.predicate,mm),date=mapped_role(s,f.date,mm),preposition=mapped_role(s,f.preposition,mm),auxiliary=mapped_role(s,f.auxiliary,mm),qualifier=mapped_role(s,f.qualifier,mm),clause=(a,b),path=())
        except ValueError:continue
        if not a<=f.predicate.start<f.predicate.end<=b or not a<=f.date.start<f.date.end<=b:continue
        if kind=='shared-actor' and (f.voice!='active' or f.actor!=prev.frame.actor):continue
        if kind=='shared-passive-patient' and (f.voice!='passive' or f.patient!=prev.frame.patient or f.auxiliary!=prev.frame.auxiliary):continue
        out.append(Event(a,b,f,'affirmed',kind,(prev.start,prev.end) if kind!='direct' else None,borrowed,quals,x,()))
    return list({core.digest(asdict(e)):e for e in out}.values())

def guarded(s,a,b,prev,kind):
    # Recognized auxiliary guard with explicit subject and lexical predicate;
    # non-asserted node is retained only to veto a related hypothesis. It
    # never provides a candidate date or substitutes as a borrow parent.
    v=virtual(s,a,b,prev,kind)
    if not v:return []
    x,mp,bor=v
    if ENVELOPE.search(x) or SEP.search(x):return []
    m=GUARD.search(x)
    if not m or not T.nominal(x[:m.start()].strip()):return []
    tail=x[m.end():].strip()
    tail=re.sub(r'^(?:have|be)\s+','',tail,flags=re.I)
    pred=re.match(R.WORD,tail)
    if not pred or not R.verbword(pred[0]):return []
    body=tail[pred.end():].strip();dates=list(T.ADJ.finditer(body))
    if len(dates)>1:return []
    if dates:
        d=dates[0];body=(body[:d.start()]+body[d.end():]).strip()
    if body and not T.nominal(body) and not (body.lower().startswith('by ') and T.nominal(body[3:])):return []
    # Entire guarded text, plus exact borrowed roles, is available to the
    # contrary-evidence check. No predicate/span from this node is admitted.
    return [Event(a,b,None,'guarded',kind,(prev.start,prev.end) if kind!='direct' else None,bor,(),x,())]

# Undated siblings may establish a local event boundary, never a date.
# A subject and an independently recognized finite predicate are necessary;
# copular/state clauses are retained only as non-answer-bearing nodes.
STATE={'is','are','was','were','has','have','had','remains','remain','consists','consist','contains','contain','includes','include','comprises','comprise'}
def undated(s,a,b,prev=None):
    x=s[a:b]
    if T.BARE_YEAR.search(x) or ENVELOPE.search(x) or T.N.BLOCK.search(x) or T.N.EXTRA.search(x) or SEP.search(x):return []
    z=list(re.finditer(r'\S+',x));out=[]
    def finite0(w):return T.finite(w) or w.casefold() in STATE or (w.lower().endswith('s') and any(w.lower() in R.forms(k) for k in R.grammar.LEX))
    def remainder(text):return not text or (len(text)<=160 and not re.search(r'[,;:!?()\[\]{}“”]|\b(?:that|who|which|and|or|but|if)\b',text,re.I) and not T.N.BLOCK.search(text) and not T.N.EXTRA.search(text))
    for j in range(1,len(z)):
        w=z[j][0];sub=x[:z[j].start()].strip();tail=x[z[j].end():].strip()
        if T.nominal(sub) and finite0(w) and remainder(tail):
            # No claim about the truth of this undated sibling is made. Its
            # structural boundary and text are retained for related vetoes.
            out.append(Event(a,b,None,'undated','direct',None,(),(),x,()))
    if len(out)==1:return out
    if out:return []
    if prev and prev.frame and z and finite0(z[0][0]) and remainder(x[z[0].end():].strip()):
        f=prev.frame;r=f.actor if f.voice=='active' else f.patient
        if r:
            return [Event(a,b,None,'undated','shared-subject-undated',(prev.start,prev.end),((r.start,r.end,r.text),),(),r.text+' '+x,())]
    return []

def atom(s,a,b,prev=None):
    a,b=trim(s,a,b)
    if a>=b or b-a>400:return []
    x=s[a:b]
    direct=direct_frames(s,a,b)
    if direct:return direct
    if GUARD.search(x):
        g=guarded(s,a,b,prev,'direct')
        if g:return g
    # A missing subject is inferred only from the immediately preceding
    # affirmative sibling, never from a previous sentence or another owner.
    first=re.match(r'(?:(?:first|also)\s+)?('+R.WORD+r')\b',x,re.I)
    if prev and prev.frame and (first and T.finite(first[1]) or BORROW_GUARD.match(x)):
        k='shared-actor' if prev.frame.voice=='active' else 'shared-passive-patient'
        z=direct_frames(s,a,b,prev,k)
        if z:return z
        # A local negative/modal sibling is structural but cannot establish a date.
        if BORROW_GUARD.match(x):return guarded(s,a,b,prev,k)
    return undated(s,a,b,prev)

def decompose(s,c):
    a,b=c['start'],c['end'];body=s[a:b]
    if len(body)>1000 or ENVELOPE.search(body):return [],dict(reason='global-envelope-or-bound',attempts=0)
    cuts=[(a+m.start(),a+m.end(),m[0]) for m in SEP.finditer(body)]
    if not cuts or len(cuts)>MAX_CUTS:return [],dict(reason='no-bounded-coordination',attempts=0)
    attempts=0;solutions=[];overflow=False
    def visit(start,nodes):
        nonlocal attempts,overflow
        if len(nodes)>=MAX_DEPTH:return
        prev=nodes[-1] if nodes else None
        for u,v,sep in cuts+[(b,b,'')]:
            if u<=start:continue
            attempts+=1
            if attempts>MAX_SEARCH:overflow=True;return
            choices=atom(s,start,u,prev)
            if len(choices)!=1:continue
            e=choices[0]
            # Record connector ownership from previous branch and partition.
            edge=next(((l,r,z) for l,r,z in cuts if r==start),())
            e=replace(e,edge=edge);seq=nodes+[e]
            if v==b:
                if len(seq)>=2 and any(n.frame for n in seq):solutions.append(seq)
            else:visit(v,seq)
            if overflow or len(solutions)>1:return
    visit(a,[])
    if overflow or len(solutions)!=1:return [],dict(reason='partition-ambiguous-or-unresolved' if not overflow else 'partition-bound',attempts=attempts)
    return solutions[0],dict(reason='unique-partition',attempts=attempts)

def plain_node(s,c):
    fs=T.frames(s,c)
    if len(fs)!=1:return []
    return [Event(c['start'],c['end'],fs[0],'affirmed','single',None,(),(),s[c['start']:c['end']],())]

def matches(p,node):
    return bool(node.frame and node.assertion=='affirmed' and (not p.first or any(q[0]=='first' for q in node.qualifiers)) and T.align(p.query,node.frame))

def proposals(ss,q,keys=None):
    bd=E.bounds(ss,q)
    work=dict(nodes=0,compounds=0,attempts=0,bindings=0,overflow=False,partitions=[])
    if not bd:return [],[],[],work
    scope,question,h=bd;ps=qplans(question);gs=[E.graph(s,i) for i,s in enumerate(ss[:h])] if ps else [];ws=[];struct=[]
    for i,g in enumerate(gs):
        if g['malformed']:continue
        for c in g['claims']:
            if c['owner']!=scope or c['kind']!='plain':continue
            s=ss[i];nodes,diag=decompose(s,c);compound=bool(nodes)
            work['attempts']+=diag['attempts'];work['compounds']+=compound
            if len(work['partitions'])<64:work['partitions'].append(dict(source=i,claim=(c['start'],c['end']),**diag,nodes=len(nodes)))
            if not nodes:nodes=plain_node(s,c)
            work['nodes']+=len(nodes)
            if work['nodes']>MAX_NODES:work['overflow']=True;return ps,[],[],work
            if not nodes:continue
            struct.append(dict(source=i,claim=c,nodes=nodes,compound=compound))
            for j,n in enumerate(nodes):
                for p in ps:
                    work['bindings']+=1
                    if work['bindings']>MAX_BINDINGS:work['overflow']=True;return ps,[],[],work
                    if not matches(p,n):continue
                    f=n.frame;k=(p.query.voice,f.voice,n.inherited)
                    # A single-clause node is retained only for contrast and
                    # contextual adjudication; it cannot activate the route alone.
                    if compound and keys is not None and k not in keys:continue
                    a,b=f.date.start,f.date.end
                    if p.query.year_only:a=b-4
                    w=dict(plan=asdict(p),node=asdict(n),key=k,compound=compound,source=i,owner=scope,claim=c,node_index=j,digest=g['digest'],question=question,start=a,end=b,value=s[a:b],pieces=[s[:a],s[a:b],s[b:]],partition=[asdict(x) for x in nodes])
                    ws.append(w)
    return ps,ws,struct,work

def fit(root,examples):
    pos=collections.defaultdict(dict);neg=collections.defaultdict(set);stats=collections.Counter()
    for e in examples:
        ps,ws,_,work=proposals(e['sentences'],e['question']);ws=[w for w in ws if w['compound']]
        stats['examples']+=1;stats['planned']+=bool(ps);stats['compound']+=bool(work['compounds']);stats['aligned']+=bool(ws)
        gold={tuple(x) for x in e['accepted']}
        for w in ws:
            k=tuple(w['key']);s=e['sentences'][w['source']]
            if (w['value'],w['source']) not in gold:neg[k].add(e['id']);continue
            q=w['plan']['query'];pos[k].setdefault(core.digest(s),(e['id'],s,q['pred'].casefold(),q['actor'] or q['patient'],e.get('origin','human')=='human'))
    rules=[];rejected=[]
    for k,d in sorted(pos.items()):
        v=list(d.values());preds={x[2] for x in v};anchors={C.norm(x[3]) for x in v};nat=sum(x[4] for x in v)
        if len(v)<3 or len(preds)<3 or len(anchors)<3 or neg.get(k):
            rejected.append(dict(key=k,support=len(v),human_support=nat,counterexamples=sorted(neg[k])));continue
        rid=core.digest(k);sources=[x[1] for x in v[:8]];proof=dict(value=rid,citation=0,anchors=list(range(1,len(sources))),key=core.digest([k,[x[0] for x in v]]))
        r=core.gate(root,[[proof]],'native clause-local ownership induction',sources,'Induce '+rid)
        if r['answer']==rid:rules.append(Rule(k,tuple(x[0] for x in v),nat,len(preds),rid))
    stats.update(keys_proposed=len(pos),keys_counterexample=len(neg),admitted=len(rules),rejected=len(rejected))
    return tuple(rules),dict(stats),rejected

def duplicate_undated(n,act):
    # A literal undated restatement of the same admitted finite relation is
    # neither a fresh root nor a contrary date. A guarded restatement is not
    # a duplicate and retains its veto.
    if n.assertion!='undated':return False
    for w in act:
        f=w['node']['frame'];a=f['actor']['text'] if f['actor'] else '';p=f['predicate']['text'];o=f['patient']['text'] if f['patient'] else ''
        if f['voice']=='active':z=' '.join(x for x in (a,p,o) if x)
        else:z=' '.join(x for x in (o,f['auxiliary']['text'] if f['auxiliary'] else '',p,('by '+a) if a else '') if x)
        if C.norm(n.expanded)==C.norm(z):return True
    return False

def solve(ss,q,keys=None):
    keys={tuple(r.key) for r in BOOK} if keys is None else keys
    ps,ws,struct,work=proposals(ss,q,keys);bd=E.bounds(ss,q)
    tr=dict(plans=[asdict(p) for p in ps],witnesses=ws,work=work,history=[])
    if not bd or not any(w['compound'] for w in ws):return [],tr
    scope,_,h=bd;pool,_,_=R.visible_candidates(ss,q);tl=[];gs=[E.graph(s,i) for i,s in enumerate(ss[:h])]
    pp=[Plan(T.Query(**w['plan']['query']),w['plan']['first']) for w in ws if w['compound']]
    lookup={(x['source'],core.digest(x['claim'])):x for x in struct}
    for j in range(h):
        act=[w for w in ws if w['source']<=j];compound=[w for w in act if w['compound']];veto=set()
        for i,g in enumerate(gs[:j+1]):
            for c in g['claims']+g['opaque']:
                if c['owner']!=scope:continue
                item=lookup.get((i,core.digest(c)))
                if not item:
                    if any(T.relevant(p.query,ss[i][c['start']:c['end']]) for p in pp):veto.add((i,c['start']))
                    continue
                for nidx,n in enumerate(item['nodes']):
                    if any(w['source']==i and w['claim']==c and w['node_index']==nidx for w in act):continue
                    if n.frame and n.assertion=='affirmed':
                        # Only a fully role-aligned sibling can contradict a
                        # candidate; not another event sharing an actor.
                        if any(matches(p,n) or (p.first and T.align(p.query,n.frame)) for p in pp):veto.add((i,n.start))
                    elif not duplicate_undated(n,act) and any(T.relevant(p.query,n.expanded) for p in pp):veto.add((i,n.start))
        vals={C.norm(w['node']['frame']['date']['text']) for w in act}
        w=min(compound,key=lambda x:(x['source'],x['start'],core.digest(x))) if len(vals)==1 and not veto and compound else None
        allowed={(x['source'],x['start'],x['end']) for x in [x for x in pool if x['source']<=j][:CAP]}
        if w and (w['source'],w['start'],w['end']) not in allowed:w=None
        tl.append([dict(value=w['value'],citation=w['source'],anchors=[],key=core.digest([scope,q,w]))] if w else [])
        tr['history'].append(dict(values=sorted(vals),veto=sorted(veto),selected=w,compound_witnesses=len(compound)))
    return tl,tr

def restore(w,ss,q):
    ps,ws,_,_=proposals(ss,q,None)
    if not any(core.digest(x)==core.digest(w) for x in ws):raise ValueError('clause-local event reconstruction')
    return ss[w['source']]

def answer_from_base(root,ss,q,base):
    if base['answer'] is not None or any(t.get('roots') for t in base.get('trace',[])) or base.get('evidence_trace') or base.get('composition_trace') or base.get('transformation') or base.get('referential_hypotheses') or re.search(r'conflict|contradict|ambig|negative|unresolved|invalid|malformed|bound|equivocation|revok|veto',base.get('reason',''),re.I):return base
    tl,tr=solve(ss,q)
    if not any(tl):return base
    r=core.gate(root,tl,'clause-local event ownership proof' if tl[-1] else 'clause-local event ownership revoked',ss,q);r['clause_ownership_trace']=tr;return r

def answer(root,ss,q):return answer_from_base(root,ss,q,T.answer(root,ss,q))
def answer_prompt(root,prompt):
    try:ss,q=core.split_prompt(prompt)
    except ValueError:return T.answer_prompt(root,prompt)
    return answer(root,ss,q)
