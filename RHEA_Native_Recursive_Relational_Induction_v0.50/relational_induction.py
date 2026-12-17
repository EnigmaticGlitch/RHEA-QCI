"""Native RHEA v0.50: contrastive relational operator induction.
The grammar proposes typed frames; supervised evidence decides which
operator transitions may transfer. No retrieval score grants support.
"""
import re,collections
from dataclasses import dataclass,asdict
import contextual_evidence as E
from semantic_investigation import core,prev as H,grammar

# These are morphological forms, not a thesaurus. Lexical substitutions
# must survive independently repeated labeled support and negative checks.
IRREG={
 'be':['am','is','are','was','were','been'],
 'build':['built'],'buy':['bought'],'write':['wrote','written'],
 'find':['found'],'make':['made'],'take':['took','taken'],'give':['gave','given'],
 'hold':['held'],'lead':['led'],'grow':['grew','grown'],'begin':['began','begun'],
 'become':['became'],'know':['knew','known'],'say':['said'],'sell':['sold'],
 'bring':['brought'],'send':['sent'],'teach':['taught'],'run':['ran'],
 'win':['won'],'lose':['lost'],'meet':['met'],'leave':['left'],'set':['set'],
 'put':['put'],'read':['read'],'ride':['rode','ridden'],'eat':['ate','eaten'],
 'bear':['bore','borne','born'],'see':['saw','seen'],'go':['went','gone'],
 'draw':['drew','drawn'],'pay':['paid'],'choose':['chose','chosen'],'come':['came'],
 'spend':['spent'],'speak':['spoke','spoken'],'do':['did','done'],
 'have':['has','had'],'keep':['kept'],'fall':['fell','fallen'],'rise':['rose','risen'],
 'sing':['sang','sung'],'stand':['stood'],'get':['got','gotten']
}
IR={v:k for k,vs in IRREG.items() for v in vs}
# found can also be a base verb. Explicit directional morphology handles
# that ambiguity; no global alias replacement is used.
WORD=r"[A-Za-z][A-Za-z-]{1,30}"
NP=r"[^,;:!?“”‘’\[\]{}()]{1,160}?"
DATE=r"(?:\d{4}(?:[–-]\d{2,4}|s)?|(?:January|February|March|April|May|June|July|August|September|October|November|December)(?: \d{1,2},)? \d{4})"
NUM=r"(?:\d[\d,]*(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?: (?:hundred|thousand|million|billion))?"
BLOCK=re.compile(H.BLOCK+'|'+grammar.MODAL+r"|\b(?:not|never|no|without|false|fictional|suppose|imagine|rumou?red|denies|denied|retracted|supersedes|correction|instead|alternative account|disputed|failed to|attempted|intended|planned|expected|proposed|possible|perhaps|approximately|about|alleged|would|only if|unless|except|rather than|whether)\b",re.I)
BADARG=re.compile(r"\b(?:who|which|that|when|where|while|because|if|whether|is|are|was|were|been|will|did|does|do|has|have|had|not|never|no|but|although)\b",re.I)
# Predicate positions are syntactic slots, not inferred from capitalization.
CLOSED=set("the a an of for to in on at by as from with and or but is are was were be been being do does did has have had what who where when why which how whose that this these those it they he she we you his her their its there then also only most more much many any all some first last next other year years type kind name term called".split())
BOOK=()

@dataclass(frozen=True)
class Query:
    op:str
    subject:str
    predicate:str=''
    tail:str=''
    answer_type:str=''
    tense:str='past'
@dataclass(frozen=True)
class Rule:
    key:tuple
    id:str
    supports:tuple
    distinct_anchors:int
    distinct_predicates:int
    corpus_support:int

def norm(s):return " ".join(s.casefold().split())
def phrase(s):
    return bool(s and len(s)<=160 and len(s.split())<=20 and re.fullmatch(r"[\w][\w .&'’–-]*",s,re.UNICODE) and not BADARG.search(s) and not BLOCK.search(s))
def noun(s):return phrase(s) and bool(H.lexical(H.qt(s)))
def strip_article(s):return re.sub(r"^(?:the|a|an)\s+","",s,flags=re.I)
def entity(s):
    # Definite article and case are grammatical envelopes; all remaining
    # lexical arguments are fixed. No synonym or fuzzy entity matching.
    x=strip_article(s);return r"(?:the )?"+re.escape(x)
