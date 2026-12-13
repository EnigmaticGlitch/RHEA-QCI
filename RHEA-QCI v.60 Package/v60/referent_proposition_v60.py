"""RHEA-QCI v0.60 experimental native referent/proposition identity lattice.

Newly admitted evidence is anchored to original bytes and submitted to the
unchanged native PMR gate. This is a bounded grammar, not general NLU.

Identity edges are only built from explicit source-authored equivalences;
ambiguous alias mergers are not authorized. Nominal event constructions have
independent actor/action/patient/date spans and no external embedding/parser.
"""
from __future__ import annotations
from dataclasses import dataclass,asdict
import collections,hashlib,re
from native_meaning_graph_v58 import DATE,DATE_ANY,DATE_PREP,YEAR,NEG,CORRECTION,DISPUTE,TEMP_REL,UNSAFE,MAX_SENTENCES,MAX_CHARS,MAX_EVENTS,normal,morphset,sha,nominal
from compositional_span_v59 import expanded_query_plans,_clause_ranges

# Typed, auditable lexical morphology: inflection and productive nominalization
# only, not synonym discovery (e.g., relocate != move).
NOMINAL_RULES = ('same','ing','ment','ion','ation','al','y')
ALIAS_PAREN=re.compile(r'\b(?P<full>(?:the\s+)?[A-Z][A-Za-z-]+(?:\s+(?:[A-Z][A-Za-z-]+|of|the)){0,5})\s*\((?P<short>[A-Z]{2,8})\)')
ALIAS_NAMED=re.compile(r'\b(?P<full>(?:the\s+)?[A-Z][A-Za-z-]+(?:\s+(?:[A-Z][A-Za-z-]+|of|the)){0,5})\s*,?\s+(?:also\s+known\s+as|also\s+called)\s+(?P<short>(?:the\s+)?[A-Z][A-Za-z-]+(?:\s+[A-Z][A-Za-z-]+){0,4})\b',re.I)
POSSESSIVE=re.compile(r"(?P<actor>(?:the\s+)?(?:[A-Z][A-Za-z-]+|[A-Z]{2,8})(?:\s+(?:[A-Z][A-Za-z-]+|of|the)){0,5})\s*(?:['\u2019]s)\s*$")
BY_ACTOR=re.compile(r'\bby\s+(?P<actor>(?:the\s+)?(?:[A-Z][A-Za-z-]+|[A-Z]{2,8})(?:\s+(?:[A-Z][A-Za-z-]+|of|the)){0,5})\b')
NOMINAL_OF=re.compile(r'(?<!\w)(?P<noun>[A-Za-z-]{4,34})\s+of\s+',re.I)
WORD=re.compile(r'\b[A-Za-z-]+\b')
STOP_PAT=re.compile(r'\s+(?:in|on|during|from)\s+(?=(?:1\d{3}|20\d{2}|\b[A-Z][a-z]+\s+\d))|\s+by\s+|\s+(?:was|were|is|are|took\s+place|occurred|happened)\b|[,;:.]',re.I)
OPACITY=re.compile(r'["\u201c\u201d\[\]{}]|\b(?:if|unless|allegedly|possibly|perhaps|might|may|could|would|should|planned|proposed|predicted|expected|denied|claimed|reported|rumored|according\s+to)\b',re.I)
RELATION_UNSAFE=re.compile(r'\b(?:but|however|although|whereas|before|after|since|until|instead|rather|attempted|proposed|planned|expected|anticipated|supposed|possible|prevented|failed|cancelled|canceled|abandoned|postponed|delayed|announced|discussed|suggested|funded|began|started|scheduled)\b',re.I)

@dataclass(frozen=True)
class IdentityEdge:
    source:int
    span:tuple[int,int]
    full:str
    alias:str
    relation:str
    text_sha256:str

@dataclass(frozen=True)
class Proposition:
    source:int
    clause:tuple[int,int]
    actor:str
    predicate:str
    patient:str
    date:str
    date_span:tuple[int,int]
    actor_span:tuple[int,int]
    predicate_span:tuple[int,int]
    patient_span:tuple[int,int]
    morphology_rule:str
    identity_path:tuple[tuple[int,int,int],...]
    provenance_sha256:str


