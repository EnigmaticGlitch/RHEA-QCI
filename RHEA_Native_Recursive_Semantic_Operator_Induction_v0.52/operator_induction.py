"""v0.52 bounded recursive question-operator compiler and PMR rule admission.

A grammar proposes typed programs; only source-diverse validated programs can
authorize exact source witnesses. No learned text generator or neural parser.
"""
from dataclasses import dataclass,asdict
import collections,re
import clause_anchoring as C
import relational_induction as R
import contextual_evidence as E
from semantic_investigation import core
from semantic_hypotheses import CAP

BOOK=()
YEAR=r"\d{4}"
MONTH=r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
RANGE=YEAR+r"\s+(?:to|through|until)\s+"+YEAR
MONEY=r"(?:over |under |more than |less than )?(?:[$€£¥]\s?\d[\d,]*(?:\.\d+)?(?: (?:thousand|million|billion|trillion))?|\d[\d,]*(?:\.\d+)?(?: (?:thousand|million|billion|trillion))? (?:dollars|euros|pounds|yen))"
MEASURE=r"(?:\d[\d,]*(?:\.\d+)?%|\d[\d,]*(?:\.\d+)? (?:percent|percentage points))"
QTY=R.NUM
NOM=r"[\w][\w .&'’–/%-]{0,159}?"
PREP=r"(?:in|at|on|within|from|to|by|with|for|of|through|into|under|over|about)"
# Keep semantic-role names and exact tense in the graph. Source expressions
# compile recursively, not as independent bags of words.
@dataclass(frozen=True)
class Node:
    op:str
    value:str=''
    children:tuple=()
@dataclass(frozen=True)
class Plan:
    schema:str
    subject:str
    predicate:str
    aux:str
    argument:str=''
    qualifier:str=''
    prep:str=''
    category:str=''
    tree:Node=Node('seq')
@dataclass(frozen=True)
class Learned:
    schema:str
    id:str
    supports:tuple
    distinct_subjects:int
    distinct_predicates:int
    natural_support:int

def seq(*nodes):return Node('seq',children=tuple(nodes))
def role(name,text):return Node('role',name+'\x1f'+text)
def subject(text):return Node('subject',text)
def literal(s):return Node('literal',s)
def gap(kind):return Node('gap',kind)
def verb(p,mode):return Node('verb',mode+'\x1f'+p)
def choice(*nodes):return Node('choice',children=tuple(nodes))
def optional(node):return Node('optional',children=(node,))
def compile_node(n,depth=0):
    if depth>8:raise ValueError('operator recursion budget')
    if n.op=='seq':
        result=''
        for c in n.children:result+=(r'\s*' if c.op=='punct' else r'\s+' if result else '')+compile_node(c,depth+1)
        return result
    if n.op=='punct':return re.escape(n.value)
    if n.op=='choice':return '(?:'+'|'.join(compile_node(c,depth+1) for c in n.children)+')'
    if n.op=='optional':return '(?:'+compile_node(n.children[0],depth+1)+')?'
    if n.op=='literal':return re.escape(n.value)
    if n.op=='subject':
        # A named apposition is an explicitly delimited child descriptor.
        # Never split arbitrary comma-separated clauses or erase a verb.
        return '(?P<subject>'+R.entity(n.value)+r')(?:,\s*(?:formerly|previously|also known as) (?P<apposition>'+NOM+r'),)?'
    if n.op=='role':
        name,text=n.value.split('\x1f',1)
        return '(?P<'+name+'>'+R.entity(text)+')'
    if n.op=='verb':
        mode,p=n.value.split('\x1f',1)
        forms=R.forms(p)
        # Past forms and present forms are not interchangeable; use
        # directional morphology rather than conflating found/find.
        if mode=='past':forms={x for x in forms if R.past_shape(x) and x!=p.lower() or x in R.IRREG.get(p.lower(),())}
        elif mode=='present':forms={x for x in forms if not x.endswith('ing') and not R.past_shape(x)}
        elif mode=='literal':forms={p.lower()}
        return '(?P<predicate>'+'|'.join(re.escape(x) for x in sorted(forms) if x)+')' if forms else r'(?!)'
    if n.op=='gap':
        if n.value=='year':return r'(?:(?:'+MONTH+r')(?: \d{1,2},?)? )?(?P<value>\d{4})'
        return '(?P<value>'+{'nominal':NOM,'name':C.NAME,'year':YEAR,'range':RANGE,'money':MONEY,'measure':MEASURE,'quantity':QTY}[n.value]+')'
    raise ValueError('unknown operator')

