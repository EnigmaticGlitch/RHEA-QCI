"""RHEA-QCI v0.59 experimental source-grounded temporal relational constructor.

Uses no learned language model, external tagger, embeddings, or source answer list.
The compiler uses structure, lexical morphology and literal participant identity.
It may abstain on syntactically open, disputed or conflicting events.
The original PMR evaluator authorizes every new answer; it is not modified.
"""
from __future__ import annotations
from dataclasses import dataclass,asdict
import hashlib,re,math,collections

from native_meaning_graph_v58 import (
 DATE,DATE_PREP,DATE_ANY,YEAR,NEG,CORRECTION,DISPUTE,TEMP_REL,UNSAFE,
 Term,Event,Query,query_plans,morphset,normal,make_aliases,entity_equal,nominal,
 sha, MAX_CHARS, MAX_EVENTS, MAX_SENTENCES,finite_form)

# Delimit only *source-authored* sentence and independent compound boundaries.
SENTENCE_END=re.compile(r'\.\s+(?=[A-Z][a-z]|[A-Z]{2,})')
WORD=re.compile(r'\b[A-Za-z][A-Za-z-]*\b')
WEAK_SCOPE=re.compile(r'\b(?:if|unless|hypothetically|allegedly|supposedly|possibly|perhaps|might|may|could|would|should|planned|proposed|forecast|predicted|expected|denied|claimed|rumored|believed|according\s+to)\b',re.I)
SPEECH=re.compile(r'(?<!\w)(?:said|claimed|reported)\s+that\b',re.I)
IRRELEVANT=re.compile(r'\b(?:however|whereas|although)\b',re.I)
SUBJECT_BOUNDARY=re.compile(r'\b(?:and|but)\b\s+(?=(?:the\s+)?[A-Z][A-Za-z-]+\b)',re.I)
UNSAFE_QUOTES=re.compile(r'["“”\[\]{}]')

@dataclass(frozen=True)
class Constructed:
    source:int
    start:int
    end:int
    date_start:int
    date_end:int
    date:str
    actor:str
    predicate:str
    patient:str
    voice:str
    confidence:str


def _phrase_span(text: str,p: str,start=0,end=None):
    """Explicit complete nominal matching with optional initial determiners.

    Keeps word order; no substring-of-name, lemmatic synonym or embedding match.
    """
    if end is None:end=len(text)
    n=p.strip()
    if not n or len(n)>140 or len(n.split())>22:return []
    a=re.sub(r'^(?:the|a|an)\s+','',n,flags=re.I)
    variants={n,a}
    spans=[]
    for x in variants:
        mm=re.finditer(r'(?<!\w)'+re.escape(x).replace(r'\ ',r'\s+')+r'(?!\w)',text[start:end],re.I)
        for m in mm:spans.append((start+m.start(),start+m.end()))
    return sorted(set(spans))


def _stem_match(token: str,q:Query)->bool:
    return bool(morphset(token).intersection(set(q.morphology)))


def _clause_ranges(text:str):
    """No nondeterministic segmentation; keep original offsets and opacity."""
    starts=[0]
    for m in SENTENCE_END.finditer(text):starts.append(m.end())
    starts.append(len(text))
    for x,y in zip(starts,starts[1:]):
        st=x
        for m in re.finditer(';',text[x:y]):
            if st<m.start():yield st,m.start()
            st=m.end()
            # '; but' and '; and' are a single logical delimiter, not two.
            skip=re.match(r'\s*(?:and|but)\s+',text[st:y],re.I)
            if skip:st+=skip.end()
        if st<y:yield st,y