def verbword(s):return bool(re.fullmatch(WORD,s) and s.lower() not in CLOSED)
def past_shape(s):return verbword(s) and (s.lower() in IR or s.lower().endswith(('ed','en','wn','nt','lt','pt','rt','st')))
def forms(base):
    b=base.lower();f={b}
    if b in IRREG:f.update(IRREG[b])
    if b.endswith('e'):f.update([b+'d',b+'s',b[:-1]+'ing'])
    elif b.endswith('y') and len(b)>2 and b[-2] not in 'aeiou':f.update([b[:-1]+'ied',b[:-1]+'ies',b+'ing'])
    else:
        f.update([b+'ed',b+'s',b+'ing'])
        if re.search(r'[^aeiou][aeiou][^aeiouwxy]$',b) and len(b)<=7:f.update([b+b[-1]+'ed',b+b[-1]+'ing'])
    if b.endswith(('s','x','ch','sh','o')):f.add(b+'es')
    return f
def roots(w):
    w=w.lower();r={w}
    if w in IR:r.add(IR[w])
    if w.endswith('ied'):r.add(w[:-3]+'y')
    if w.endswith('ed'):
        r.update([w[:-2],w[:-1]])
        if len(w)>4 and w[-3]==w[-4]:r.add(w[:-3])
    if w.endswith('ies'):r.add(w[:-3]+'y')
    if w.endswith('es'):r.update([w[:-2],w[:-1]])
    if w.endswith('s'):r.add(w[:-1])
    return {z for z in r if len(z)>=2}
def morph(q,s):
    return any(q.lower() in forms(b) and s.lower() in forms(b) for b in roots(q)|roots(s))
def key_for(q,op,sv):
    if not q.predicate:return (q.op,op,'structural','','')
    # Resolve the irregular "found" according to its grammatical slot.
    if q.predicate.lower()=='found' and q.op in ('agent','time-passive'):
        equivalent=sv.lower() in forms('find')
    elif q.predicate.lower()=='found':
        equivalent=sv.lower() in forms('found')
    elif sv.lower()=='found':
        equivalent=q.predicate.lower() in forms('find')
    else:equivalent=morph(q.predicate,sv)
    if equivalent:return (q.op,op,'morphology','','')
    # Specific directional lexical transition, conditioned on both operators.
    return (q.op,op,'lexical',q.predicate.lower(),sv.lower())
def parse(question):
    q=question.strip().rstrip('?').strip()
    if not q or len(q)>240 or BLOCK.search(q):return []
    plans=[]
    def add(op,subject,pred='',tail='',typ='',tense='past'):
        if noun(subject) and (not pred or verbword(pred)) and (not tail or phrase(tail)) and (not typ or phrase(typ)):
            plans.append(Query(op,subject,pred,tail,typ,tense))
    m=re.fullmatch(r"(When|What year|In what year) (was|were) (.+)",q,re.I)
    if m:
        w=m[3].split()
        for i in range(1,min(len(w),18)):
            if past_shape(w[i]):add('time-passive',' '.join(w[:i]),w[i],' '.join(w[i+1:]),'year' if m[1].lower()!='when' else 'date')
    m=re.fullmatch(r"(When|What year|In what year) did (.+)",q,re.I)
    if m:
        w=m[2].split()
        for i in range(1,min(len(w),18)):add('time-active',' '.join(w[:i]),w[i],' '.join(w[i+1:]),'year' if m[1].lower()!='when' else 'date')
    m=re.fullmatch(r"Who ("+WORD+r") (.+)",q,re.I)
    if m and past_shape(m[1]):add('agent',m[2],m[1])
    m=re.fullmatch(r"(?:What|Which|Who)(?: (.+?))? (did|does|do) (.+)",q,re.I)
    if m:
        typ=m[1] or '';w=m[3].split()
        for i in range(1,min(len(w),18)):
            add('object',' '.join(w[:i]),w[i],' '.join(w[i+1:]),typ,'past' if m[2].lower()=='did' else 'present')
    m=re.fullmatch(r"(?:What|Who) (is|was|are|were) (the .+)",q,re.I)
    if m and not re.search(r"\b(?:called|named|known as|name of|name for)\b",m[2],re.I):add('descriptor',m[2],tense='past' if m[1].lower() in ('was','were') else 'present')
    m=re.fullmatch(r"(?:What|Who) (?:is|was|are|were) (.+?) (?:called|named|known as)",q,re.I)
    if m:add('label',m[1],tense='any')
    m=re.fullmatch(r"(.+?) (?:is|are|was|were) known by what (?:other )?name",q,re.I)
    if m:add('label',m[1],tense='any')
    m=re.fullmatch(r"What (?:is|was) the (?:name|term) (?:for|of|given to) (.+)",q,re.I)
    if m:add('label',m[1],tense='any')
    m=re.fullmatch(r"How many (.+?) (are|were) (?:there )?(in|at|on) (.+)",q,re.I)
    if m:add('count-location',m[4],tail=m[3],typ=m[1],tense='past' if m[2].lower()=='were' else 'present')
    m=re.fullmatch(r"Where (is|was|are|were) (.+?) (located|situated|based)",q,re.I)
    if m:add('location',m[2],m[3],tense='past' if m[1].lower() in ('was','were') else 'present')
    m=re.fullmatch(r"Where (is|was|are|were) ([A-Z][\w .&'’–-]+)",q)
    if m:add('location',m[2],tense='past' if m[1].lower() in ('was','were') else 'present')
    m=re.fullmatch(r"(?:What|Who) (is|was|are|were) ([A-Z][\w .&'’–-]+)",q)
    if m:add('definition',m[2],tense='past' if m[1].lower() in ('was','were') else 'present')
    m=re.fullmatch(r"What (is|was) the (.+?) of (.+)",q,re.I)
    if m:add('attribute',m[3],tail=m[2],tense='past' if m[1].lower()=='was' else 'present')
    # De-duplicate identical interpretations. The source must resolve the
    # predicate/argument split; contradictory bindings are never voted on.
    return sorted(set(plans),key=lambda p:(p.op,p.subject,p.predicate,p.tail,p.answer_type,p.tense))[:40]