def derived_nominals(verb:str)->dict[str,str]:
    """Productive written morphology; intentionally excludes semantic synonyms.

    Every admitted variant is recorded as an explicit derivation. Orthographic
    classes not licensed here are unknown, never inferred by distance.
    """
    base=set(morphset(verb))
    out={}
    for v in base:
        if not v or len(v)<4 or not re.fullmatch('[a-z-]+',v):continue
        out[v]='same'
        out[v+'ing']='ing'
        if v.endswith('e') and not v.endswith('ee'):out[v[:-1]+'ing']='ing'
        out[v+'ment']='ment'
        out[v+'ion']='ion'
        if v.endswith('e'):
            out[v[:-1]+'ation']='ation'
            out[v[:-1]+'al']='al'
        else:out[v+'ation']='ation'
        out[v+'al']='al'
        if v.endswith('er'):out[v+'y']='y'
    return out

class IdentityLattice:
    def __init__(self):
        self.links=collections.defaultdict(list)
        self.edge_by_id={}
        self.contested=set()
    def add(self,e:IdentityEdge):
        a,b=normal(e.full),normal(e.alias)
        if not a or not b or a==b:return
        self.edge_by_id[len(self.edge_by_id)]=e
        k=len(self.edge_by_id)-1
        self.links[a].append((b,k));self.links[b].append((a,k))
    def finalize(self):
        # A shortcut mapped to distinct named authorities is contestable.
        # Source-authored equivalence chain is permitted; contradicting
        # terminal full names cannot be merged on alias alone.
        direct=collections.defaultdict(set)
        for e in self.edge_by_id.values():direct[normal(e.alias)].add(normal(e.full))
        self.contested={name for name,fulls in direct.items() if len(fulls)>1}
    def same(self,a:str,b:str):
        a,b=normal(a),normal(b)
        if not a or not b:return None
        if a==b:return ()
        if a in self.contested or b in self.contested:return None
        queue=collections.deque([(a,())]);seen={a}
        while queue:
            cur,path=queue.popleft()
            if len(path)>=4:continue
            for other,k in self.links.get(cur,()):
                if other in self.contested:continue
                p=path+(k,)
                if other==b:
                    return tuple((self.edge_by_id[i].source,*self.edge_by_id[i].span) for i in p)
                if other not in seen:seen.add(other);queue.append((other,p))
        return None


def source_claims(ss,bd,graph):
    scope,query,h=bd
    for i,s in enumerate(ss[:h]):
        g=graph(s,i)
        if g.get('malformed'):continue
        for c in g.get('claims',[]):
            if c.get('owner')==scope and c.get('kind')=='plain':
                yield i,s,c['start'],c['end']


def make_lattice(ss,bd,graph):
    lat=IdentityLattice()
    for i,s,lo,hi in source_claims(ss,bd,graph):
        for m in list(ALIAS_PAREN.finditer(s,lo,hi))+list(ALIAS_NAMED.finditer(s,lo,hi)):
            frag=s[m.start():m.end()]
            if OPACITY.search(frag) or RELATION_UNSAFE.search(frag):continue
            full,alias=m['full'].strip(),m['short'].strip()
            lat.add(IdentityEdge(i,m.span(),full,alias,'parenthetical' if '(' in frag else 'explicitly-named',hashlib.sha256(s.encode()).hexdigest()))
    lat.finalize()
    return lat