def good(s):return C.nominal(s) and not re.search(r'\b(?:it|they|he|she|this|these|those|their|its|his|her)\b',s,re.I)
def vp_splits(s):
    w=s.split()
    for i in range(1,min(17,len(w))):
        subj=' '.join(w[:i]);p=w[i];tail=' '.join(w[i+1:])
        if good(subj) and R.verbword(p):yield subj,p,tail

def plans(q):
    q=q.strip().rstrip('?');out=[]
    if len(q)>260 or C.BLOCK.search(q) or C.EXTRA.search(q):return []
    def add(schema,a,p,aux,t='',d='',prep='',cat='',tree=None):
        if not good(a) or (t and not good(t)) or (cat and not good(cat)):return
        if p and not R.verbword(p):return
        out.append(Plan(schema,a,p,aux,t,d,prep,cat,tree))
    # A conjunctive operator requires both predicates and both objects
    # inside one same-owner assertion, with one shared agent gap.
    m=re.fullmatch(r'Who ('+R.WORD+r') (.+?) and (?:(then|subsequently) )?('+R.WORD+r') (.+)',q,re.I)
    if m and C.finite(m[1]) and C.finite(m[4]) and good(m[2]) and good(m[5]):
        nodes=[gap('name'),role('predicate',m[1]),role('patient',m[2]),literal('and')]
        if m[3]:nodes.append(literal(m[3]))
        nodes.extend([role('predicate2',m[4]),role('patient2',m[5])])
        add('conjoined-agent',m[2],m[1],'did',m[5],d=m[4],tree=seq(*nodes))
    # A dated object gap preserves the year as a mandatory qualifier.
    m=re.fullmatch(r'What (did) (.+) in ('+YEAR+r')',q,re.I)
    if m:
        for a,p,t in vp_splits(m[2]):
            if t:continue
            n=[subject(a),verb(p,'past'),gap('nominal')]
            add('dated-object',a,p,'did',d=m[3],tree=seq(*n,literal('in'),role('date',m[3])))
            add('dated-object',a,p,'did',d=m[3],tree=seq(literal('In'),role('date',m[3]),Node('punct',','),*n))
    # Explicit temporal ranges and year question phrases. A recursive
    # operator embeds the patient and a typed temporal gap in the VP.
    m=re.fullmatch(r'(In which year|In what year|What year|Which year|In what years|In which years|Between which years) (did|does|do) (.+)',q,re.I)
    if m:
        isrange=m[1].lower().endswith('years');mode=C.tense(m[2])
        for a,p,t in vp_splits(m[3]):
            if mode!='past':continue
            children=[subject(a),verb(p,mode)]
            if t:children.append(role('patient',t))
            if not isrange:
                add('active-year',a,p,m[2].lower(),t,tree=seq(literal('In'),gap('year'),Node('punct',','),*children))
            children.extend([literal('from' if isrange else 'in'),gap('range' if isrange else 'year')])
            add('active-range' if isrange else 'active-year',a,p,m[2].lower(),t,tree=seq(*children))
    # Passive complement gaps and location questions. Prepositions are
    # semantic operators; their direction is not dropped.
    m=re.fullmatch(r'(Where|What|Who|In what place|On what street) (is|are|was|were) (.+)',q,re.I)
    if m:
        wh,aux,body=m[1].lower(),m[2].lower(),m[3]
        for a,p,t in vp_splits(body):
            if not R.past_shape(p) and wh=='where':continue
            if wh in ('where','in what place','on what street') and not t:
                preps=('in','at','on','within') if wh=='where' else (('in',) if wh=='in what place' else ('on',))
                add('passive-street' if wh=='on what street' else 'passive-location',a,p,aux,tree=seq(role('subject',a),literal(aux),verb(p,'literal'),choice(*(literal(x) for x in preps)),gap('nominal')))
            elif wh in ('what','who') and re.fullmatch(PREP,t,re.I):
                add('passive-oblique-'+wh,a,p,aux,prep=t.lower(),tree=seq(role('subject',a),literal(aux),verb(p,'literal'),literal(t),gap('name' if wh=='who' else 'nominal')))
    # Active stranded preposition, with exact patient if present.
    m=re.fullmatch(r'(What|Who) (did|does|do) (.+)',q,re.I)
    if m:
        wh,aux=m[1].lower(),m[2].lower()
        for a,p,t in vp_splits(m[3]):
            end=re.fullmatch(r'(?:(.+) )?('+PREP+r')',t,re.I)
            if not end:continue
            patient=end[1] or '';prep=end[2].lower();nodes=[role('subject',a),verb(p,C.tense(aux))]
            if patient:nodes.append(role('patient',patient))
            nodes.extend([literal(prep),gap('name' if wh=='who' else 'nominal')])
            add('active-oblique-'+wh,a,p,aux,patient,prep=prep,tree=seq(*nodes))
    # Quantity and measure operators distinguish money, count and
    # percentage; exact category and time interval are independent roles.
    m=re.fullmatch(r'How much money (did|does|do) (.+)',q,re.I)
    if m:
        for a,p,t in vp_splits(m[2]):
            if t:continue
            add('money',a,p,m[1].lower(),tree=seq(role('subject',a),verb(p,C.tense(m[1])),gap('money')))
    m=re.fullmatch(r'How many (.+?) (did|does|do) (.+)',q,re.I)
    if m:
        for a,p,t in vp_splits(m[3]):
            if t:continue
            add('count-action',a,p,m[2].lower(),cat=m[1],tree=seq(role('subject',a),verb(p,C.tense(m[2])),gap('quantity'),role('category',m[1])))
    m=re.fullmatch(r'How much (did|does|do) (.+) between ('+YEAR+r') and ('+YEAR+r')',q,re.I)
    if m:
        for a,p,t in vp_splits(m[2]):
            if t:continue
            date=m[3]+' and '+m[4]
            add('measure-interval',a,p,m[1].lower(),d=date,tree=seq(role('subject',a),verb(p,C.tense(m[1])),literal('by'),gap('measure'),literal('between'),role('interval',date)))
    # Copular superlative: the type and descriptor must occur literally,
    # and source subject is extracted as one complete nominal.
    m=re.fullmatch(r'(?:What|Which) (.+?) (is|was|are|were) the (.+)',q,re.I)
    if m and good(m[1]) and good(m[3]) and re.search(r'\b(?:largest|smallest|longest|shortest|highest|lowest|oldest|youngest|most|least)\b',m[3],re.I):
        # Only explicit source classification (answer is a type). The
        # type is already the head of the question descriptor.
        if re.search(r'\b'+re.escape(m[1])+r'\b',m[3],re.I):
            add('superlative',m[3],'',m[2],cat=m[1],tree=seq(gap('nominal'),literal(m[2]),literal('the'),role('descriptor',m[3])))
    uniq={core.digest(asdict(p)):p for p in out}
    return [uniq[k] for k in sorted(uniq)][:48]