def views(text,offset,depth=0,trail=()):
    """Recursively decompose explicitly bounded grammatical adjuncts.
    Return source slices with offsets and a reconstruction path.
    """
    yield text,offset,trail
    if depth>=2:return
    # A fronted explicit time/place-like date and punctuation is separable.
    # The time is preserved in the path, and time questions use full views.
    m=re.match(rf"(?:In|On|During) ({DATE}),\s+",text,re.I)
    if m:yield from views(text[m.end():],offset+m.end(),depth+1,trail+(('date-front',m[1]),))
    m=re.match(r"(?:In|At) ((?:the )?[A-Z][\w'’.-]*(?: (?:[A-Z][\w'’.-]*|of|the|and)){0,6}),\s+",text)
    if m:yield from views(text[m.end():],offset+m.end(),depth+1,trail+(('location-front',m[1]),))
    # Explicit supplementary tail after comma. Reject conditional,
    # negative and contrastive text at the encompassing claim before views.
    for m in re.finditer(r",\s*(?:when|where|which|including|such as|and again)\b",text,re.I):
        if m.start()>12:
            yield from views(text[:m.start()].rstrip(),offset,depth+1,trail+(('supplement',offset+m.start()),))

def value_ok(v,q,kind):
    if v!=v.strip() or len(v)>160 or BLOCK.search(v):return False
    if kind=='date':return bool(re.fullmatch(r'\d{4}' if q.answer_type=='year' else DATE,v,re.I))
    if kind=='count':return bool(re.fullmatch(NUM,v,re.I))
    if kind=='attribute' and re.fullmatch(r'\d[\d,.%]*',v):return True
    if not noun(v):return False
    if kind=='location':return bool(re.fullmatch(r"(?:the )?[A-Z][\w'’.-]*(?: (?:[A-Z][\w'’.-]*|of|the|de|van|von|da)){0,7}",v))
    if kind=='agent':return bool(re.fullmatch(r"(?:the )?[A-Z][\w'’.-]*(?: (?:[A-Z][\w'’.-]*|of|the|de|van|von|da)){0,7}",v))
    if q.answer_type and q.op=='object':
        # A type asked for must occur as an explicit lexical head in answer.
        if not re.search(r"(?<!\w)"+re.escape(strip_article(q.answer_type))+r"s?(?!\w)",v,re.I):return False
    # Reject clauses and obvious new predicates in a free nominal slot.
    if any(past_shape(w) for w in re.findall(r"[a-z]+",v) if w in grammar.PAST):return False
    return len(v.split())<=16 and not re.search(r"\b(?:in|on|during) \d{4}\b",v,re.I)