def parse_nominals(ss,bd,graph):
    """Produce query-independent, fully anchored clauses with exact nominal roles."""
    nodes=[];opaque=[];scope,q,h=bd
    for i,s,lo,hi in source_claims(ss,bd,graph):
        for x,y in _clause_ranges(s):
            a,b=max(x,lo),min(y,hi)
            if a>=b:continue
            frag=s[a:b]
            if len(frag)>650 or OPACITY.search(frag) or RELATION_UNSAFE.search(frag) or NEG.search(frag) or CORRECTION.search(frag) or DISPUTE.search(frag) or TEMP_REL.search(frag):
                opaque.append((i,a,b,'scope-or-negation'));continue
            dates=list(DATE_PREP.finditer(s,a,b));all_dates=list(DATE_ANY.finditer(s,a,b))
            if len(dates)!=1 or len(all_dates)!=1:continue
            date_hit=dates[0];dspan=(date_hit.start('date'),date_hit.end('date'))
            for m in NOMINAL_OF.finditer(s,a,b):
                pred=m['noun'].casefold();pstart=m.end();pfrag=s[pstart:b]
                # Nominalization is not a free event license. It must have a
                # complete patient and source-expressed actor, and be the
                # proposition asserted rather than a future proposal.
                cut=STOP_PAT.search(pfrag)
                patient_stop=(cut.start() if cut else len(pfrag))
                patient=pfrag[:patient_stop].strip()
                if not nominal(patient) or len(patient)>100 or re.search(r'\b(?:and|but|who|which|that)\b',patient,re.I):continue
                pspan=(pstart,pstart+len(patient))
                left=s[a:m.start()].rstrip()
                pos=POSSESSIVE.search(left)
                actor='';aspan=None;owner_kind=''
                if pos:
                    actor=pos['actor'];aspan=(a+pos.start('actor'),a+pos.end('actor'));owner_kind='possessive'
                # Explicit passive actor of the event, *not* merely a nearby
                # organization in the paragraph.
                by=BY_ACTOR.search(s,pspan[1],b)
                if by and actor:continue  # dual owner is unresolved
                if by:
                    actor=by['actor'];aspan=by.span('actor');owner_kind='by-phrase'
                if not actor or not aspan or not nominal(actor):continue
                if any(w in normal(actor).split() for w in ('in','by','was','were','did')):continue
                # The subject and patient must be in the same clause, with
                # one temporal witness and no unlicensed coordinations.
                if s[aspan[0]:aspan[1]]!=actor or s[pspan[0]:pspan[1]]!=patient:continue
                if aspan[0]>=m.start() and owner_kind!='by-phrase':continue
                # Source ownership is established *without* question-driven
                # anchoring. A dated announcement/funding of an event is not
                # evidence that the event happened on that date.
                view=list(s[a:b])
                for st,en in (date_hit.span(), by.span() if by else (0,0)):
                    if st<en:
                        for j in range(st-a,en-a):view[j]=' '
                v=''.join(view)
                lead=v[:(aspan[0] if pos else m.start('noun'))-a].strip(' ,.;:')
                if pos:
                    if lead:continue
                elif lead.casefold() not in ('','the','an','a'):continue
                trailer=v[pspan[1]-a:].strip(' ,.;:')
                # A source-authored occurrence/completion operator is
                # required. The mere noun mention is not an assertion.
                if not re.fullmatch(r'(?:occurred|happened|took\s+place|was\s+completed|were\s+completed|had\s+occurred|has\s+been\s+completed)',trailer,re.I):continue
                # Disallow extra independent finite assertions in the clause.
                clause_clean=s[a:b]
                if re.search(r'\b(?:but|and)\s+(?:the\s+)?[A-Z][A-Za-z]+\s+[A-Za-z]+ed\b',clause_clean,re.I):continue
                nodes.append(dict(source=i,clause=(a,b),actor=actor,predicate=pred,patient=patient,date=s[dspan[0]:dspan[1]],date_span=dspan,
                                  actor_span=aspan,predicate_span=m.span('noun'),patient_span=pspan,owner_kind=owner_kind,provenance_sha256=hashlib.sha256(s.encode()).hexdigest()))
                if len(nodes)>MAX_EVENTS:return [],[(i,a,b,'overflow')]
    return nodes,opaque


