"""v0.53: scoped source-span normalization and learned directional equivalence.

Authored frame grammar proposes hypotheses. Corpus labels admit or quarantine
operator transitions. Every answer is a literal span with reversible anchors.
No external model and no change to the native PMR maths.
"""
from dataclasses import dataclass,asdict
import collections,re
import operator_induction as O
import clause_anchoring as C
import relational_induction as R
import contextual_evidence as E
from semantic_investigation import core
from semantic_hypotheses import CAP

BOOK=()
WORD=R.WORD
NP=O.NOM
YEAR=O.YEAR
NUMBER=R.NUM
PERCENT=O.MEASURE
MONTH=O.MONTH
AUX=r'is|are|was|were'
TITLE=r'(?:the )?(?:[A-Z][\w-]* ){0,3}(?:engineer|scientist|physicist|mathematician|historian|professor|doctor|physician|president|king|queen|captain|colonel|general|director|composer|author|writer|quarterback|player|coach|minister|architect|researcher|inventor|artist|actor|singer|poet|lawyer|teacher)'
# Modality and ownership guards apply to entire source record, not just the
# selected clause. Questions with explicit modal or hypothetical language
# are not converted into ordinary factual claims.
BLOCK=C.BLOCK
EXTRA=C.EXTRA
@dataclass(frozen=True)
class Plan:
    kind:str
    anchor:str
    predicate:str=''
    tense:str=''
    other:str=''
    category:str=''
    qualifier:str=''
    prep:str=''
    wh:str=''
@dataclass(frozen=True)
class Rule:
    key:tuple
    id:str
    supports:tuple
    subjects:int
    topics:int
    natural_support:int

def good(s):
    return bool(s and O.good(s) and len(s.split())<=18)
def entity(s):
    return R.entity(s)