def source_matches(q,text,offset):
    """Enumerate relation frames without gold or a learned book.
    Every operator fixes its argument order and exposes one answer slot.
    """
    sub=entity(q.subject);tail=(' '+re.escape(q.tail)) if q.tail else ''
    ans=f"(?P<a>{NP})";dt=f"(?P<a>{DATE})";num=f"(?P<a>{NUM})";sv=f"(?P<v>{WORD})";patterns=[]
    def add(op,p,kind,full=True):patterns.append((op,p,kind,full))
    if q.op=='time-passive':
        p=f"{sub} (?:was|were) {sv}{tail}"
        add('passive-date-tail',f"{p} (?:in|on|during) {dt}",'date')
        add('passive-date-front',f"(?:In|On|During) {dt},? {p}",'date')
        if not q.tail:
            add('passive-by-date',f"{p} by (?P<agent>{NP}) (?:in|on|during) {dt}",'date')
            add('appositive-date',f"{sub}, {sv} (?:in|on|during) {dt}, .+",'date')
        p=f"(?P<agent>{NP}) {sv} {sub}{tail}"
        add('active-date-tail',f"{p} (?:in|on|during) {dt}",'date')
        add('active-date-front',f"(?:In|On|During) {dt},? {p}",'date')
    elif q.op=='time-active':
        p=f"{sub} {sv}{tail}"
        add('active-date-tail',f"{p} (?:in|on|during) {dt}",'date')
        add('active-date-front',f"(?:In|On|During) {dt},? {p}",'date')
    elif q.op=='agent':
        add('active-agent',f"{ans} {sv} {sub}",'agent')
        add('passive-agent',f"{sub} (?:was|were) {sv} by {ans}",'agent')
        add('passive-dated-agent',f"{sub} (?:was|were) {sv} by {ans} (?:in|on|during) {DATE}",'agent')
        add('appositive-agent',f"{sub}, {sv} by {ans}, .+",'agent')
        add('active-dated-agent',f"{ans} {sv} {sub} (?:in|on|during) {DATE}",'agent')
    elif q.op=='object':
        add('active-object',f"{sub} {sv} {ans}{tail}",'object')
        add('passive-object',f"{ans} (?:was|were|is|are) {sv} by {sub}{tail}",'object')
        add('nominal-object',f"(?:.+, )?(?:with )?the {sv} of {ans} by {sub}{tail}",'object')
        if not q.tail:
            add('active-dated-object',f"{sub} {sv} {ans} (?:in|on|during) {DATE}",'object')
    elif q.op=='descriptor':
        c='(?:was|were)' if q.tense=='past' else '(?:is|are)'
        add('descriptor-inverse',f"{sub} {c} {ans}",'label')
        add('descriptor-direct',f"{ans} {c} {sub}",'label')
        if q.tense=='present':add('descriptor-apposition',f"{ans}, {sub}, .+",'label')
    elif q.op=='label':
        add('label-copula',f"{sub} (?:is|are|was|were) (?:also )?(?:known as|called|named) {ans}",'label')
        add('label-apposition',f"{sub}, (?:also )?(?:known as|called|named) {ans}, .+",'label')
        add('label-reduced',f"{sub} (?:known as|called|named) {ans}",'label')
    elif q.op=='count-location':
        c='were' if q.tense=='past' else 'are';prep=re.escape(q.tail);typ=re.escape(q.answer_type)
        add('count-existential',f"There {c} {num} {typ} {prep} {sub}",'count')
        add('count-front',f"{prep} {sub}, there {c} {num} {typ}",'count')
    elif q.op=='location':
        c='(?:was|were)' if q.tense=='past' else '(?:is|are)'
        if q.predicate:
            add('location-copula-predicate',f"{sub} {c} {sv} (?:in|at|on) {ans}",'location')
        else:
            add('location-copula',f"{sub} {c} (?:in|at|on) {ans}",'location')
            add('location-described',f"{sub} {c} (?:located|situated|based) (?:in|at|on) {ans}",'location')
    elif q.op=='definition':
        c='(?:was|were)' if q.tense=='past' else '(?:is|are)'
        add('definition-copula',f"{sub} {c} {ans}",'label')
        # A bare appositive need not define the entity.
    elif q.op=='attribute':
        c='was' if q.tense=='past' else 'is';a=re.escape(q.tail)
        add('attribute-possessive',f"{sub}(?:'s|’s) {a} {c} {ans}",'attribute')
        add('attribute-of',f"(?:The )?{a} of {sub} {c} {ans}",'attribute')
        add('attribute-with',f"{sub} {'had' if q.tense=='past' else 'has'} (?:a|an|the) {a} of {ans}",'attribute')
    if not patterns:return
    for view,off,path in views(text,offset):
        if (q.op.startswith('time-') or q.tense=='present') and any(x[0]=='date-front' for x in path):continue
        if any(x[0]=='location-front' for x in path) and q.op not in ('agent','time-active','time-passive'):continue
        for op,p,k,_ in patterns:
            m=re.fullmatch(p,view,re.I)
            if not m:continue
            v=m['a'];sp=m.groupdict().get('v','')
            # Explicit tense compatibility. Nonfinite nominalized predicates
            # only arise in the nominal operator, and need learned lexical support.
            if sp:
                if op=='nominal-object':
                    if not sp.lower().endswith(('tion','sion','ment','al','ery','ing','age','ure')):continue
                elif op=='location-copula-predicate':
                    if not past_shape(sp):continue
                elif q.tense=='past' and not past_shape(sp):continue
                elif q.tense=='present' and past_shape(sp) and not sp.lower().endswith('s'):continue
            if m.groupdict().get('agent') and not noun(m['agent']):continue
            if not value_ok(v,q,k):continue
            key=key_for(q,op,sp)
            yield dict(key=key,query=asdict(q),source_operator=op,source_predicate=sp,start=off+m.start('a'),end=off+m.end('a'),value=v,view_start=off,view_end=off+len(view),path=path)