def fromdict(d):
    def node(x):return Node(x['op'],x['value'],tuple(node(c) for c in x['children']))
    return Plan(**dict(d,tree=node(d['tree'])))

def extract(p,s,v):
    x=s[v.start:v.end]
    m=re.fullmatch(compile_node(p.tree),x,re.I)
    if not m:return None
    val=m['value'];lo,hi=v.start+m.start('value'),v.start+m.end('value')
    if m.groupdict().get('apposition') and not good(m['apposition']):return None
    if p.schema in ('passive-location','passive-street','passive-oblique-what','active-oblique-what','superlative','dated-object') and not good(val):return None
    if (p.schema.endswith('-who') or p.schema=='conjoined-agent') and not C.exact_name(val):return None
    if p.schema=='passive-location' and (not re.search(r'\b[A-Z][a-z]+',C.strip(val)) or re.search(r'\b(?:'+MONTH[3:-1]+r'|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b|\b\d{4}\b',val,re.I)):return None
    if p.schema=='passive-street' and not re.search(r'\b(?:Street|Road|Avenue|Lane|Boulevard|Drive|Way)\b',val):return None
    # Do not treat an incoherent descending interval as a duration.
    if p.schema=='active-range' and int(val[:4])>int(val[-4:]):return None
    if v.date and p.aux in ('is','are','does','do'):return None
    if v.antecedent or v.cause or v.means:return None
    slots={k:(v.start+m.start(k),v.start+m.end(k)) for k,z in m.groupdict().items() if z is not None}
    return dict(plan=asdict(p),view=asdict(v),roles=slots,start=lo,end=hi,value=val)