def eq(a,b):return C.eq(a,b)
def named(s):return bool(C.exact_name(C.strip(s)))
def word(s):return R.verbword(s)
def qplans(q):
    q=q.strip().rstrip('?');out=set()
    if len(q)>270 or BLOCK.search(q) or EXTRA.search(q):return []
    def emit(kind,a,p='',t='',other='',cat='',d='',prep='',wh=''):
        if good(a) and (not p or word(p)) and (not other or good(other)) and (not cat or good(cat)):
            out.add(Plan(kind,a,p,t,other,cat,d,prep,wh))
    m=re.fullmatch(r'What (?:does|did) (?:the acronym )?([A-Za-z][A-Za-z0-9-]{1,11}) stand for',q,re.I)
    if not m:m=re.fullmatch(r'What is ([A-Za-z][A-Za-z0-9-]{1,11}) short for',q,re.I)
    if m and sum(c.isupper() for c in m[1])>=2:out.add(Plan('acronym',m[1]))
    # Both possessive and of-construction map to one property relation.
    m=re.fullmatch(r'What (is|are|was|were) (.+?)(?:\'s|’s) (.+)',q,re.I)
    if m:emit('property',m[2],t=C.tense(m[1]),cat=m[3])
    m=re.fullmatch(r'What (is|are|was|were) (?:the )?(.+?) of (.+)',q,re.I)
    if m:emit('property',m[3],t=C.tense(m[1]),cat=m[2])
    # Explicit typed name or appositive class. Not a generic analogy.
    m=re.fullmatch(r'What (is|was) (?:the )?name of (?:the )?(.+)',q,re.I)
    if m:emit('name',m[2],t=C.tense(m[1]))
    m=re.fullmatch(r'What (is|are|was|were) (.+)',q,re.I)
    if m:
        # Copular identity is a distinct structure, not an equivalence
        # between arbitrary mentions of the entity.
        label=re.fullmatch(r'(.+?) (?:called|named|known as)',m[2],re.I)
        if label:emit('label',label[1],t=C.tense(m[1]))
        elif not re.search(r"\b(?:of|by|in|at|on|from|to|with|for|called|named|known)\b|['’]s\b",m[2],re.I):emit('definition',m[2],t=C.tense(m[1]))
    m=re.fullmatch(r'(?:How many) (.+?) (are|were|is|was) (.+)',q,re.I)
    if m:
        shell=m[3]
        if not shell.lower().startswith('there '):emit('quantified-subject',shell,t=C.tense(m[2]),cat=m[1])
        else:
            z=re.fullmatch(r'there (in|at|on) (.+)',shell,re.I)
            if z:emit('existential-count',z[2],t=C.tense(m[2]),cat=m[1],prep=z[1].lower())
    m=re.fullmatch(r'(When|In which year|In what year|What year|Which year) (was|were) (.+?) ('+WORD+r')',q,re.I)
    if m and R.past_shape(m[4]):emit('passive-time',m[3],m[4],'past',wh=m[1].lower())
    # Inversion preserves all remaining participants; no dropping preps.
    m=re.fullmatch(r'(What|Who|When|In which year|In what year|What year|Which year|Where|How many .+?) (did|does|do) (.+)',q,re.I)
    if m:
        wh=m[1].lower();t=C.tense(m[2])
        for a,p,tail in O.vp_splits(m[3]):
            if wh.startswith('how many '):
                emit('count',a,p,t,other=tail,cat=m[1][9:],wh=wh)
            elif wh in ('when','in which year','in what year','what year','which year'):
                emit('time',a,p,t,other=tail,wh=wh)
            elif wh=='where':emit('location',a,p,t,other=tail,wh=wh)
            elif not tail:emit('object',a,p,t,wh=wh)
            else:
                mm=re.fullmatch(r'(?:(.+) )?(in|at|on|with|to|from|for|by|of|about|into|under|over|through)',tail,re.I)
                if mm:emit('oblique',a,p,t,other=mm[1] or '',prep=mm[2].lower(),wh=wh)
    # Actor/patient and passive label shells. Explicit by-phrase has a fixed
    # direction; a different patient/actor never matches by word overlap.
    m=re.fullmatch(r'(Who|What) ('+WORD+r') (.+)',q,re.I)
    if m and C.finite(m[2]) and m[2].lower() not in ('was','were','is','are'):
        emit('agent',m[3],m[2],'past',wh=m[1].lower())
    m=re.fullmatch(r'(Who|What) (was|were|is|are) ('+WORD+r') by (.+)',q,re.I)
    if m and R.past_shape(m[3]):emit('patient',m[4],m[3],C.tense(m[2]),wh=m[1].lower())
    m=re.fullmatch(r'(Who|What) (was|were|is|are) ('+WORD+r') (.+)',q,re.I)
    if m and R.past_shape(m[3]) and not m[4].lower().startswith('by '):
        emit('passive-subject',m[4],m[3],C.tense(m[2]),wh=m[1].lower())
    m=re.fullmatch(r'In what (city|country|state|region) (is|was) (.+?) (?:located|situated|based)',q,re.I)
    if m:emit('typed-place',m[3],t=C.tense(m[2]),cat=m[1])
    return sorted(out,key=lambda p:tuple(asdict(p).values()))[:48]

def finite(s,t):
    return word(s) and (R.past_shape(s) if t=='past' else (not R.past_shape(s) and not s.endswith('ing')))
def morph(q,s,t):
    # Noncanonical "did ... received" may bind the EXACT finite form.
    # Do not guess an ambiguous base or map find to found as a base verb.
    if not finite(s,t):return False
    if q.casefold()==s.casefold():return True
    if t=='past' and R.past_shape(q) and q.lower() not in ('found','set','put','read'):return False
    return s.lower() in R.forms(q.lower()) or (q.lower() in R.IR and s.lower() in R.forms(R.IR[q.lower()]))
def lexical_key(q,s,t):
    # Directional, source-surface-specific, tense-specific transformation.
    # No global synonyms, no transitive closure across learned edges.
    return ('morph',) if morph(q,s,t) else ('lexical',q.casefold(),s.casefold())

