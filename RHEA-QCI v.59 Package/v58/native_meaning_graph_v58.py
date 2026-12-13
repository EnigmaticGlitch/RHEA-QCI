"""RHEA-QCI v0.58 experimental native meaning-construction layer.

A source-independent, bounded compiler of temporal relational propositions.
No transformer, pretrained parser, model embeddings, answer-key lookup or PMR
threshold adjustment. This is not a general semantic understanding system.

Security invariants: text spans remain anchored to original inputs, assertions
carry literal owner and polarity, root authority is delegated to unchanged
semantic_context.gate, and ambiguous/unresolved meaning is never emitted.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
import hashlib
import json
import math
import re
import unicodedata
from typing import Iterable

MAX_SENTENCES = 256
MAX_CHARS = 24000
MAX_EVENTS = 256
MAX_QUERIES = 40
MAX_CLAUSES = 10
MAX_TOKENS = 90

MONTH = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'
YEAR = r'(?:1[0-9]{3}|20[0-9]{2}|21[0-9]{2})'
DATE = rf'(?:{MONTH}\s+\d{{1,2}},?\s+{YEAR}|\d{{1,2}}\s+{MONTH}\s+{YEAR}|{MONTH}\s+{YEAR}|(?:the\s+)?(?:spring|summer|autumn|fall|winter)\s+of\s+{YEAR}|(?:early|late|mid)\s+{YEAR}|{YEAR})'
DATE_PREP = re.compile(rf'\b(?P<prep>in|on|during|from)\s+(?P<date>{DATE})(?![\w/–-])', re.I)
DATE_ANY = re.compile(rf'(?<!\w)(?P<date>{DATE})(?![\w/–-])', re.I)
TOKEN = re.compile(r"[A-Za-z0-9À-ÿ_]+(?:[-'][A-Za-z0-9À-ÿ_]+)*|[^\s]", re.U)
YEAR_ONLY = re.compile(r'^(?:in (?:what|which) year|(?:what|which) year)\b', re.I)
PREFIX_WH = re.compile(r'^(?:when|in (?:what|which) year|(?:what|which) year)\s+', re.I)
UNSAFE = re.compile(r'\b(?:if|unless|although|whether|hypothetically|allegedly|reportedly|supposedly|possibly|perhaps|might|may|could|would|should|planned|proposed|forecast|predicted|expected|denied|claimed|rumored|believed|announced\s+that|said\s+that|reported\s+that|according\s+to|before|after|until|since)\b', re.I)
NEG = re.compile(r'\b(?:did\s+not|was\s+not|were\s+not|never|no\s+longer)\b', re.I)
CORRECTION = re.compile(r'\b(?:that\s+date\s+was\s+(?:wrong|incorrect)|the\s+(?:correct|actual)\s+date\s+(?:was|is)|was\s+later\s+(?:corrected|retracted)|correction\s*:)\b', re.I)
DISPUTE = re.compile(r'\b(?:alternative\s+account|another\s+account|different\s+account|conflicting\s+(?:accounts|reports)|instead|disputed\s+date|revised\s+date)\b', re.I)
TEMP_REL = re.compile(r'\b(?:years?|months?|days?)\s+(?:later|earlier|after|before)|\b(?:later|earlier)\s+than\b',re.I)
RELATIVE = re.compile(r'\b(?:who|which|that)\b', re.I)
APPOSITION = re.compile(r',\s*(?:a|an|the)\s+[a-z][\w-]*(?:\s+[a-z][\w-]*){0,5}\s*,', re.I)
SAFE_RELATIVE = re.compile(r',\s*(?:who|which)\s+[^,.;]{5,150},',re.I)
SAFE_TRAILER = re.compile(r',\s*(?:(?:which|who)\s+.{4,160}|(?:attracting|drawing|bringing|leaving|generating)\s+.{4,160}|with\s+.{4,160})\.?\s*$',re.I)
LEADING_ADVERB = re.compile(r'^\s*(?:initially|first|subsequently|later|eventually)\s*,\s*', re.I)
SPLIT_PERIOD = re.compile(r'\.\s+(?=[A-Z][a-z0-9])')
IRREGULAR = {
    'built':'build','bought':'buy','brought':'bring','began':'begin','begun':'begin',
    'broke':'break','came':'come','chose':'choose','did':'do','drew':'draw',
    'drove':'drive','fell':'fall','found':'find','gave':'give','got':'get',
    'grew':'grow','held':'hold','kept':'keep','knew':'know','led':'lead',
    'left':'leave','lost':'lose','made':'make','met':'meet','ran':'run',
    'read':'read','rose':'rise','sang':'sing','saw':'see','sent':'send',
    'sold':'sell','spoke':'speak','spent':'spend','stood':'stand',
    'taught':'teach','took':'take','told':'tell','wrote':'write','won':'win',
    'was':'be','were':'be','is':'be','are':'be','has':'have','had':'have',
}
# Irregulars are *morphology*, not paraphrase links between distinct meanings.
PAST_PARTICIPLES = set(IRREGULAR)|{'born','shown','known','given','taken','written'}
ARTICLES = {'the','a','an'}
SCOPE_BLOCKERS = {'he','she','it','they','them','him','her','its','this','that','these','those','who','which'}
STOP_CLAUSE = re.compile(r'(?<!\w)(?:and|but)(?!\w)|;', re.I)


def sha(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',',':')).encode()).hexdigest()


def normal(text: str) -> str:
    t = unicodedata.normalize('NFKC',text).casefold()
    t = re.sub(r'[\u2018\u2019]',"'",t)
    t = re.sub(r'[^\w\s-]', ' ', t)
    t = re.sub(r'\s+', ' ', t.replace('-', ' ')).strip()
    return ' '.join(w for i,w in enumerate(t.split()) if i or w not in ARTICLES)


def morphset(v: str) -> frozenset[str]:
    """Candidate spellings reflect inflection only; 'found' vs 'founded' distinct."""
    w=v.casefold().strip()
    if not w or not re.fullmatch(r'[a-z-]+',w):return frozenset()
    if w in IRREGULAR:return frozenset((IRREGULAR[w],))
    if w.endswith('ied') and len(w)>4:return frozenset((w[:-3]+'y',))
    if w.endswith('ed') and len(w)>4:
        parts={w[:-2]}
        if not w.endswith('eed'):parts.add(w[:-1])
        if len(w)>5 and w[-3]==w[-4] and w[-3] not in 'aeiou':parts.add(w[:-3])
        # opened => open, repaired => repair, founded => found.
        return frozenset(parts)
    if w.endswith('ies') and len(w)>4:return frozenset((w[:-3]+'y',))
    if w.endswith('es') and len(w)>4:return frozenset((w[:-2],w[:-1]))
    if w.endswith('s') and len(w)>3:return frozenset((w[:-1],w))
    return frozenset((w,))


def finite_form(word: str) -> bool:
    w=word.lower()
    return w in IRREGULAR and w not in {'is','are','was','were','did','has','had'} or w.endswith('ed') and len(w)>4


@dataclass(frozen=True)
class Token:
    value: str
    start: int
    end: int


@dataclass(frozen=True)
class Term:
    text: str
    start: int
    end: int


@dataclass(frozen=True)
class Event:
    owner: tuple[str,...]
    source: int
    span: tuple[int,int]
    actor: Term | None
    predicate: Term
    patient: Term | None
    date: Term
    voice: str
    polarity: str
    syntax: str
    source_sha256: str


@dataclass(frozen=True)
class Query:
    kind: str
    actor: str
    predicate: str
    patient: str
    year_only: bool
    voice: str
    morphology: tuple[str,...]


@dataclass(frozen=True)
class Evidence:
    event: Event
    query: Query
    value: str
    start: int
    end: int
    strength: str = 'role-exact'


def tokens(s: str,a: int,b: int) -> list[Token]:
    return [Token(z.group(),z.start(),z.end()) for z in TOKEN.finditer(s,a,b)]


def nominal(s: str) -> bool:
    t=normal(s)
    if not t or len(t)>120 or len(t.split())>18:return False
    if any(t==x or t.startswith(x+' ') for x in SCOPE_BLOCKERS):return False
    if re.search(r'\b(?:did|was|were|would|could|might|may|not|never|because|if|that|which|who|while)\b',t):return False
    return True


def phrase(s: str,ts: list[Token],lo: int,hi: int) -> Term|None:
    if lo>=hi:return None
    a,b=ts[lo].start,ts[hi-1].end
    # A directly attached parenthetical acronym belongs to the same entity.
    if b<len(s) and s[b]==')' and '(' in s[a:b] and re.search(r'\([A-Z]{2,8}$',s[a:b]):b+=1
    raw=s[a:b]
    body=raw.strip(' .,;')
    if not nominal(body):return None
    start=a+len(raw)-len(raw.lstrip(' .,;'))
    return Term(body,start,start+len(body))


def query_plans(question: str) -> list[Query]:
    x=question.strip().rstrip('?').strip()
    y=bool(YEAR_ONLY.match(x))
    start=PREFIX_WH.match(x)
    if not start:return []
    body=x[start.end():].strip()
    out={}
    if body.lower().startswith('did '):
        line=body[4:]
        ts=tokens(line,0,len(line))
        for k in range(1,len(ts)):
            predicate=ts[k].value
            if not re.fullmatch(r'[A-Za-z-]+',predicate):continue
            a=line[:ts[k].start].strip();b=line[ts[k].end:].strip()
            if not nominal(a) or (b and not nominal(b)):continue
            m=morphset(predicate)
            if not m:continue
            z=Query('date',a,predicate,b,y,'active',tuple(sorted(m)))
            out[(a.casefold(),predicate.casefold(),b.casefold())]=z
    elif body.lower().startswith(('was ','were ','is ','are ')):
        line=body.split(' ',1)[1]
        ts=tokens(line,0,len(line))
        for k in range(1,len(ts)):
            predicate=ts[k].value
            if not finite_form(predicate) or not re.fullmatch(r'[A-Za-z-]+',predicate):continue
            patient=line[:ts[k].start].strip()
            rest=line[ts[k].end:].strip()
            actor=''
            if rest:
                if not rest.lower().startswith('by '):continue
                actor=rest[3:].strip()
            if not nominal(patient) or actor and not nominal(actor):continue
            m=morphset(predicate)
            z=Query('date',actor,predicate,patient,y,'passive',tuple(sorted(m)))
            out[(patient.casefold(),predicate.casefold(),actor.casefold())]=z
    return list(out.values())[:MAX_QUERIES]


def segment(s: str,a: int,b: int) -> list[tuple[int,int]]|None:
    """Split only boundaries with evidence of an independent predicate/date.

    Coordinates are original offsets; nominal conjunction is never forced to
    become two events. Unknown fragments stay unresolved, not discarded.
    """
    if b-a>1800:return None
    cuts=[]
    previous_cut_end=a
    for m in STOP_CLAUSE.finditer(s,a,b):
        if m.start()<previous_cut_end:continue
        if m.group()==';':
            finish=m.end()
            nxt=re.match(r'\s*(?:and|but)\b\s*',s[finish:b],re.I)
            if nxt:finish+=nxt.end()
            cuts.append((m.start(),finish));previous_cut_end=finish
            continue
        left=s[a:m.start()];right=s[m.end():b]
        # Only split if BOTH sides have their own temporal witness and finite
        # predicate. Prevents splitting a collective named actor.
        if DATE_PREP.search(left) and DATE_PREP.search(right) and any(finite_form(x.group()) for x in re.finditer(r'\b[A-Za-z]+\b',left)) and any(finite_form(x.group()) for x in re.finditer(r'\b[A-Za-z]+\b',right)):
            cuts.append((m.start(),m.end()))
    for m in SPLIT_PERIOD.finditer(s,a,b):cuts.append((m.start(),m.end()))
    cuts.sort()
    if len(cuts)>=MAX_CLAUSES:return None
    intervals=[];cursor=a
    for u,v in cuts:
        if u<cursor:continue
        if s[cursor:u].strip(' .,;'):
            intervals.append((cursor,u))
        cursor=v
    if s[cursor:b].strip(' .,;'):intervals.append((cursor,b))
    return intervals


def scrub(s: str,a: int,b: int) -> tuple[str,str]:
    """Replace harmless appositions with spaces to preserve char offsets.

    If the modifier's status cannot be established, do not reinterpret it.
    """
    region=s[a:b]
    # Semantically dependent or uncertain structures are not direct facts.
    if UNSAFE.search(region):return region,'guarded'
    if CORRECTION.search(region):return region,'correction'
    for m in reversed(list(SAFE_RELATIVE.finditer(region))):
        part=m.group()
        # An undated independent modifier is not allowed to export a date or
        # override a matrix event. This preserves its own unresolved status.
        if DATE_ANY.search(part) or NEG.search(part) or UNSAFE.search(part) or CORRECTION.search(part):return region,'unresolved-relative'
        region=region[:m.start()]+' '*len(part)+region[m.end():]
    for m in reversed(list(APPOSITION.finditer(region))):
        # Can only remove a complete, low-complexity nominal apposition.
        if len(m.group().split())>7:continue
        region=region[:m.start()]+' '*len(m.group())+region[m.end():]
    m=LEADING_ADVERB.match(region)
    if m:region=' '*m.end()+region[m.end():]
    for m in reversed(list(SAFE_TRAILER.finditer(region))):
        part=m.group()
        if DATE_ANY.search(part) or NEG.search(part) or UNSAFE.search(part) or CORRECTION.search(part):return region,'unresolved-dependent-qualifier'
        region=region[:m.start()]+' '*len(part)+region[m.end():]
    return region,'direct'


def components(s: str, a: int,b: int) -> list[tuple[Term|None,Term,Term|None,str]]:
    ts=[t for t in tokens(s,a,b) if re.fullmatch(r'[\w-]+',t.value)]
    if len(ts)>MAX_TOKENS:return []
    out=[]
    # The active and passive grammars are different alternatives; do not
    # absorb 'was/were' into a fictitious actor name.
    for k,t in enumerate(ts):
        if not finite_form(t.value) or k==0:continue
        pred=Term(t.value,t.start,t.end)
        aux=ts[k-1].value.lower()
        passive=(aux in ('was','were','is','are','been') and (aux!='been' or k>=2 and ts[k-2].value.lower() in ('has','have','had')))
        if passive:
            pat=phrase(s,ts,0,k-2 if aux=='been' else k-1)
            if pat is None:continue
            rest=ts[k+1:]
            if rest and rest[0].value.lower()!='by':continue
            act=phrase(s,ts,k+2,len(ts)) if rest and len(rest)>1 else None
            if rest and act is None:continue
            out.append((act,pred,pat,'passive'))
        else:
            # Past-perfect and present-perfect active assertions are still
            # finite events; the auxiliary is not part of the actor.
            actor_end=k-1 if aux in ('had','has','have') else k
            act=phrase(s,ts,0,actor_end)
            pat=phrase(s,ts,k+1,len(ts)) if k+1<len(ts) else None
            if act and (k+1==len(ts) or pat):out.append((act,pred,pat,'active'))
    return out


def one_clause(s: str,i:int,owner:tuple[str,...],a:int,b:int)->tuple[list[Event],list[str]]:
    txt,status=scrub(s,a,b)
    if status!='direct':return [],[status]
    preps=list(DATE_PREP.finditer(txt))
    if not preps:return [],['no-typed-date']
    if len(preps)!=1:return [],['nonunique-date-owner']
    hit=preps[0]
    # More than one year in a clause without an independently segmented event
    # means a date could belong to a qualifier, not the queried predicate.
    if len(list(DATE_ANY.finditer(txt)))!=1:return [],['multiple-temporal-anchors']
    dt=Term(s[a+hit.start('date'):a+hit.end('date')],a+hit.start('date'),a+hit.end('date'))
    if not re.search(YEAR,dt.text):return [],['no-year']
    # Remove time adjunct but leave all other original character offsets.
    z=txt[:hit.start()]+' '* (hit.end()-hit.start())+txt[hit.end():]
    if not z.strip():return [],['no-event']
    if re.search(r'["“”‘’\[\]{}]',z):return [],['opaque-lexical-boundary']
    # A structural boundary not captured by segment() invalidates all events
    # rather than allowing a lone date to borrow a verb from another clause.
    if re.search(r'\b(?:and|but|whereas|however|who|which|that)\b',z,re.I):
        # Coordinate noun conjunction is allowed *only* as a single actor.
        if not re.search(r'\b(?:and|but)\b',z,re.I) or ' and ' not in z.lower() or re.search(r'\b(?:but|whereas|however|who|which|that)\b',z,re.I):
            return [],['unresolved-dependency']
    # Reconstruct a same-length view so every role offset still points to the
    # original source record rather than the transient local clause.
    view=s[:a]+z+s[b:]
    assert len(view)==len(s)
    candidates=components(view,a,b)
    events=[]
    for ac,p,ob,voice in candidates:
        if not (ac or ob):continue
        # Complete event must cover the remaining lexical words. This clause
        # is source-independent, though a structural parse may be ambiguous.
        if re.search(r'\b(?:did|was|were|not|never|no|would|could|might|may|should)\b',z):
            if not (voice=='passive' and re.search(r'\b(?:was|were|been)\b',z)):continue
        if any(x and re.search(r'\b(?:and|but)\b',x.text,re.I) for x in (ac,ob)):
            # Joint entity is exact, but verbal coordination is unsupported.
            x=ac if ac and ' and ' in ac.text.casefold() else ob
            if x and any(finite_form(w) for w in x.text.split()):continue
        if any(s[x.start:x.end]!=x.text for x in (ac,p,ob) if x):continue
        events.append(Event(owner,i,(a,b),ac,p,ob,dt,voice,'affirmed','date-adjunct',hashlib.sha256(s.encode()).hexdigest()))
    # Multiple distinct frame candidates are not collapsed by question fit.
    keys={(e.actor.text if e.actor else '',e.predicate.text,e.patient.text if e.patient else '',e.voice) for e in events}
    if len(keys)!=1:return [],['ambiguous-role-parse' if keys else 'no-complete-role-parse']
    return events,[]


@dataclass(frozen=True)
class NegativeEvent:
    source: int
    actor: str
    predicate: str
    patient: str
    date: str
    voice: str


def negative_event(source: int, body: str) -> NegativeEvent|None:
    """Typed explicit denial, never an affirmative witness.

    Reported, quoted, conditional and uncertain negatives are not promoted to
    narrator facts by this adapter. No pronoun identity is guessed.
    """
    if UNSAFE.search(body) or CORRECTION.search(body):return None
    anchors=list(DATE_PREP.finditer(body))
    if len(anchors)!=1 or len(list(DATE_ANY.finditer(body)))!=1:return None
    hit=anchors[0]
    date=hit['date']
    z=(body[:hit.start()]+' '+body[hit.end():]).strip(' .,;')
    m=re.fullmatch(r'(?P<actor>[^.;:,]{2,130}?)\s+did\s+not\s+(?P<verb>[A-Za-z-]+)\s+(?P<patient>[^.;:,]{2,130})',z,re.I)
    if m and nominal(m['actor']) and nominal(m['patient']):
        return NegativeEvent(source,m['actor'],m['verb'],m['patient'],date,'active')
    m=re.fullmatch(r'(?P<patient>[^.;:,]{2,130}?)\s+(?:was|were)\s+not\s+(?P<verb>[A-Za-z-]+)(?:\s+by\s+(?P<actor>[^.;:,]{2,130}))?',z,re.I)
    if m and nominal(m['patient']) and (not m['actor'] or nominal(m['actor'])):
        return NegativeEvent(source,m['actor'] or '',m['verb'],m['patient'],date,'passive')
    return None


def contradicts(e: Event,n: NegativeEvent,aliases:dict[str,str])->bool:
    if normal(e.date.text)!=normal(n.date):return False
    if not morphset(e.predicate.text).intersection(morphset(n.predicate)):return False
    if not e.patient or not entity_equal(e.patient.text,n.patient,aliases):return False
    if n.actor and (not e.actor or not entity_equal(e.actor.text,n.actor,aliases)):return False
    return True


def make_aliases(sentences:list[str])->dict[str,str]:
    aliases={};contested=set()
    for s in sentences:
        # Only explicit naming adjacency, never an external thesaurus.
        for m in re.finditer(r'\b(?P<full>(?:The |the )?[A-Z][A-Za-z\-]+(?:\s+[A-Z][A-Za-z\-]+){0,5})\s*\((?P<abbr>[A-Z]{2,8})\)',s):
            full=normal(m['full']);short=normal(m['abbr'])
            if short in aliases and aliases[short]!=full:contested.add(short)
            else:aliases[short]=full
    return {k:v for k,v in aliases.items() if k not in contested}


def entity_equal(a:str,b:str,aliases:dict[str,str])->bool:
    def canon(v):
        x=re.sub(r'\s*\([A-Z]{2,8}\)?$','',v).strip()
        n=normal(x)
        return aliases.get(n,n)
    return bool(a and b and canon(a)==canon(b))


def match(q:Query,e:Event,aliases:dict[str,str])->bool:
    if q.voice!=e.voice and q.voice=='passive' and e.voice=='active':
        # Passive question can be aligned with explicit active source roles,
        # but only when the roles are fully specified.
        pass
    elif q.voice!=e.voice and q.voice=='active' and e.voice=='passive':
        if not e.actor:return False
    elif q.voice!=e.voice:return False
    if not set(q.morphology).intersection(morphset(e.predicate.text)):return False
    if q.actor:
        if not e.actor or not entity_equal(q.actor,e.actor.text,aliases):return False
    elif q.voice=='active':return False
    if q.patient:
        if not e.patient or not entity_equal(q.patient,e.patient.text,aliases):return False
    elif q.voice=='active' and e.patient:
        # A bare intransitive question cannot attach to a different action
        # with an unmentioned object unless the source is truly intransitive.
        return False
    return True


def compile_graph(sentences:list[str],question:str, graph, bounds) -> dict:
    """Compile independent native source facts, then align typed query roles."""
    bd=bounds(sentences,question)
    if not bd:return dict(state='INVALID_BOUNDS',query=[],events=[],opaque=[],candidates=[],history=[])
    scope,actual,h=bd
    qs=query_plans(actual)
    if not qs:return dict(state='NO_QUERY_PLAN',query=[],events=[],opaque=[],candidates=[],history=[])
    if len(sentences)>MAX_SENTENCES or sum(len(x) for x in sentences[:h])>MAX_CHARS:
        return dict(state='INVALID_BOUNDS',query=[],events=[],opaque=[],candidates=[],history=[])
    opaque=[];events=[];alias_sources=[]
    for i,s in enumerate(sentences[:h]):
        g=graph(s,i)
        if g['malformed']:
            opaque.append(dict(source=i,why='malformed-context'))
            continue
        for c in g['opaque']:
            if c['owner']==scope:opaque.append(dict(source=i,span=(c['start'],c['end']),why='opaque-context'))
        for c in g['claims']:
            if c['owner']!=scope or c['kind']!='plain':continue
            raw=s[c['start']:c['end']]
            if not UNSAFE.search(raw) and not CORRECTION.search(raw) and not NEG.search(raw):alias_sources.append(raw)
            segments=segment(s,c['start'],c['end'])
            if segments is None:opaque.append(dict(source=i,span=(c['start'],c['end']),why='segmentation-overflow'));continue
            for a,b in segments:
                e,why=one_clause(s,i,scope,a,b)
                if why:opaque.append(dict(source=i,span=(a,b),why=';'.join(why)))
                events.extend(e)
                if len(events)>MAX_EVENTS:
                    return dict(state='OVERFLOW',query=[asdict(q) for q in qs],events=[],opaque=[],candidates=[],history=[])
    aliases=make_aliases(alias_sources)
    negatives=[]
    for o in opaque:
        if 'span' not in o:continue
        body=sentences[o['source']][slice(*o['span'])]
        n=negative_event(o['source'],body)
        if n:negatives.append(n)
    candidates=[];blocked=[];history=[]
    for t in range(h):
        relevant=[(q,e) for q in qs for e in events if e.source<=t and match(q,e,aliases)]
        # A candidate is admissible only if its representation can be derived
        # from source grammar without seeing the answer label.
        spans={}
        for q,e in relevant:
            v=e.date.text
            a,b=e.date.start,e.date.end
            if q.year_only:
                years=list(re.finditer(YEAR,v))
                if len(years)!=1:continue
                a=e.date.start+years[0].start();b=e.date.start+years[0].end()
                v=sentences[e.source][a:b]
            if v!=sentences[e.source][a:b]:raise AssertionError('source-span integrity')
            key=(e.source,e.span,e.date.start,e.date.end,e.predicate.start,e.actor.start if e.actor else -1,e.patient.start if e.patient else -1)
            spans[key]=Evidence(e,q,v,a,b)
        cs=list(spans.values())
        # Unknown same-owner relation or explicit correction is not compatible
        # with promotion from no representation to newly asserted proof.
        veto=[]
        for o in opaque:
            if o['source']>t:continue
            body=sentences[o['source']][slice(*o['span'])] if 'span' in o else sentences[o['source']]
            if CORRECTION.search(body) and cs:veto.append(dict(o,why='unresolved-date-correction'))
            if DISPUTE.search(body) and cs:
                # An unattributed alternative-date clause without a complete
                # typed owner is a contradiction/ambiguity, never a license to
                # retain the earlier date. Conservative when provenance lacks
                # sufficient reference to establish which event changed.
                veto.append(dict(o,why='unresolved-alternative-account'))
            if TEMP_REL.search(body) and cs:
                # A relative temporal reference about the *same actor and
                # predicate* remains an unresolved competing event until its
                # arithmetic/provenance can be reconstructed and reconciled.
                for e in cs:
                    q=e.query
                    if q.actor and normal(q.actor) in normal(body) and any(morphset(t.value)&set(q.morphology) for t in tokens(body,0,len(body))):
                        veto.append(dict(o,why='unresolved-relative-time-same-role'));break
            if cs and DATE_PREP.search(body):
                # Repeated finite predicate with a separate temporal witness
                # but elided subject ("X moved Y in 1989 and moved Y in 1990")
                # cannot be erased by rejecting that unfinished branch.
                for e in cs:
                    q=e.query
                    if o['source']==e.event.source and q.patient and normal(q.patient) in normal(body) and any(morphset(t.value)&set(q.morphology) for t in tokens(body,0,len(body))):
                        veto.append(dict(o,why='unresolved-elliptic-sibling-date'))
                        break
            if NEG.search(body) and cs:
                # An omitted/pronominal patient within the same source line,
                # with exact cited agent and predicate, is a live competing
                # claim; RHEA may not silently assume the pronoun unrelated.
                if re.search(r'\b(?:it|this|that|they)\s+(?:was|were|is|are)\s+not\s+[A-Za-z-]+\s+by\s+',body,re.I):
                    for e in cs:
                        q=e.query
                        if o['source']==e.event.source and q.actor and normal(q.actor) in normal(body) and any(morphset(t.value)&set(q.morphology) for t in tokens(body,0,len(body))):
                            veto.append(dict(o,why='unresolved-pronominal-negation'))
                            break
                relevant=[n for n in negatives if n.source==o['source'] and any(contradicts(e.event,n,aliases) for e in cs)]
                for n in relevant:veto.append(dict(o,why='typed-exact-negative',negative=asdict(n)))
                # Unknown polarity with explicit same-role lexical tokens must
                # be investigated, not converted into a new positive.
                if not relevant and not any(n.source==o['source'] for n in negatives):
                    for e in cs:
                        if all(normal(x) in normal(body) for x in (e.query.actor,e.query.patient) if x) and any(w in normal(body) for w in e.query.morphology):
                            veto.append(dict(o,why='unparsed-same-role-negative'));break
            # Scoped reports/modals do not become narrator assertions, but
            # merely mentioning a second possible date cannot revoke a
            # separate directly witnessed event.
        values=sorted({x.value for x in cs},key=str.casefold)
        # One exact value only, one event semantics. Repeated identical proof
        # may have distinct sources; deterministic source selection.
        ok=len(values)==1 and not veto
        history.append(dict(step=t+1,candidates=len(cs),values=values,veto=veto,entropy=round(math.log2(len(values)),6) if values else None,state='PROOF_CANDIDATE' if ok else 'AMBIGUOUS' if values else 'NO_REPRESENTATION'))
        candidates.append(cs if ok else [])
    return dict(state=history[-1]['state'] if history else 'NO_REPRESENTATION',query=[asdict(q) for q in qs],events=[asdict(e) for e in events],opaque=opaque,aliases=aliases,history=history,candidates=candidates)


def proof_timeline(compiled:dict,question:str,sentences:list[str])->list[list[dict]]:
    out=[]
    for cs in compiled['candidates']:
        if not cs:out.append([]);continue
        e=min(cs,key=lambda x:(x.event.source,x.start,x.end))
        proof = dict(value=e.value,citation=e.event.source,anchors=[],key=sha(['QCI-native-meaning-v58',e.event.owner,question,asdict(e.event),e.start,e.end]))
        assert sentences[proof['citation']][e.start:e.end]==proof['value']
        out.append([proof])
    return out


def from_selected(root,sentences,question,selected, *, graph,bounds,gate,can_enter:bool):
    """Conservative fallback. Never modify a prior admitted PMR answer."""
    inherited=selected.get('answer')
    if inherited is not None:
        # The v0.56 polyphasic proposal may include a *trailing gerund
        # clause* in a temporal answer. This branch cannot generate an answer
        # unless a separate, source-independent role graph proves the exact
        # date at the same citation and native PMR re-admits that proof.
        suffix=re.fullmatch(rf'(?P<date>{DATE})(?:,\s+(?:attracting|drawing|bringing|leaving|generating)\s+.+|\s+(?:and|but)\s+[A-Za-z-]+\s+.+)', inherited,re.I)
        if not suffix or not PREFIX_WH.match(question.strip()):
            return selected, dict(state='INHERITED_OR_PROTECTED',history=[],events=[],query=[],opaque=[],aliases={})
        compiled=compile_graph(sentences,question,graph,bounds)
        trace={k:v for k,v in compiled.items() if k!='candidates'}
        if compiled['state']!='PROOF_CANDIDATE':return selected,trace
        cs=compiled['candidates'][-1]
        if len({e.value for e in cs})!=1 or cs[0].value!=suffix['date'] or cs[0].event.source!=selected['citation']:
            return selected,trace
        tl=proof_timeline(compiled,question,sentences)
        r=gate(root,tl,'native-qci-v58-typed-date-projection',sentences,question)
        if r.get('answer')==suffix['date'] and r.get('citation')==selected['citation']:
            trace['projection']=dict(previous=inherited,corrected=r['answer'],native_reauthorized=True)
            return r,trace
        return selected,trace
    if not can_enter:
        return selected, dict(state='INHERITED_OR_PROTECTED',history=[],events=[],query=[],opaque=[],aliases={})
    compiled=compile_graph(sentences,question,graph,bounds)
    trace={k:v for k,v in compiled.items() if k!='candidates'}
    if compiled['state']!='PROOF_CANDIDATE':return selected,trace
    tl=proof_timeline(compiled,question,sentences)
    r=gate(root,tl,'native-qci-v58-meaning-graph',sentences,question)
    trace['pmr_returned']=dict(answer=r.get('answer'),citation=r.get('citation'),roots=r.get('trace',[])[-1] if r.get('trace') else None)
    if r.get('answer') is None:return selected,trace
    return r,trace