def proposals(ss,question):
    v=E.bounds(ss,question)
    if not v:return [],[],[]
    scope,q,h=v;plans=parse(q)
    if not plans:return plans,[],[]
    graphs=[E.graph(s,i) for i,s in enumerate(ss[:h])]
    out=[]
    for g in graphs:
        i=g['source'];s=ss[i]
        if g['malformed']:continue
        for c in g['claims']:
            if c['owner']!=scope or c['kind']!='plain':continue
            b=s[c['start']:c['end']]
            if BLOCK.search(b) or re.search(r"\b(?:although|but|either|neither)\b",b,re.I):continue
            for p in plans:
                for m in source_matches(p,b,c['start']):
                    assert s[m['start']:m['end']]==m['value']
                    m.update(source=i,owner=scope,claim=c,digest=g['digest'])
                    out.append(m)
    return plans,out,graphs

def fit(root,examples,min_support=3):
    """Contrastively induce rule keys from role-verified training matches.
    A schema with one labeled wrong match is quarantined in its entirety.
    """
    pos=collections.defaultdict(dict);bad=collections.defaultdict(set)
    counts=collections.Counter()
    for e in examples:
        plans,ms,graphs=proposals(e['sentences'],e['question'])
        counts['examples']+=1;counts['queries_planned']+=bool(plans);counts['matched_queries']+=bool(ms)
        gold={(a,j) for a,j in e['accepted']}
        for x in ms:
            k=tuple(x['key']);same=(x['value'],x['source']) in gold
            if not same:bad[k].add(e['id']);continue
            source=e['sentences'][x['source']]
            pos[k].setdefault(core.digest(source),dict(id=e['id'],source=source,anchor=norm(x['query']['subject']),predicate=norm(x['query']['predicate']),value=x['value'],seed=e['id'].startswith('seed50-')))
    admitted=[];quarantine=[]
    counts['positive_schemas']=len(pos);counts['negative_schemas']=len(bad)
    for k,ds in sorted(pos.items()):
        vals=list(ds.values());anchors={x['anchor'] for x in vals};values={norm(x['value']) for x in vals}
        preds={x['predicate'] for x in vals};corpus=sum(not x['seed'] for x in vals)
        if min(len(vals),len(anchors),len(values))<min_support:counts['insufficient']+=1;continue
        if k[2]=='morphology' and len(preds)<2:counts['insufficient_predicates']+=1;continue
        if k[2]=='lexical' and corpus<min_support:counts['insufficient_lexical_corpus']+=1;continue
        rid=core.digest(k)
        if bad[k]:
            counts['contradiction_veto']+=1;quarantine.append(dict(id=rid,key=k,counterexamples=sorted(bad[k]),supports=[x['id'] for x in vals]));continue
        counts['eligible']+=1
        vals=sorted(vals,key=lambda x:x['id'])
        # Limit PMR training evidence to an explicit diverse bounded witness
        # set while retaining all supporting IDs in the learned rule ledger.
        chosen=vals[:8];src=[x['source'] for x in chosen]
        support=dict(value=rid,citation=0,anchors=list(range(1,len(src))),key=core.digest([k,[(x['id'],core.digest(x['source'])) for x in chosen]]))
        r=core.gate(root,[[support]],'induced relational operator',src,'Induce '+rid)
        if r['answer']!=rid:counts['pmr_veto']+=1;continue
        admitted.append(Rule(k,rid,tuple(x['id'] for x in vals),len(anchors),len(preds),corpus))
    counts['admitted']=len(admitted)
    return tuple(admitted),dict(counts),quarantine