def _eligible(text:str,lo:int,hi:int):
    s=text[lo:hi]
    if len(s)>900 or WEAK_SCOPE.search(s) or IRRELEVANT.search(s) or CORRECTION.search(s) or DISPUTE.search(s) or TEMP_REL.search(s) or UNSAFE_QUOTES.search(s):return False
    # Negation anywhere in the proposed event clause blocks exporting a new
    # affirmative, including elliptical and pronominal negation.
    if NEG.search(s) or SPEECH.search(s):return False
    # 2+ date expressions require finer event ownership than this constructor.
    if len(list(DATE_ANY.finditer(s)))!=1 or len(list(DATE_PREP.finditer(s)))!=1:return False
    return True


def _date(text,lo,hi):
    m=DATE_PREP.search(text,lo,hi)
    if not m:return None
    a,b=m.start('date'),m.end('date')
    return a,b,text[a:b]


def _candidate_query(text,lo,hi,i,q:Query,aspect:str=''):
    """Query-conditioned *alignment* of independent source roles.

    Source must still contain a complete dated clause and literal witnesses
    for the actor/object and predicate. No missing source role is imputed.
    """
    dt=_date(text,lo,hi)
    if not dt:return []
    a,b,val=dt
    # DATE must be attached as a clause adjunct, not a quoted/title numeral.
    if not re.search(YEAR,val):return []
    bounds=(lo,hi)
    # Explicit question actor, when present, must match a complete source name.
    acts=_phrase_span(text,q.actor,lo,hi) if q.actor else []
    pats=_phrase_span(text,q.patient,lo,hi) if q.patient else []
    if q.actor and not acts:return []
    if q.patient and not pats:return []
    out=[]
    # Two distinct finite predicates coordinated in the same unsegmented
    # clause cannot both inherit one postposed date. Reject unless a future
    # typed event-boundary compiler resolves their separate ownership.
    fr=text[lo:hi]
    if re.search(r'\b(?:and|but)\b',fr,re.I):
        predicate_candidates=[w for w in WORD.finditer(fr) if finite_form(w.group())]
        if len(predicate_candidates)>=2:return []
    for w in WORD.finditer(text,lo,hi):
        if not _stem_match(w.group(),q):continue
        if aspect and not re.search(r'\b'+re.escape(aspect)+r'\s+'+re.escape(w.group())+r'\b',text[max(lo,w.start()-45):w.end()],re.I):continue
        ps,pe=w.span()
        # Date text must not be confused with a predicate.
        if a<=ps<b:continue
        # A candidate verb in a separate dependent modifier is not admitted.
        for ac in acts if q.actor else [None]:
            if ac and (ac[1]>ps or text[ac[1]:ps].count(',')>1):continue
            for pat in pats if q.patient else [None]:
                if pat and (pat[0]<pe and q.voice=='active'):continue
                if pat and ac and pat[0]<ac[1]:continue
                if q.voice=='active':
                    if ac is None:continue
                    if pat and pat[0]<pe:continue
                    # An actor preceding a passive verb is *the patient*;
                    # it cannot answer the role-inverted active question.
                    if re.search(r'\b(?:was|were|is|are|been|be)\b',text[ac[1]:ps],re.I):continue
                    if pat and re.search(r'\bby\b',text[pe:pat[0]],re.I):continue
                else:
                    # Passive patient precedes its predicate; optional actor
                    # follows a 'by' preposition, even when a date intervenes.
                    # Never permit role-swapped passive sentences to match.
                    if pat is None or pat[1]>ps:continue
                    if ac:
                        if ac[0]<pe:continue
                        if not re.search(r'\bby\s*$',text[pe:ac[0]],re.I):continue
                # Prohibit crossing independent finite events or scope fences.
                sublo=min(ac[0] if ac else ps,pat[0] if pat else ps,ps)
                subhi=max(ac[1] if ac else pe,pat[1] if pat else pe,pe)
                between=text[sublo:subhi]
                if re.search(r'\b(?:but|whereas|however|although|though|who|which|that)\b',between,re.I):continue
                # A competing finite predicate between roles is unparsed
                # semantic complexity, not a license for extracting a date.
                neutral=re.sub(r'\bas\s+ordered\b',' ',between,flags=re.I)
                if len([x for x in WORD.finditer(neutral) if sublo+x.start()!=ps and x.group().lower().endswith('ed') and len(x.group())>4])>0:continue
                # Multiple dates globally in source are okay, but no competing
                # date in the same independent clause.
                out.append(Constructed(i,lo,hi,a,b,val,text[ac[0]:ac[1]] if ac else '',w.group(),text[pat[0]:pat[1]] if pat else '',q.voice,'literal-roles'))
    unique={tuple(asdict(e).values()):e for e in out}
    return list(unique.values())