def parse_relatives(ss,bd,graph,queries,lat):
    """Resolve a *local, overt* relative pronoun with an exact antecedent.

    The source must say `... [patient] which was [predicate] in [date]`.
    No discourse-level pronoun resolution, synonomy or actor inference.
    """
    results=[]
    pattern=re.compile(rf'\bwhich\s+(?:was|were)\s+(?P<verb>[A-Za-z-]{{4,34}})\s+(?P<prep>in|on|during)\s+(?P<date>{DATE})(?!\w)',re.I)
    for i,s,lo,hi in source_claims(ss,bd,graph):
        for m in pattern.finditer(s,lo,hi):
            # Date must be unique within its source-authored temporal clause.
            # A neighboring date is an unresolved attachment, not a license
            # to borrow the date that happens to be nearest the question.
            owner=[(max(a,lo),min(b,hi)) for a,b in _clause_ranges(s) if a<=m.start()<b]
            if len(owner)!=1:continue
            own_a,own_b=owner[0]
            if len(list(DATE_ANY.finditer(s,own_a,own_b)))!=1:continue
            clause=s[m.start():m.end()]
            if OPACITY.search(clause) or NEG.search(clause) or CORRECTION.search(clause) or DISPUTE.search(clause):continue
            before=s[max(lo,m.start()-180):m.start()].rstrip(' ,')
            # The nearest referent must be immediately adjacent to 'which'.
            # A second unparsed clause, agent or description invalidates it.
            for z in queries:
                if z.voice!='passive' or z.actor or not z.patient:continue
                if not morphset(m['verb']).intersection(z.morphology):continue
                patient=re.sub(r'^(?:the|an|a)\s+','',z.patient.strip(),flags=re.I)
                # E.g. 'the suspension by FIFA' = 'a suspension by FIFA',
                # not substring `suspension` inside 'suspension committee'.
                last=re.search(r'(?<!\w)(?P<pat>(?:(?:the|a|an)\s+)?'+re.escape(patient).replace(r'\ ',r'\s+')+r')\s*$',before,re.I)
                if not last:continue
                lead=before[:last.start('pat')].rstrip()
                previous=re.search(r'\b([a-z]+)$',lead,re.I)
                # Do not treat the head noun of an unparsed larger phrase as
                # the whole referent (e.g. 'old bridge' != 'the bridge').
                if previous and previous.group(1).casefold() not in {'to','from','of','on','in','with','for','by','at','as','into','onto','the','a','an','toward'}:continue
                candidate=last['pat'];pspan=(max(lo,m.start()-180)+last.start('pat'),max(lo,m.start()-180)+last.end('pat'))
                if lat.same(z.patient,candidate) is None:continue
                # Do not adopt a claim whose explicit adjacent antecedent is
                # a proposed/imagined/negated object, not a real one.
                immediate=before[:last.start()].rsplit('.',1)[-1].rsplit(';',1)[-1]
                if RELATION_UNSAFE.search(immediate[-55:]) or OPACITY.search(immediate[-55:]):continue
                span=m.span('date');val=s[slice(*span)]
                if z.year_only:
                    years=list(re.finditer(YEAR,val))
                    if len(years)!=1:continue
                    span=(span[0]+years[0].start(),span[0]+years[0].end());val=s[slice(*span)]
                # Explicit patient, predicate and date spans preserve source.
                results.append(Proposition(i,(pspan[0],m.end()),'',m['verb'],candidate,val,span,(0,0),m.span('verb'),pspan,'overt-relative-which',(),hashlib.sha256(s.encode()).hexdigest()))
    return results


