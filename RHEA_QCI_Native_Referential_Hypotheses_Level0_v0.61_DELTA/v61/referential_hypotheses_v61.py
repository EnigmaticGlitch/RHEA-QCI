"""RHEA-QCI v0.61: bounded, source-licensed referential hypotheses.

Adds two auditable inference capabilities only after native v0.60 abstains:
* unique adjacent sentential neuter-reference binding;
* report-local explicitly stated predicate equivalence.

Hypotheses may be represented without becoming proofs. Every new proof is
source-span aligned and must pass the UNMODIFIED RHEA-PMR gate. No LLM,
external parser/embedding, neural model, learned synonym table, or source
answer oracle is used. This is not open-domain natural-language understanding.
"""
from __future__ import annotations
from dataclasses import dataclass,asdict
import hashlib,re,collections
from native_meaning_graph_v58 import (DATE,DATE_ANY,DATE_PREP,YEAR,NEG,CORRECTION,
 DISPUTE,TEMP_REL,UNSAFE,MAX_CHARS,MAX_SENTENCES,normal,morphset,sha)
from compositional_span_v59 import expanded_query_plans

# Exact forms intentionally narrow: open grammatical cases remain unresolved.
REF_EVENT=re.compile(rf'^\s*(?P<pron>It)\s+was\s+(?P<verb>[A-Za-z-]{{4,35}})\s+(?:in|on|during)\s+(?P<date>{DATE})\s*[.!]?\s*$',re.I)
SIMPLE_ANT=re.compile(r'^\s*(?P<name>(?:The|A|An)\s+[a-z][a-z-]{2,45})\s+(?:was|is|stood|remained)\s+(?P<property>[a-z][a-z-]{3,40})\s*[.!]?\s*$',re.I)
DUAL_ANT=re.compile(r'^\s*(?P<left>(?:The|A|An)\s+[a-z][a-z-]{2,45})\s+and\s+(?P<right>(?:the|a|an)\s+[a-z][a-z-]{2,45})\s+were\s+(?:[a-z][a-z-]{3,40})\s*[.!]?\s*$',re.I)
# Source-author licensing applies to a named document scope, not generic
# universal synonymy: X is meant to denote Y in this report only.
DEFINITION=re.compile(r'^\s*In\s+this\s+report\s*,\s*(?P<left>[a-z][a-z-]{3,35})\s+means\s+(?P<right>[a-z][a-z-]{3,35})\s*[.]?\s*$',re.I)
SIMPLE_EVENT=re.compile(rf'^\s*(?P<patient>(?:The|A|An)\s+[a-z][a-z-]{{2,45}})\s+was\s+(?P<verb>[A-Za-z-]{{4,35}})\s+(?:in|on|during)\s+(?P<date>{DATE})\s*[.!]?\s*$',re.I)
BLOCK=re.compile(r'\b(?:if|unless|might|may|could|allegedly|reportedly|possibly|perhaps|planned|announced|reported|said|claimed|before|after|despite|cancelled|proposed|attempted|funded|began|expected)\b|["“”\[\]{};:]',re.I)

@dataclass(frozen=True)
class Hypothesis:
    kind:str
    actor:str
    predicate:str
    patient:str
    date:str
    date_source:int
    date_span:tuple[int,int]
    referent_source:int
    referent_span:tuple[int,int]
    definition_source:int|None
    definition_span:tuple[int,int]|None
    sources_sha256:tuple[str,...]


def _source_plain(s,i,scope,graph):
    g=graph(s,i)
    if g.get('malformed'):return False
    return any(c.get('owner')==scope and c.get('kind')=='plain' and
               s[c['start']:c['end']].strip().rstrip('.')==s.strip().rstrip('.')
               for c in g.get('claims',[]))


def _dated(m,s,i,kind,patient,ref_source,ref_span,def_source=None,def_span=None):
    ds=m.span('date'); date=s[ds[0]:ds[1]]
    return Hypothesis(kind,'',m['verb'],patient,date,i,ds,ref_source,ref_span,
      def_source,def_span,())