def patterns(p,pronoun=None):
    a=entity(p.anchor);v='(?P<sv>'+WORD+')';val='(?P<value>'+NP+')';aux=r'(?:was|were)' if p.tense=='past' else r'(?:is|are)'
    # Source anchor is captured separately. Known titles may precede a
    # complete proper name, but are not learned aliases.
    if pronoun:
        anchor=rf'(?P<anchor>{re.escape(pronoun)})'
    else:anchor=rf'(?P<anchor>{a})'
    titled=rf'(?:{TITLE} )?'+anchor if named(p.anchor) and not pronoun else anchor
    adv=r'(?: also| then| subsequently| later| directly| finally| commonly)?'
    subject=titled+adv
    tail=(' '+entity(p.other)) if p.other else ''
    if p.kind=='acronym':return
    if p.kind=='property':
        cat=entity(p.category);a0=anchor;poss=rf'{a0}(?:\'s|’s) {cat}'
        yield 'possessive',rf'{poss} {aux} {val}'
        yield 'of',rf'(?:the )?{cat} of {a0} {aux} {val}'
        yield 'have-property',rf'{a0} (?P<sv>has|had|have) (?:a |an |the )?{cat} of {val}'
        yield 'inverse',rf'{val} {aux} (?:the )?{cat} of {a0}'
    elif p.kind=='name':
        yield 'named',rf'{anchor} {aux} (?:called|named|known as) {val}'

    elif p.kind=='definition':
        yield 'classification',rf'{anchor} {aux} (?P<value>(?:a|an|the) {NP})'
        yield 'numeric-definition',rf'{anchor} {aux} (?P<value>{NUMBER}(?:%| percent)?)'
    elif p.kind=='label':
        yield 'label',rf'{anchor} {aux} (?:also )?(?:called|named|known as) {val}'
    elif p.kind=='quantified-subject':
        num=rf'(?P<value>(?:over |under |more than |less than )?{NUMBER})'
        yield 'quantified-subject',rf'{num} {entity(p.category)} {aux} {anchor}'
    elif p.kind=='existential-count':
        num=rf'(?P<value>(?:over |under |more than |less than )?{NUMBER})'
        yield 'existential-count',rf'There {aux} {num} {entity(p.category)} {re.escape(p.prep)} {anchor}'
    elif p.kind=='passive-time':
        date=(rf'(?:(?:{MONTH})(?: \d{{1,2}},?)? )?(?P<value>{YEAR})' if 'year' in p.wh else rf'(?P<value>(?:{MONTH}(?: \d{{1,2}},?)? )?{YEAR})')
        yield 'passive-time-tail',rf'{anchor} {aux} {v} in {date}'
        yield 'passive-time-front',rf'In {date}, {anchor} {aux} {v}'
    elif p.kind=='typed-place':
        yield 'typed-place',rf'{anchor} {aux} (?:located |situated |based )?in (?:the )?{re.escape(p.category)} of {val}'
    elif p.kind=='object':
        yield 'active-object',rf'{subject} {v} {val}'
        yield 'object-dated',rf'{subject} {v} {val} in {YEAR}'
        # Exact fronted date is inherited as a separate explicit view. No
        # extra unbound trailing clause becomes part of the answer.
    elif p.kind=='oblique':
        yield 'active-oblique',rf'{subject} {v}{tail} {re.escape(p.prep)} {val}'
    elif p.kind=='time':
        # Year vs When remains typed; literal year projection only for
        # year questions. A month/precise day remains intact for "When".
        date=(rf'(?:(?:{MONTH})(?: \d{{1,2}},?)? )?(?P<value>{YEAR})' if 'year' in p.wh else rf'(?P<value>(?:{MONTH}(?: \d{{1,2}},?)? )?{YEAR})')
        yield 'time-tail',rf'{subject} {v}{tail} in {date}'
        yield 'time-front',rf'In {date}, {subject} {v}{tail}'
        # Explicit same-record factive "in YEAR when [event]" child.
        # Matrix prefix cannot carry hypothetical or negative operators.
        yield 'time-when',rf'(?P<matrix>[^,;.!?]{{5,150}}) in {date} when {subject} {v}{tail}'
        if tail:yield 'time-when-modified',rf'(?P<matrix>[^,;.!?]{{5,150}}) in {date} when {subject} {v}{tail} (?:containing|including|consisting of) (?P<modifier>[^;.!?]{{1,160}})'
    elif p.kind=='count':
        cat=entity(p.category)
        number=rf'(?P<value>(?:over |under |more than |less than )?{NUMBER})'
        yield 'count',rf'{subject} {v} {number} {cat}{tail}'
    elif p.kind=='location':
        yield 'location',rf'{subject} {v}{tail} (?:in|at|on|within) {val}'
    elif p.kind=='agent':
        yield 'agent-active',rf'{val}{adv} {v} {anchor}'
        yield 'agent-passive',rf'{anchor} was {v} by {val}'
    elif p.kind=='patient':
        yield 'patient-active',rf'{subject} {v} {val}'
        yield 'patient-passive',rf'{val} {aux} {v} by {anchor}'
    elif p.kind=='passive-subject':
        yield 'passive-subject',rf'{val} {aux} {v} {anchor}'