def visible_candidates(ss,q):
    """Add exact possessive-name boundary candidates, preserving provenance."""
    pool,graphs,total=E.enumerate_candidates(ss,q,cap=None)
    loc={(z['source'],z['start'],z['end']) for z in pool};extra=[]
    for z in pool:
        v=z['value'];m=re.search(r"['’]s$",v,re.I)
        if not m or not v[:m.start()].strip():continue
        hi=z['start']+m.start();k=(z['source'],z['start'],hi)
        if k in loc:continue
        # Only an observed lexical token boundary, no synthesized answer.
        y=dict(z,value=v[:m.start()],end=hi,channel='possessive-boundary',rank_score=z['rank_score']-.001)
        g=graphs[z['source']];y['quote_ownership']=E.ownership_for(g,y['start'],hi)
        y['claim_regions']=[dict(start=c['start'],end=c['end'],owner=c['owner'],kind=c['kind']) for c in g['claims'] if c['start']<=y['start'] and hi<=c['end']]
        assert ss[y['source']][y['start']:hi]==y['value'];extra.append(y);loc.add(k)
    pool+=extra;pool.sort(key=lambda z:(-z['rank_score'],z['source'],z['start'],z['end']))
    return pool,graphs,total+len(extra)

def related(p,b,aliases=()):
    # Related but unparsed or conflicting claims conservatively block.
    anchor=strip_article(p.subject)
    if not re.search(r"(?<!\w)"+re.escape(anchor)+r"(?!\w)",b,re.I):return False
    if not p.predicate:return True
    return any(morph(p.predicate,x) or any(morph(a,x) for a in aliases) for x in re.findall(WORD,b))
def solve(ss,q,book=None):
    book=BOOK if book is None else book
    plans,matches,graphs=proposals(ss,q);bykey={tuple(r.key):r for r in book}
    hits=[]
    for x in matches:
        if x['key'] not in bykey:continue
        r=bykey[x['key']];s=ss[x['source']]
        hits.append(dict(x,rule=r.id,pieces=[s[:x['start']],x['value'],s[x['end']:]]))
    view=E.bounds(ss,q);h=view[2] if view else 0;scope=view[0] if view else ()
    # Per-rule matching remains distinct from subsequent ambiguity/veto.
    # Only the actually bound query interpretations can veto other evidence.
    pool,_,_=visible_candidates(ss,q) if hits else ([],[],0)
    timeline=[];history=[]
    for k in range(h):
        allowed={(z['source'],z['start'],z['end']) for z in [x for x in pool if x['source']<=k][:H.CAP]}
        ws=[x for x in hits if x['source']<=k];vals={core.norm(x['value']) for x in ws}
        active={Query(**x['query']) for x in ws}
        aliases={p:{x['source_predicate'] for x in ws if Query(**x['query'])==p and x['source_predicate']} for p in active}
        blocked=[]
        for g in graphs[:k+1]:
            i=g['source'];s=ss[i]
            for c in g['claims']+g['opaque']:
                if c['owner']!=scope:continue
                body=s[c['start']:c['end']]
                if any(related(p,body,aliases[p]) for p in active) and not any(x['source']==i and core.digest(x['claim'])==core.digest(c) for x in ws):blocked.append(i)
        blocked=sorted(set(blocked))
        selected=min(ws,key=lambda x:(x['source'],x['start'],x['rule'])) if len(vals)==1 and not blocked else None
        if selected and (selected['source'],selected['start'],selected['end']) not in allowed:selected=None
        timeline.append([dict(value=selected['value'],citation=selected['source'],anchors=[],key=core.digest([scope,q,selected]))] if selected else [])
        history.append(dict(values=sorted(vals),veto=blocked,selected=selected))
    return timeline,dict(plans=[asdict(x) for x in plans],raw_matches=len(matches),bound_rules=sorted({x['rule'] for x in hits}),witnesses=hits,history=history)