def _safe(ss,h):
    # A still-unresolved correction is never neutralized to make a proof.
    # This is deliberately conservative and may over-abstain.
    pronoun_dates=[]
    for s in ss[:h]:
        if (CORRECTION.search(s) or DISPUTE.search(s) or TEMP_REL.search(s)
            or NEG.search(s) or UNSAFE.search(s)):
            return False
        if REF_EVENT.fullmatch(s):
            pronoun_dates.append(REF_EVENT.fullmatch(s)['date'])
    # Multiple independently dated pronoun events need persistent identity
    # reconciliation, even if only the first has an overt antecedent.
    if len(set(pronoun_dates))>1:return False
    return True


def _coref(ss,scope,h,graph):
    propositions=[]; unresolved=[]
    for i in range(1,h):
        s=ss[i]
        m=REF_EVENT.fullmatch(s)
        if not m:continue
        if BLOCK.search(s) or len(list(DATE_ANY.finditer(s)))!=1:continue
        if not _source_plain(s,i,scope,graph):continue
        preceding=ss[i-1]
        if not _source_plain(preceding,i-1,scope,graph):continue
        ma=SIMPLE_ANT.fullmatch(preceding)
        dual=DUAL_ANT.fullmatch(preceding)
        if dual:
            unresolved.append(dict(source=i,antecedent_source=i-1,kind='COMPETING_REFERENTS',
                labels=[dual['left'],dual['right']]))
            continue
        if ma is None:continue
        name=ma['name']
        # Must be one overt syntactic subject. Do not bind through another
        # prepositional/complement entity, coordination or implicit role.
        if any(w in name.casefold().split() for w in ('and','or','of')):continue
        p=_dated(m,s,i,'adjacent-neuter-referent',name,i-1,ma.span('name'))
        propositions.append(p)
    return propositions,unresolved


def _defined(ss,scope,h,graph):
    defs=collections.defaultdict(list)
    for i,s in enumerate(ss[:h]):
        m=DEFINITION.fullmatch(s)
        if not m or not _source_plain(s,i,scope,graph):continue
        if BLOCK.search(s):continue
        a,b=normal(m['left']),normal(m['right'])
        if a==b:continue
        defs[a].append((b,i,m.span()))
    contradictory={a for a,rows in defs.items() if len({b for b,_,_ in rows})>1}
    props=[];disputes=[]
    for i,s in enumerate(ss[:h]):
        m=SIMPLE_EVENT.fullmatch(s)
        if not m or BLOCK.search(s) or not _source_plain(s,i,scope,graph):continue
        if len(list(DATE_ANY.finditer(s)))!=1:continue
        verb=normal(m['verb'])
        if any(morphset(verb) & morphset(term) for term in contradictory):
            disputes.append(dict(source=i,kind='CONTESTED_LEXICAL_IDENTITY',term=verb));continue
        for key,edges in defs.items():
            if not (morphset(verb) & morphset(key)):continue
            for meaning,j,sp in edges:
                p=_dated(m,s,i,'source-defined-predicate',m['patient'],i,m.span('patient'),j,sp)
                # Store source-expressed mapping target for q matching below.
                props.append((p,meaning))
    return props,disputes,contradictory