def expanded_query_plans(q: str) -> list[Query]:
    """Bona fide participant/predicate plans, including overt possessives.

    The possessive is NOT interpreted as coreference: its literal words
    must also occur within the source's event clause. Never infer identity.
    """
    old=query_plans(q)
    prefix=re.match(r'^(?:when|what year|which year|in what year)\s+did\s+(.+?)\s*\??$',q.strip(),re.I)
    if prefix:
        part=prefix[1]
        # Aspect markers stay evidential requirements on the cited sentence.
        part=re.sub(r'\b(first|initially|originally)\s+(?=[A-Za-z-]{3,})','',part,flags=re.I)
        toks=list(WORD.finditer(part))
        for t in toks[1:]:
            ac=part[:t.start()].strip();patient=part[t.end():].strip()
            if not nominal(ac) or not patient or len(patient)>140:continue
            if not (nominal(patient) or re.match(r'^(?:its|his|her|their)\s+[A-Za-z-]+',patient,re.I)):continue
            if t.group().casefold() in {'the','and','but','its','his','her','their','of','in','on','to','as','an','a','at','by','with','first'}:continue
            old.append(Query('date',ac,t.group(),patient,'year' in q[:prefix.start(1)].lower(),'active',tuple(sorted(morphset(t.group())))))
    return list(dict.fromkeys(old))