def compile_propositions(ss,q,*,bounds,graph,with_alias=True,with_nominals=True,with_relatives=True):
    bd=bounds(ss,q)
    if not bd:return dict(state='INVALID_BOUNDS',candidates=[],aliases=[],opaque=[])
    scope,actual,h=bd
    if h>MAX_SENTENCES or sum(len(s) for s in ss[:h])>MAX_CHARS:return dict(state='INVALID_BOUNDS',candidates=[],aliases=[],opaque=[])
    qs=expanded_query_plans(actual)
    if not qs:return dict(state='NO_QUERY_PLAN',candidates=[],aliases=[],opaque=[])
    lat=make_lattice(ss,bd,graph) if with_alias else IdentityLattice()
    raw,opaque=parse_nominals(ss,bd,graph) if with_nominals else ([],[])
    if not raw and not with_relatives:return dict(state='NO_REPRESENTATION',candidates=[],aliases=[asdict(x) for x in lat.edge_by_id.values()],opaque=opaque)
    possible=[]
    for n in raw:
        for z in qs:
            if z.kind!='date':continue
            # Nominal event is a predicate, not an arbitrary word in the text.
            form=derived_nominals(z.predicate).get(n['predicate'])
            if form is None:continue
            if not z.patient:continue  # force fully identified patient for now
            r1=lat.same(z.actor,n['actor']) if z.actor else None
            if r1 is None:continue
            r2=lat.same(z.patient,n['patient'])
            if r2 is None:continue
            date=n['date'];date_span=n['date_span']
            if z.year_only:
                hits=list(re.finditer(YEAR,date))
                if len(hits)!=1:continue
                date_span=(date_span[0]+hits[0].start(),date_span[0]+hits[0].end())
                date=ss[n['source']][date_span[0]:date_span[1]]
            prop=Proposition(n['source'],n['clause'],n['actor'],n['predicate'],n['patient'],date,date_span,n['actor_span'],n['predicate_span'],n['patient_span'],form,tuple(r1+r2),n['provenance_sha256'])
            if ss[prop.source][slice(*prop.date_span)]!=prop.date:raise AssertionError('unaligned date')
            possible.append(prop)
    if with_relatives:possible.extend(parse_relatives(ss,bd,graph,qs,lat))
    if not possible:return dict(state='NO_MATCH',candidates=[],aliases=[asdict(x) for x in lat.edge_by_id.values()],opaque=opaque)
    # Evidence can be superseded by a later correction or a competing date;
    # ambiguous scope cannot license a new PMR proof.
    if any(CORRECTION.search(s) or DISPUTE.search(s) or TEMP_REL.search(s) for s in ss[:h]):return dict(state='AUTHORITY_UNRESOLVED',candidates=[asdict(p) for p in possible],aliases=[asdict(x) for x in lat.edge_by_id.values()],opaque=opaque)
    if any(NEG.search(s) for s in ss[:h]):return dict(state='NEGATION_UNRESOLVED',candidates=[asdict(p) for p in possible],aliases=[asdict(x) for x in lat.edge_by_id.values()],opaque=opaque)
    # An opaque statement with the same actor/predicate/patient, if one is
    # present, is not silently dropped. It blocks output for investigation.
    for prop in possible:
        stems=set(morphset(prop.predicate))
        for i,s,a,b,why in ((i,ss[i],a,b,w) for i,a,b,w in opaque):
            # A relative event is grammatically a subclause of the wider
            # unparsed sentence; its *own* exact supporting span is not an
            # independent conflicting event. Rival clauses remain checked.
            if i==prop.source and a<=prop.clause[0] and b>=prop.clause[1]:continue
            body=s[a:b]
            if (normal(prop.actor) in normal(body) and normal(prop.patient) in normal(body)
                and any(w.group().casefold()==prop.predicate or w.group().casefold() in stems for w in WORD.finditer(body))):
                return dict(state='OPAQUE_COMPETITOR',candidates=[asdict(p) for p in possible],aliases=[asdict(x) for x in lat.edge_by_id.values()],opaque=opaque)
    vals={x.date for x in possible}
    if len(vals)!=1:return dict(state='AMBIGUOUS',candidates=[asdict(p) for p in possible],aliases=[asdict(x) for x in lat.edge_by_id.values()],opaque=opaque)
    return dict(state='PROOF_CANDIDATE',candidates=[asdict(p) for p in possible],aliases=[asdict(x) for x in lat.edge_by_id.values()],opaque=opaque)


def from_selected(root,ss,q,selected,*,bounds,graph,gate,can_enter,with_alias=True,with_nominals=True,with_relatives=True):
    if selected.get('answer') is not None or not can_enter:
        return selected,dict(state='INHERITED_OR_PROTECTED',candidates=[],aliases=[],opaque=[])
    compiled=compile_propositions(ss,q,bounds=bounds,graph=graph,with_alias=with_alias,with_nominals=with_nominals,with_relatives=with_relatives)
    if compiled['state']!='PROOF_CANDIDATE':return selected,compiled
    p=min(compiled['candidates'],key=lambda d:(d['source'],d['date_span'][0]))
    assert ss[p['source']][slice(*p['date_span'])]==p['date']
    proof=dict(value=p['date'],citation=p['source'],anchors=[],key=sha(['qci-native-referent-proposition-v60',q,p]))
    timeline=[[] for _ in range(p['source'])]+[[proof]]
    r=gate(root,timeline,'native-qci-v60-proposition-identity',ss,q)
    compiled['pmr_returned']={'answer':r.get('answer'),'citation':r.get('citation')}
    return (r if r.get('answer')==p['date'] and r.get('citation')==p['source'] else selected),compiled