def compile_hypotheses(ss,q,*,bounds,graph,with_coref=True,with_definitions=True):
    bd=bounds(ss,q)
    if bd is None:return dict(state='INVALID_BOUNDS',hypotheses=[],ambiguities=[])
    scope,q,h=bd
    if h>MAX_SENTENCES or sum(len(s) for s in ss[:h])>MAX_CHARS:
        return dict(state='INVALID_BOUNDS',hypotheses=[],ambiguities=[])
    plans=[p for p in expanded_query_plans(q) if p.kind=='date' and p.voice=='passive' and not p.actor and p.patient]
    if not plans:return dict(state='NO_ADMISSIBLE_QUERY_PLAN',hypotheses=[],ambiguities=[])
    if not _safe(ss,h):return dict(state='AUTHORITY_UNRESOLVED',hypotheses=[],ambiguities=[])
    corefs,amb=_coref(ss,scope,h,graph) if with_coref else ([],[])
    mapped,other,contested=_defined(ss,scope,h,graph) if with_definitions else ([],[],set());amb+=other
    candidates=[]
    for p in corefs:
        for z in plans:
            if normal(z.patient)==normal(p.patient) and morphset(p.predicate)&set(z.morphology):
                candidates.append((p,z))
    for p,semantic_term in mapped:
        for z in plans:
            # A mapping licenses one predicate only in this source, not a
            # generic word-embedding substitution.
            if normal(z.patient)==normal(p.patient) and morphset(semantic_term)&set(z.morphology):
                candidates.append((p,z))
    if not candidates:
        return dict(state='AMBIGUOUS_REFERENTS' if amb else 'NO_REPRESENTATION',
                    hypotheses=[],ambiguities=amb)
    resolved=[]
    for h0,z in candidates:
        d=h0.date; sp=h0.date_span
        if z.year_only:
            yr=list(re.finditer(YEAR,d))
            if len(yr)!=1:continue
            sp=(sp[0]+yr[0].start(),sp[0]+yr[0].end())
            d=ss[h0.date_source][slice(*sp)]
        h1=Hypothesis(h0.kind,h0.actor,h0.predicate,h0.patient,d,h0.date_source,sp,
            h0.referent_source,h0.referent_span,h0.definition_source,h0.definition_span,
            tuple(hashlib.sha256(ss[k].encode()).hexdigest() for k in sorted({h0.date_source,h0.referent_source}
                |({h0.definition_source} if h0.definition_source is not None else set()))))
        assert ss[h1.date_source][slice(*h1.date_span)]==h1.date
        resolved.append(h1)
    # A competing referent that would change the query's owner vetoes the
    # date even if one candidate matched the requested label.
    if amb:return dict(state='AMBIGUOUS_REFERENTS',hypotheses=[asdict(x) for x in resolved],ambiguities=amb)
    if not resolved:return dict(state='NO_REPRESENTATION',hypotheses=[],ambiguities=[])
    unique={(p.date,p.date_source,p.date_span) for p in resolved}
    if len({p.date for p in resolved})>1:
        return dict(state='COMPETING_EVENT_DATES',hypotheses=[asdict(x) for x in resolved],ambiguities=[])
    if len(unique)>1:
        # Matching value from two different sources is allowed only if both
        # supply an independently grounded, exact equivalent assertion.
        # For now keep hypotheses rather than heuristically selecting a source.
        return dict(state='MULTIPLE_PROOFS_UNRESOLVED',hypotheses=[asdict(x) for x in resolved],ambiguities=[])
    return dict(state='PROOF_CANDIDATE',hypotheses=[asdict(x) for x in resolved],ambiguities=[])


def from_selected(root,ss,q,selected,*,bounds,graph,gate,can_enter,with_coref=True,with_definitions=True):
    if not can_enter or selected.get('answer') is not None:
        return selected,dict(state='INHERITED_OR_PROTECTED',hypotheses=[],ambiguities=[])
    c=compile_hypotheses(ss,q,bounds=bounds,graph=graph,with_coref=with_coref,with_definitions=with_definitions)
    if c['state']!='PROOF_CANDIDATE':return selected,c
    h=c['hypotheses'][0]
    assert ss[h['date_source']][slice(*h['date_span'])]==h['date']
    proof=dict(value=h['date'],citation=h['date_source'],anchors=[],key=sha(['QCI-v61',q,h]))
    tl=[[] for _ in range(h['date_source'])]+[[proof]]
    result=gate(root,tl,'native-qci-v61-referential-reconciliation',ss,q)
    c['pmr_returned']=dict(answer=result.get('answer'),citation=result.get('citation'))
    trace=result.get('trace') or []
    trusted=bool(trace and trace[-1].get('local_roots') and trace[-1].get('parent_roots')==trace[-1].get('local_roots'))
    if not trusted or result.get('answer')!=h['date'] or result.get('citation')!=h['date_source']:
        return selected,c
    return result,c