def antecedent(ss,g,scope,p,i):
    """Only explicit, sole subject introduction in immediately preceding record.
    Human pronouns require explicit human typing; no gender guessed from name.
    'It' uses explicit nonhuman type. No crossing ownership or competing names.
    This is intentionally constrained, not full coreference."""
    if i<=0 or not named(p.anchor) or p.kind not in ('time','count','object','oblique','location'):return []
    prev=g[i-1]
    if prev['malformed']:return []
    out=[]
    for c in prev['claims']:
        if c['owner']!=scope or c['kind']!='plain':continue
        x=ss[i-1][c['start']:c['end']]
        if BLOCK.search(x) or EXTRA.search(x):continue
        # Explicit identity introduction with no other nominal participant.
        m=re.fullmatch(rf'(?P<name>{entity(p.anchor)}) (?:is|was) (?:a|an) (?P<type>man|woman|person|engineer|scientist|author|artist|teacher|company|organization|building|machine|device|city|programme|program|institution|museum)',x,re.I)
        if not m:continue
        typ=m['type'].lower()
        pro=['he'] if typ=='man' else ['she'] if typ=='woman' else ['it'] if typ in ('company','organization','building','machine','device','city','programme','program','institution','museum') else []
        for z in pro:
            out.append((z,dict(source=i-1,claim=c,span=(c['start']+m.start('name'),c['start']+m.end('name')),type=typ,digest=prev['digest'])))
    return out

def acronym_pairs(s,start,end):
    # Explicit parenthetical designation with exact initials. A match is
    # not globally valid outside this original owner and record.
    text=s[start:end]
    for m in re.finditer(r'\((?:or )?([A-Za-z][A-Za-z0-9]{1,11})\)',text):
        ab=m[1]
        if sum(c.isupper() for c in ab)<2:continue
        ws=list(re.finditer(r"[A-Za-z][A-Za-z0-9-]*",text[:m.start()]))
        cand=[]
        for n in range(2,min(12,len(ws))+1):
            part=ws[-n:]
            if not re.fullmatch(r'\s*',text[part[-1].end():m.start()]):continue
            z=text[part[0].start():part[-1].end()]
            if not re.fullmatch(r'[A-Za-z0-9-]+(?: [A-Za-z0-9-]+)*',z):continue
            if ''.join(w[0][0] for w in part).casefold()==ab.casefold():cand.append((start+part[0].start(),start+part[-1].end()))
        if len(cand)==1:
            lo,hi=cand[0];yield ab,(start+m.start(1),start+m.end(1)),lo,hi