def proposals(ss,q,book=None):
    b=E.bounds(ss,q)
    if not b:return [],[],[],0
    scope,question,h=b;ps=plans(question);gs=[E.graph(s,i) for i,s in enumerate(ss[:h])]
    if not ps:return [],[],gs,0
    hits=[];seen=set();count=0
    for g in gs:
        if g['malformed']:continue
        i=g['source'];s=ss[i]
        for c in g['claims']:
            if c['owner']!=scope or c['kind']!='plain':continue
            x=s[c['start']:c['end']]
            if C.BLOCK.search(x) or C.EXTRA.search(x) or re.search(r'(?<=[.!?])\s+(?=[A-Z0-9])',x):continue
            for v in C.views(s,c['start'],c['end']):
                if v.path and any(z[0] not in ('discourse','date-front','supplement-tail') for z in v.path):continue
                for p in ps:
                    if book is not None and p.schema not in book:continue
                    count+=1
                    if count>1024:return ps,[],gs,count
                    w=extract(p,s,v)
                    if w is None:continue
                    w.update(source=i,owner=scope,claim=c,digest=g['digest'],pieces=[s[:w['start']],w['value'],s[w['end']:]])
                    k=core.digest(w)
                    if k not in seen:seen.add(k);hits.append(w)
    return ps,hits,gs,count

def fit(root,examples):
    pos=collections.defaultdict(dict);neg=collections.defaultdict(set);stats=collections.Counter()
    for e in examples:
        ps,ws,_,_=proposals(e['sentences'],e['question'])
        stats['examples']+=1;stats['planned']+=bool(ps);stats['candidate_matched']+=bool(ws)
        gold={tuple(x) for x in e['accepted']}
        for w in ws:
            p=w['plan'];k=p['schema'];src=e['sentences'][w['source']]
            if (w['value'],w['source']) not in gold:neg[k].add(e['id']);continue
            pos[k].setdefault(core.digest(src),(e['id'],p['subject'],p['predicate'],src,e.get('origin')=='operator-seed',w['value']))
    learned=[];quarantine=[]
    for k,dd in sorted(pos.items()):
        vals=list(dd.values());subjects={C.norm(x[1]) for x in vals};preds={C.norm(x[2]) for x in vals}
        nat=sum(not x[4] for x in vals)
        if len(vals)<3 or len(subjects)<3 or len({C.norm(x[5]) for x in vals})<3 or (k!='superlative' and len(preds)<3):continue
        if neg[k]:
            quarantine.append(dict(schema=k,supports=[x[0] for x in vals],counterexamples=sorted(neg[k])));continue
        rid=core.digest(k);sources=[x[3] for x in vals[:8]]
        proof=dict(value=rid,citation=0,anchors=list(range(1,len(sources))),key=core.digest([k,[x[0] for x in vals]]))
        r=core.gate(root,[[proof]],'native operator induction',sources,'Induce '+rid)
        if r['answer']==rid:learned.append(Learned(k,rid,tuple(x[0] for x in vals),len(subjects),len(preds),nat))
    stats.update(proposed_schemas=len(pos),counterexample_schemas=len(neg),admitted=len(learned),quarantined=len(quarantine))
    return tuple(learned),dict(stats),quarantine