def restore(w):
    s=''.join(w['pieces'])
    if core.digest(s)!=w['digest'] or s[w['start']:w['end']]!=w['value']:raise ValueError('source witness')
    g=E.graph(s,w['source'])
    if not any(core.digest(c)==core.digest(w['claim']) for c in g['claims']) or tuple(w['claim']['owner'])!=tuple(w['owner']):raise ValueError('owner witness')
    q=Query(**w['query']);c=w['claim']
    check=[m for m in source_matches(q,s[c['start']:c['end']],c['start']) if all(core.digest(m[k])==core.digest(w[k]) for k in m)]
    if not check:raise ValueError('relation witness')
    return s

def answer(root,ss,q):
    base=E.answer(root,ss,q)
    # Two narrowly established inherited failure modes: a past-form
    # homograph crossing the find/found boundary, and a dated location
    # being projected into the present. The original citation must itself
    # exhibit the incompatible frame; this is a proof veto, not a rewrite.
    if base['answer'] is not None and base.get('citation') is not None:
        scope_view=E.bounds(ss,q)
        if scope_view:
            scope,question,h=scope_view
            chosen=base['citation']
            ps=parse(question)
            if 0<=chosen<h:
                g=E.graph(ss[chosen],chosen)
                claims=[ss[chosen][c['start']:c['end']] for c in g['claims'] if c['owner']==scope and c['kind']=='plain']
                incompatibility=False
                for p in ps:
                    if p.op=='object' and p.tense=='past' and p.predicate.lower()=='found':
                        incompatibility |= any(re.fullmatch(entity(p.subject)+r" found "+re.escape(base['answer']),b,re.I) for b in claims)
                    if p.op=='location' and p.tense=='present':
                        incompatibility |= any(re.match(r"(?:In|On|During) "+DATE+r",\s+"+entity(p.subject)+r" (?:is|are) ",b,re.I) for b in claims)
                if incompatibility:
                    return core.gate(root,[[] for _ in range(h)],'relational tense or morphology veto',ss,q)
    if base['answer'] is not None or base.get('evidence_trace') or base.get('transformation') or base.get('referential_hypotheses') or any(t.get('roots') for t in base.get('trace',[])):return base
    if re.search(r"conflict|contradict|ambig|negative|unresolved|invalid|malformed|bound|equivocation|revok",base.get('reason',''),re.I):return base
    if any(tuple(r.key)==JOIN_KEY for r in BOOK):
        composed=join_prefix(ss,q,BOOK)
        if composed and any(composed[0]):
            timeline,trace=composed
            result=core.gate(root,timeline,'induced recursive proof' if timeline[-1] else 'induced recursive revoked',ss,q)
            result['composition_trace']=trace
            return result
    timeline,trace=solve(ss,q)
    if not trace['plans']:return base
    if not any(timeline):
        base['relational_trace']=trace;return base
    r=core.gate(root,timeline,'induced relational proof' if timeline[-1] else 'induced relational revoked',ss,q)
    r['relational_trace']=trace;return r
def answer_prompt(root,prompt):
    try:ss,q=core.split_prompt(prompt)
    except ValueError:return E.answer_prompt(root,prompt)
    return answer(root,ss,q)

# Second-order learned composition. Each branch is solved by the SAME
# atomic operator rulebook; candidate labels are never treated as proof.
JOIN_KEY=('agent-relative','date-restriction','structural','','')
def join_query(ss,q):
    v=E.bounds(ss,q)
    if not v:return None
    scope,question,h=v
    m=re.fullmatch(r"Who ("+WORD+r") the ("+WORD+r") that ("+WORD+r") (?:in|on|during) ("+DATE+r")",question,re.I)
    if not m or not past_shape(m[1]) or not past_shape(m[3]) or BLOCK.search(question):return None
    return scope,h,m[1],m[2],m[3],m[4]

def scoped_question(scope,h,q):
    return ''.join('According to '+s+', ' for s in scope)+f'As of sentence {h}, '+q