def compile_bounds(sentences,question,bounds):
    bd=bounds(sentences,question)
    if not bd:return dict(state='INVALID_BOUNDS',proposals=[],opaque=[])
    _scope,q,h=bd
    if h>MAX_SENTENCES or sum(map(len,sentences[:h]))>MAX_CHARS:return dict(state='INVALID_BOUNDS',proposals=[],opaque=[])
    plans=expanded_query_plans(q)
    if not plans:return dict(state='NO_QUERY_PLAN',proposals=[],opaque=[])
    aliases=make_aliases(sentences[:h])
    aspect_search=re.search(r'\bdid\s+.{2,120}?\s+(first|initially|originally)\s+[A-Za-z-]+\b',q,re.I)
    required_aspect=aspect_search.group(1).lower() if aspect_search else ''
    events=[];opaque=[]
    for i,s in enumerate(sentences[:h]):
        for lo,hi in _clause_ranges(s):
            if not s[lo:hi].strip():continue
            if not _eligible(s,lo,hi):
                opaque.append(dict(source=i,start=lo,end=hi,why='unresolved-clause'))
                continue
            for plan in plans:
                evs=_candidate_query(s,lo,hi,i,plan,required_aspect)
                events.extend(evs)
            if len(events)>MAX_EVENTS:return dict(state='INVALID_BOUNDS',proposals=[],opaque=[])
    unique={ (e.source,e.start,e.end,e.date_start,e.date_end,e.actor.casefold(),e.predicate.casefold(),e.patient.casefold()):e for e in events}
    events=list(unique.values())
    # Multiple independent dated events with different values and matching
    # relations indicate unresolved temporal ownership: abstain.
    values={e.date for e in events}
    if len(values)>1:return dict(state='AMBIGUOUS',proposals=[asdict(e) for e in events],opaque=opaque)
    if not events:return dict(state='NO_REPRESENTATION',proposals=[],opaque=opaque)
    # An unresolved correction may revoke a prior event across a sentence
    # boundary. Never presume that separate punctuation grants authority.
    if any(CORRECTION.search(z) or DISPUTE.search(z) or TEMP_REL.search(z) for z in sentences[:h]):
        # Temporal anaphora and competing accounts across *other* clauses
        # must not be discarded when a local clause looks unambiguous.
        return dict(state='AUTHORITY_UNRESOLVED',proposals=[asdict(e) for e in events],opaque=opaque)
    # An affirmative source fact is blocked by same-role negations even if
    # the negative clause contains no explicit date.
    for ev in events:
        for s in sentences[:h]:
            for lo,hi in _clause_ranges(s):
                body=s[lo:hi]
                if not NEG.search(body):continue
                if not _phrase_span(body,ev.actor):continue
                predicate_seen=any(morphset(w.group()).intersection(morphset(ev.predicate)) for w in WORD.finditer(body))
                if not predicate_seen:continue
                if ev.patient and not _phrase_span(body,ev.patient):
                    # 'it was not repaired by Lena' after 'Lena repaired the
                    # archive' is unresolved anaphora, never silent support.
                    if not re.search(r'\b(?:it|this|that|they)\s+(?:was|were|is|are)\s+not\b',body,re.I):continue
                return dict(state='CONTRADICTORY',proposals=[asdict(e) for e in events],opaque=opaque)
    # Examine opaque siblings for unresolved SAME-ROLE temporal evidence.
    # A compound can hide 'X built Y in 1930 and Z built W in 1940';
    # its two dates cannot be silently discarded while another sentence says
    # 'X built Y in 1940'. The overlapping role demands reconciliation.
    for e in events:
        for s in sentences[:h]:
            for lo,hi in _clause_ranges(s):
                frag=s[lo:hi]
                if not (_phrase_span(frag,e.actor) and (not e.patient or _phrase_span(frag,e.patient))):continue
                if not any(morphset(w.group()) & morphset(e.predicate) for w in WORD.finditer(frag)):continue
                dates={m.group('date') for m in DATE_PREP.finditer(frag)}
                if dates and dates!={e.date}:
                    return dict(state='CONFLICTING_EVENT_DATES',proposals=[asdict(x) for x in events],opaque=opaque)
    # Distinct role parses that produce one date can safely agree on the value.
    val=next(iter(values))
    r=min(events,key=lambda x:(x.source,x.date_start))
    lo,hi=r.date_start,r.date_end
    # Query asks specifically for a year: project the integer witness from
    # a dated fact while keeping original source provenance and re-gating PMR.
    if re.match(r'^(?:in\s+(?:what|which)\s+year|(?:what|which)\s+year)\b',q,re.I):
        y=re.search(YEAR,val)
        if not y:return dict(state='NO_REPRESENTATION',proposals=[asdict(e) for e in events],opaque=opaque)
        lo+=y.start();hi=lo+len(y.group());val=y.group()
    return dict(state='PROOF_CANDIDATE',value=val,citation=r.source,span=(lo,hi),proposals=[asdict(e) for e in events],opaque=opaque)


def from_selected(root,ss,q,selected, *, bounds,gate,can_enter):
    if selected.get('answer') is not None or not can_enter:
        return selected,dict(state='INHERITED_OR_PROTECTED',proposals=[],opaque=[])
    c=compile_bounds(ss,q,bounds)
    if c['state']!='PROOF_CANDIDATE':return selected,c
    a,b=c['span'];assert ss[c['citation']][a:b]==c['value']
    proof=dict(value=c['value'],citation=c['citation'],anchors=[],key=sha(['QCI-native-comp-v59',q,c['proposals'],a,b]))
    # Native PMR authority must be reconfirmed, not bypassed.
    timeline=[[] for _ in range(c['citation'])]+[[proof]]
    r=gate(root,timeline,'native-qci-v59-compositional-role-span',ss,q)
    c['pmr_returned']=dict(answer=r.get('answer'),citation=r.get('citation'))
    return (r if r.get('answer')==c['value'] and r.get('citation')==c['citation'] else selected),c