def relevant(p,b):
    # Same subject alone is deliberately not sufficient to revoke unrelated
    # relationships. Predicate, category and required explicit preposition
    # are considered; negation/uncertainty cannot hide a relevant claim.
    if not re.search(r'(?<!\w)'+re.escape(C.strip(p.subject))+r'(?!\w)',b,re.I):return False
    if p.category and not re.search(r'(?<!\w)'+re.escape(p.category)+r'(?!\w)',b,re.I):return False
    if p.argument and not re.search(r'(?<!\w)'+re.escape(C.strip(p.argument))+r'(?!\w)',b,re.I):return False
    if p.schema=='dated-object' and not re.search(r'(?<!\d)'+re.escape(p.qualifier)+r'(?!\d)',b):return False
    if p.schema=='conjoined-agent' and not re.search(r'\b'+re.escape(p.qualifier)+r'\b',b,re.I):return False
    if p.predicate and not any(C.predmatch(p.predicate,w,'time') or w.lower()==p.predicate.lower() for w in re.findall(R.WORD,b)):return False
    return True

def solve(ss,q,book=None):
    keys={r.schema for r in BOOK} if book is None else book
    ps,ws,gs,count=proposals(ss,q,keys)
    b=E.bounds(ss,q);h=b[2] if b else 0;scope=b[0] if b else []
    if not ws:return [],dict(plans=[asdict(p) for p in ps],witnesses=[],history=[],work=count)
    pool,_,_=R.visible_candidates(ss,q)
    timeline=[];history=[]
    for j in range(h):
        active=[w for w in ws if w['source']<=j];pp={core.digest(w['plan']):fromdict(w['plan']) for w in active}
        veto=set()
        for g in gs[:j+1]:
            i=g['source']
            for c in g['claims']+g['opaque']:
                if c['owner']!=scope:continue
                if any(relevant(p,ss[i][c['start']:c['end']]) for p in pp.values()) and not any(w['source']==i and w['claim']==c for w in active):veto.add(i)
        vals={C.norm(w['value']) for w in active}
        w=min(active,key=lambda w:(w['source'],w['start'],core.digest(w))) if len(vals)==1 and not veto else None
        allowed={(x['source'],x['start'],x['end']) for x in [x for x in pool if x['source']<=j][:CAP]}
        if w and (w['source'],w['start'],w['end']) not in allowed:w=None
        timeline.append([dict(value=w['value'],citation=w['source'],anchors=[],key=core.digest([scope,q,w]))] if w else [])
        history.append(dict(values=sorted(vals),veto=sorted(veto),selected=w))
    return timeline,dict(plans=[asdict(p) for p in ps],witnesses=ws,history=history,work=count)

def restore(w):
    s=''.join(w['pieces'])
    if core.digest(s)!=w['digest'] or s[w['start']:w['end']]!=w['value']:raise ValueError('literal witness')
    if tuple(w['owner'])!=tuple(w['claim']['owner']):raise ValueError('owner')
    g=E.graph(s,w['source'])
    if not any(core.digest(c)==core.digest(w['claim']) for c in g['claims']):raise ValueError('claim')
    p=fromdict(w['plan'])
    for v in C.views(s,w['claim']['start'],w['claim']['end']):
        if core.digest(asdict(v))!=core.digest(w['view']):continue
        z=extract(p,s,v)
        if z and all(core.digest(w[k])==core.digest(z[k]) for k in z):return s
    raise ValueError('operator witness')

def answer(root,ss,q):
    base=C.answer(root,ss,q)
    if base['answer'] is not None or any(t.get('roots') for t in base.get('trace',[])) or base.get('evidence_trace') or base.get('composition_trace') or base.get('transformation') or base.get('referential_hypotheses') or re.search(r'conflict|contradict|ambig|negative|unresolved|invalid|malformed|bound|equivocation|revok|veto',base.get('reason',''),re.I):return base
    timeline,trace=solve(ss,q)
    if not any(timeline):return base
    result=core.gate(root,timeline,'recursive operator proof' if timeline[-1] else 'recursive operator revoked',ss,q)
    result['operator_trace']=trace
    return result

def answer_prompt(root,prompt):
    try:ss,q=core.split_prompt(prompt)
    except ValueError:return C.answer_prompt(root,prompt)
    return answer(root,ss,q)