def join_prefix(ss,q,book):
    req=join_query(ss,q)
    if not req:return None
    scope,h,target,typ,restriction,date=req
    timeline=[];history=[]
    # Bounded backwards binding: a proper-name candidate must explicitly
    # contain the requested type and a matching temporal relation.
    names={}
    for i,s in enumerate(ss[:h]):
        g=E.graph(s,i)
        if g['malformed']:continue
        for c in g['claims']:
            if c['owner']!=scope or c['kind']!='plain':continue
            body=s[c['start']:c['end']]
            if BLOCK.search(body):continue
            m=re.fullmatch(r'(?P<entity>'+NP+r') (?P<p>'+WORD+r') (?:in|on|during) (?P<date>'+DATE+r')',body,re.I)
            if not m or key_for(Query('agent',m['entity'],restriction),'active-agent',m['p'])[2]!='morphology':continue
            name=m['entity']
            if not re.fullmatch(r"(?:the )?[A-Z][\w'’.-]*(?: [A-Z][\w'’.-]*){0,7}",name) or not re.search(r'\b'+re.escape(typ)+r'$',name,re.I):continue
            names.setdefault(norm(name),(name,i))
    if len(names)>12:return None
    for k in range(1,h+1):
        resolved=[];branch_trace=[]
        for name,first in names.values():
            if first>=k:continue
            # Base-form alternatives are minimized by directional inflection.
            bases=sorted(b for b in roots(restriction) if b!=restriction.lower() and restriction.lower() in forms(b))
            if restriction.lower() in IR:bases=[IR[restriction.lower()]]
            if not bases:continue
            antecedents=[]
            for base in bases:
                subq=scoped_question(scope,k,f'When did {name} {base}?')
                t,d=solve(ss[:k],subq,book)
                if t and t[-1] and t[-1][0]['value']==date:
                    w=d['history'][-1]['selected']
                    antecedents.append(w)
            if not antecedents:continue
            antecedent=min(antecedents,key=lambda x:(x['source'],x['start'],x['rule']))
            resolved.append((name,antecedent))
        selected=None
        if len(resolved)==1:
            name,first=resolved[0]
            terminal_q=scoped_question(scope,k,f'Who {target} {name}?')
            t,d=solve(ss[:k],terminal_q,book)
            if t and t[-1]:
                last=d['history'][-1]['selected']
                if first['source']!=last['source']:
                    selected=dict(value=last['value'],source=last['source'],anchor=first['source'],entity=name,antecedent=first,terminal=last,rule=core.digest(JOIN_KEY))
        timeline.append([dict(value=selected['value'],citation=selected['source'],anchors=[selected['anchor']],key=core.digest([scope,q,selected]))] if selected else [])
        history.append(dict(entities=[n for n,_ in resolved],selected=selected))
    return timeline,dict(history=history,request=req)

def fit_join(root,examples,book):
    pos={};bad=[]
    for e in examples:
        if not join_query(e['sentences'],e['question']):continue
        r=join_prefix(e['sentences'],e['question'],book)
        if not r or not r[0] or not r[0][-1]:continue
        w=r[1]['history'][-1]['selected']
        if [w['value'],w['source']] not in e['accepted']:bad.append(e['id']);continue
        pos.setdefault(core.digest([e['sentences'][w['anchor']],e['sentences'][w['source']]]),(e,w))
    vals=list(pos.values());rid=core.digest(JOIN_KEY)
    if bad:return None,dict(positive=len(vals),counterexamples=bad,admitted=False)
    if min(len(vals),len({norm(w['entity']) for e,w in vals}),len({norm(w['value']) for e,w in vals}))<3:return None,dict(positive=len(vals),counterexamples=bad,admitted=False)
    src=[e['sentences'][w['source']] for e,w in vals]+[e['sentences'][w['anchor']] for e,w in vals]
    support=dict(value=rid,citation=0,anchors=list(range(1,len(src))),key=core.digest([JOIN_KEY,[e['id'] for e,w in vals]]))
    r=core.gate(root,[[support]],'induced recursive composition',src,'Induce '+rid)
    if r['answer']!=rid:return None,dict(positive=len(vals),counterexamples=bad,admitted=False,pmr_veto=True)
    rule=Rule(JOIN_KEY,rid,tuple(e['id'] for e,w in vals),len({norm(w['entity']) for e,w in vals}),len({w['terminal']['query']['predicate'] for e,w in vals}),sum(not e['id'].startswith('seed50-') for e,w in vals))
    return rule,dict(positive=len(vals),counterexamples=bad,admitted=True)