def raw_extract(p,s,v,pronoun=None):
    x=s[v.start:v.end]
    if p.kind=='acronym':
        if pronoun:return
        for ab,short,lo,hi in acronym_pairs(s,v.start,v.end):
            if ab!=p.anchor:continue
            yield dict(plan=asdict(p),key=('acronym','parenthetical','literal','structural'),view=asdict(v),roles={'anchor':short,'value':(lo,hi)},start=lo,end=hi,value=s[lo:hi],source_predicate='')
        return
    for variant,pat in patterns(p,pronoun):
        m=re.fullmatch(pat,x,re.I)
        if not m:continue
        val=m['value'];sv=m.groupdict().get('sv','')
        if p.kind in ('property','object','oblique','location','agent','patient','passive-subject','name','typed-place','definition','label') and not good(val):continue
        if p.wh=='who' and not named(val):continue
        if p.kind in ('location','typed-place') and (not re.search(r'\b[A-Z][a-z]+',C.strip(val)) or re.search(r'\b\d{4}\b',val)):continue
        if p.kind in ('property','name') and variant=='have-property':
            if sv.lower() not in (('had',) if p.tense=='past' else ('has','have')):continue
        if p.kind=='time' and variant.startswith('time-when'):
            matrix=m['matrix']
            if m.groupdict().get('modifier') and (C.compound_nominal(m['modifier']) or re.search(r'\b(?:that|who|which|when|where|while|because)\b',m['modifier'],re.I)):continue
            if not any(C.finite(t) for t in re.findall(WORD,matrix)) or re.search(r'\b(?:if|unless|before|after|until|while|would|could|might)\b',matrix,re.I):continue
        if p.kind=='name' and not named(val):continue
        if p.predicate:
            if p.predicate.lower()=='found' and sv.lower()=='found' and p.kind not in ('agent','patient','passive-subject','passive-time'):continue
            if not finite(sv,p.tense):continue
            lk=lexical_key(p.predicate,sv,p.tense)
        else:lk=('structural',)
        # A context-derived pronoun is a separately admitted transformation.
        key=(p.kind,variant,'anaphora' if pronoun else 'literal')+lk
        slots={k:(v.start+m.start(k),v.start+m.end(k)) for k,z in m.groupdict().items() if z is not None}
        yield dict(plan=asdict(p),key=key,view=asdict(v),roles=slots,start=slots['value'][0],end=slots['value'][1],value=val,source_predicate=sv)

def normalized_views(s,start,end):
    """Preserve owner, exact offsets and explicit clause-boundary path.
    No arbitrary middle-substring match; each new view is a contiguous
    complete independently delimited clause or a factual matrix."""
    seen=set()
    for v in C.views(s,start,end):
        if v.path and any(z[0] not in ('discourse','date-front','supplement-tail') for z in v.path):continue
        key=(v.start,v.end)
        if key not in seen:seen.add(key);yield v
        x=s[v.start:v.end]
        # Semicolons mark independent clause boundaries; conjunctions and
        # arbitrary commas do not. Preserve boundaries in witness paths.
        if ';' in x:
            a=v.start
            for m in list(re.finditer(r';',x))[:6]+[None]:
                b=v.start+m.start() if m else v.end
                for u in C.views(s,a,b,path=v.path+(('semicolon',v.start,v.end),)):
                    if (u.start,u.end) not in seen and all(z[0] in ('discourse','date-front','supplement-tail','semicolon') for z in u.path):
                        seen.add((u.start,u.end));yield u
                a=b+1
        # A trailing explicit nonfinite supplement is not part of the
        # matrix answer. Never remove an arbitrary restrictive modifier.
        for m in list(re.finditer(r', (?:including|consisting of|comprising|followed by) ',x,re.I))[:3]:
            if m.start()<8:continue
            for u in C.views(s,v.start,v.start+m.start(),path=v.path+(('nonfinite-supplement',v.start,v.end),)):
                if (u.start,u.end) not in seen and all(z[0] in ('discourse','date-front','supplement-tail','nonfinite-supplement') for z in u.path):
                    seen.add((u.start,u.end));yield u

def proposals(ss,q,book=None):
    b=E.bounds(ss,q)
    if not b:return [],[],[],0
    scope,question,h=b;ps=qplans(question);gs=[E.graph(s,i) for i,s in enumerate(ss[:h])]
    if not ps:return ps,[],gs,0
    ws=[];seen=set();n=0
    for i,s in enumerate(ss[:h]):
        g=gs[i]
        if g['malformed']:continue
        for c in g['claims']:
            if c['kind']!='plain' or c['owner']!=scope:continue
            text=s[c['start']:c['end']]
            if BLOCK.search(text) or EXTRA.search(text) or re.search(r'(?<=[.!?])\s+(?=[A-Z0-9])',text):continue
            for v in normalized_views(s,c['start'],c['end']):
                for p in ps:
                    if v.date and p.tense=='present':continue
                    # A time answer cannot be inferred from an unrelated date
                    # outside the factive pattern; date-front full view handles it.
                    if p.kind in ('time','passive-time') and v.date:continue
                    for pro,anchor in [(None,None)]+antecedent(ss,gs,scope,p,i):
                        n+=1
                        if n>2048:return ps,[],gs,n
                        for w in raw_extract(p,s,v,pro):
                            if any(z[0]=='semicolon' for z in v.path):
                                outside=s[c['start']:v.start]+' '+s[v.end:c['end']]
                                if relevant(p,outside,{tuple(w['key'])},pro):continue
                            if book is not None and tuple(w['key']) not in book:continue
                            w.update(source=i,owner=scope,claim=c,digest=g['digest'],anchor=anchor,pronoun=pro,pieces=[s[:w['start']],w['value'],s[w['end']:]],question=question)
                            k=core.digest(w)
                            if k not in seen:seen.add(k);ws.append(w)
    return ps,ws,gs,n

def fit(root,examples):
    pos=collections.defaultdict(dict);neg=collections.defaultdict(set);stats=collections.Counter()
    for e in examples:
        q=e['question'];ss=e['sentences'];ps,ws,_,_=proposals(ss,q)
        stats['examples']+=1;stats['planned']+=bool(ps);stats['candidate_matched']+=bool(ws)
        gold={tuple(x) for x in e['accepted']}
        for w in ws:
            k=tuple(w['key']);src=ss[w['source']]
            if (w['value'],w['source']) not in gold:neg[k].add(e['id']);continue
            p=w['plan'];pos[k].setdefault(core.digest(src),(e['id'],p['anchor'],w['value'],e.get('title','synthetic'),src,e.get('origin','human')=='human'))
    learned=[];quarantine=[];insufficient=[]
    for k,dd in sorted(pos.items()):
        vals=list(dd.values());subjects={C.norm(x[1]) for x in vals};topics={x[3] for x in vals};nat=sum(x[5] for x in vals)
        if len(vals)<3 or len(subjects)<3 or len({C.norm(x[2]) for x in vals})<3:
            insufficient.append(dict(key=k,supports=len(vals),natural=nat));continue
        if neg.get(k):
            quarantine.append(dict(key=k,supports=[x[0] for x in vals],counterexamples=sorted(neg[k])));continue
        # Natural lexical equivalences require three natural sources and
        # two article topics. Synthetic inputs cannot authorize synonyms.
        if k[3]=='lexical' and (nat<3 or len({x[3] for x in vals if x[5]})<2):
            insufficient.append(dict(key=k,supports=len(vals),natural=nat));continue
        rid=core.digest(k);sources=[x[4] for x in vals[:8]]
        proof=dict(value=rid,citation=0,anchors=list(range(1,len(sources))),key=core.digest([k,[x[0] for x in vals]]))
        r=core.gate(root,[[proof]],'native normalization induction',sources,'Induce '+rid)
        if r['answer']==rid:learned.append(Rule(k,rid,tuple(x[0] for x in vals),len(subjects),len(topics),nat))
    stats.update(proposed=len(pos),counterexample_keys=len(neg),admitted=len(learned),quarantined=len(quarantine),insufficient=len(insufficient),natural_only=sum(r.natural_support==len(r.supports) for r in learned),lexical_admitted=sum(r.key[3]=='lexical' for r in learned))
    return tuple(learned),dict(stats),quarantine,insufficient

def relevant(p,b,keys,pro=None):
    anchor=bool(re.search(r'(?<!\w)'+re.escape(C.strip(p.anchor))+r'(?!\w)',b,re.I))
    if pro:anchor|=bool(re.match(re.escape(pro)+r'\b',b,re.I))
    if not anchor:return False
    if p.category and not re.search(r'(?<!\w)'+re.escape(p.category)+r'(?!\w)',b,re.I):return False
    if p.other and not re.search(r'(?<!\w)'+re.escape(C.strip(p.other))+r'(?!\w)',b,re.I):return False
    if p.predicate:
        return any(morph(p.predicate,w,p.tense) or R.morph(p.predicate,w) or p.predicate.casefold()==w.casefold() or any(k[0]==p.kind and k[3]=='lexical' and k[4:]==(p.predicate.casefold(),w.casefold()) for k in keys) for w in re.findall(WORD,b))
    return True

def solve(ss,q,keys=None):
    keys={tuple(r.key) for r in BOOK} if keys is None else keys
    ps,ws,gs,work=proposals(ss,q,keys);b=E.bounds(ss,q);h=b[2] if b else 0;scope=b[0] if b else ()
    trace=dict(plans=[asdict(p) for p in ps],witnesses=ws,history=[],work=work)
    if not ws:return [],trace
    pool,_,_=R.visible_candidates(ss,q);timeline=[]
    for j in range(h):
        act=[w for w in ws if w['source']<=j];veto=set()
        for i,g in enumerate(gs[:j+1]):
            for c in g['claims']+g['opaque']:
                if c['owner']!=scope:continue
                for w in act:
                    p=Plan(**w['plan'])
                    if w.get('anchor') and i==w['anchor']['source'] and c==w['anchor']['claim']:continue
                    if relevant(p,ss[i][c['start']:c['end']],keys,w.get('pronoun')) and not any(z['source']==i and z['claim']==c for z in act):veto.add(i)
        vals={C.norm(w['value']) for w in act}
        w=min(act,key=lambda w:(w['source'],w['start'],core.digest(w))) if len(vals)==1 and not veto else None
        allowed={(x['source'],x['start'],x['end']) for x in [x for x in pool if x['source']<=j][:CAP]}
        if w and (w['source'],w['start'],w['end']) not in allowed:w=None
        timeline.append([dict(value=w['value'],citation=w['source'],anchors=[w['anchor']['source']] if w.get('anchor') else [],key=core.digest([scope,q,w]))] if w else [])
        trace['history'].append(dict(values=sorted(vals),veto=sorted(veto),selected=w))
    return timeline,trace

def restore(w,ss):
    i=w['source'];s=ss[i]
    if ''.join(w['pieces'])!=s or core.digest(s)!=w['digest'] or s[w['start']:w['end']]!=w['value']:raise ValueError('literal witness')
    p=Plan(**w['plan'])
    if p not in qplans(w['question']):raise ValueError('query plan')
    g=E.graph(s,i)
    if tuple(w['owner'])!=tuple(w['claim']['owner']) or not any(core.digest(c)==core.digest(w['claim']) for c in g['claims']):raise ValueError('claim ownership')
    if w.get('anchor'):
        gs=[E.graph(x,j) for j,x in enumerate(ss[:i+1])]
        if not any(pro==w['pronoun'] and core.digest(a)==core.digest(w['anchor']) for pro,a in antecedent(ss,gs,tuple(w['owner']),p,i)):raise ValueError('antecedent')
    for v in normalized_views(s,w['claim']['start'],w['claim']['end']):
        if core.digest(asdict(v))!=core.digest(w['view']):continue
        for x in raw_extract(p,s,v,w.get('pronoun')):
            if all(core.digest(x[k])==core.digest(w[k]) for k in x):return s
    raise ValueError('normalization witness')

def answer(root,ss,q):
    base=O.answer(root,ss,q)
    if base['answer'] is not None or any(t.get('roots') for t in base.get('trace',[])) or base.get('evidence_trace') or base.get('composition_trace') or base.get('transformation') or base.get('referential_hypotheses') or re.search(r'conflict|contradict|ambig|negative|unresolved|invalid|malformed|bound|equivocation|revok|veto',base.get('reason',''),re.I):return base
    timeline,tr=solve(ss,q)
    if not any(timeline):return base
    result=core.gate(root,timeline,'normalized contextual proof' if timeline[-1] else 'normalized contextual revoked',ss,q)
    result['normalization_trace']=tr;return result

def answer_prompt(root,prompt):
    try:ss,q=core.split_prompt(prompt)
    except ValueError:return O.answer_prompt(root,prompt)
    return answer(root,ss,q)
