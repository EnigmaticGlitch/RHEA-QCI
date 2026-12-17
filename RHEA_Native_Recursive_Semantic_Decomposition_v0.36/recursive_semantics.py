"""Native QCI symbolic event graph. No trained parser, model, or answer-option ranking.
Conservative bounded grammar; semantic proof ingress to existing native PMR.
"""
from dataclasses import dataclass,asdict
import re
import semantic_context as old
from clause_decomposition import decompose

LEX={
 "found":("founded","established"),"buy":("bought","purchased"),"build":("built","constructed"),
 "write":("wrote","written","authored"),"publish":("published",),"visit":("visited",),
 "hire":("hired",),"thank":("thanked",),"invite":("invited",),"reward":("rewarded",),
 "assist":("assisted",),"approve":("approved",),"reject":("rejected",),"inspect":("inspected",),
 "notify":("notified",),"release":("released",),"open":("opened",),"close":("closed",),
 "design":("designed",),"create":("created",),"discover":("discovered",),"invent":("invented",),
 "lead":("led",),"rule":("ruled",),"win":("won",),"enter":("entered",),"attack":("attacked",),
 "leave":("left",),"develop":("developed",),"start":("started",),"end":("ended",),
 "form":("formed",),"produce":("produced",),"introduce":("introduced",),"name":("named",),
 "readjust":("readjusted",),"acquire":("acquired",),"sell":("sold",),"receive":("received",),
 "elect":("elected",),"appoint":("appointed",),"join":("joined",),"move":("moved",),
 "die":("died",),"begin":("began",),"contain":("contained","contains"),"include":("included","includes"),
 "sign":("signed",),"launch":("launched",),"conduct":("conducted",),"settle":("settled",),
 "reach":("reached",),"lift":("lifted",),"exhume":("exhumed",),"fall":("fell",),"land":("landed",),
 "lose":("lost",),"face":("faced",),"comprise":("comprised","comprises"),
}
FORMS={f:k for k,forms in LEX.items() for f in (k,*forms)}
FORMS.update(construct="build",establish="found",purchase="buy",author="write")
PAST={f:k for k,forms in LEX.items() for f in forms}
PAT="|".join(sorted(map(re.escape,PAST),key=len,reverse=True))
BASE="|".join(sorted(map(re.escape,FORMS),key=len,reverse=True))
DATE=r"(?:\d{4}(?:[–-]\d{4})?|(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4})"
NUM=r"(?:\d[\d,]*(?:\.\d+)?|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred)"
TERM=r"[\w][\w .&'’–-]{0,100}?"
COP=r"is|are|was|were"
MODAL=r"\b(?:may|might|could|would|should|plans? to|planned to|intends? to|intended to|hopes? to|hoped to|allegedly|reportedly|possibly|perhaps|if|unless|whether|supposedly|expected to|about to|attempted to|tried to)\b"
BLOCK=r"\b(?:and|or|but|although|because|which|that|who|whose|while|whereas|not|never|according|before|after|until|since|during|when|in|on|at|by|from|to|with|without|has|have|had|is|are|was|were|did|does|do)\b"
def norm(s):
    return old.norm(s.replace("’","'"))
def term(s):
    return bool(re.fullmatch(TERM,s.strip(),re.UNICODE)) and len(s.split())<=10 and not re.search(BLOCK,s,re.I) and not re.search(MODAL,s,re.I)
def val(s):return s.strip()
def full(p,s):return re.fullmatch(p,s.strip().rstrip("."),re.I)
@dataclass(frozen=True)
class Atom:
    scope:tuple
    subject:str
    relation:str
    object:str
    surface:str
    subject_surface:str
    time:str|None
    place:str|None
    polarity:bool
    modality:str
    citations:tuple
    clause_span:tuple|None=None
    inherited_subject:str|None=None

def atom(scope,a,r,b,i,*,time=None,place=None,positive=True,modality="asserted",anchors=()):
    if not term(a) or (b and not term(b)):return None
    return Atom(scope,norm(a),r,norm(b),val(b),val(a),time,place,positive,modality,tuple(dict.fromkeys((*anchors,i))))

def qualifiers(s):
    # Pull explicit final temporal/location adjuncts, not arbitrary words.
    t=None;place=None
    m=re.search(rf" (?:in|on) ({DATE})$",s,re.I)
    if m:t=m[1];s=s[:m.start()]
    m=re.search(rf" (?:in|at) ({TERM})$",s,re.I)
    if m and term(m[1]) and not re.fullmatch(DATE,m[1],re.I):
        place=m[1];s=s[:m.start()]
    if t is None:
        m=re.search(rf" (?:in|on) ({DATE})$",s,re.I)
        if m:t=m[1];s=s[:m.start()]
    return s,t,place

def simple(s,scope,i,anchors=()):
    s=s.strip().rstrip(".");modal=bool(re.search(MODAL,s,re.I))
    # Modal facts are not promoted; unparsed related modal clauses stay inert.
    if modal:return []
    # Explicit date fronting.
    front=None
    m=re.match(rf"(?:In|On) ({DATE}),\s*",s,re.I)
    if m:front=m[1];s=s[m.end():]
    # Explicit quantity argument; a colon may introduce an enumeration but
    # the count itself must be overtly asserted.
    m=full(rf"({TERM}) (?:has|have|had|contains|contained|consists? of|comprises|comprised) ({NUM}) ({TERM})(?:: .+|, each .+)?",s)
    if m and term(m[3]):
        a=atom(scope,m[1],"count:"+norm(m[3]),m[2],i,time=front,anchors=anchors)
        if a:return [a]
    m=full(rf"There (?:are|were) ({NUM}) ({TERM}) in ({TERM})",s)
    if m and term(m[2]):
        a=atom(scope,m[3],"count:"+norm(m[2]),m[1],i,time=front,anchors=anchors)
        if a:return [a]
    # Locations and labels are distinct predicates, not general equivalence.
    for pattern,rel in (
        (rf"({TERM}) (?:{COP}) (?:located|situated|based) in ({TERM})","located"),
        (rf"({TERM}) (?:{COP}) in ({TERM})","located"),
        (rf"({TERM}) (?:{COP}) (?:also )?(?:known as|called|named) ({TERM})","label"),
        (rf"({TERM}) (?:{COP}) (?:not )?({TERM})","is"),
        (rf"({TERM}) consists of ({TERM})","consist"),
        (rf"({TERM}) (?:has|have|had) ({TERM})","has"),
        (rf"({TERM}) (?:{COP}) the capital of ({TERM})","capital_of"),
    ):
        # Specialized patterns below have precedence over general copula.
        if rel=="is":continue
        m=full(pattern,s)
        if m:
            a=atom(scope,m[1],rel,m[2],i,time=front,anchors=anchors)
            if a:return [a]
    m=full(rf"({TERM}) (?:{COP}) born (?:in|on) ({DATE})",s)
    if m:
        a=atom(scope,m[1],"born","",i,time=m[2],anchors=anchors)
        return [a] if a else []
    m=full(rf"({TERM}) (?:{COP}) born in ({TERM})",s)
    if m:
        a=atom(scope,m[1],"born","",i,place=m[2],anchors=anchors)
        return [a] if a else []
    # Passive with explicit date followed by a by-agent phrase. Agent list
    # may be structurally opaque: emit only the patient/date proposition,
    # never guess a single actor from the coordinated phrase.
    m=full(rf"({TERM}) (?:{COP}) (not )?(first )?({PAT})(?: (?:in|at) ({TERM}))? (?:in|on) ({DATE}) by (.+)",s)
    if m and (not m[5] or term(m[5])) and not re.search(r"\b(?:not|never|if|although|but|while)\b",m[7],re.I):
        a=atom(scope,m[1],"passive:"+("first:" if m[3] else "")+PAST[m[4].lower()],"",i,time=m[6],place=m[5],positive=not m[2],anchors=anchors)
        if a:
            # If the agent is an unambiguous term, preserve the full role frame as well.
            b=atom(scope,m[7],PAST[m[4].lower()],m[1],i,time=m[6],place=m[5],positive=not m[2],anchors=anchors)
            return [a]+([b] if b else [])
    body,t,place=qualifiers(s);t=t or front
    # Passive and explicit negation precede active parsing.
    m=full(rf"({TERM}) (?:{COP}) (not )?({PAT}) by ({TERM})",body)
    if m:
        a=atom(scope,m[4],PAST[m[3].lower()],m[1],i,time=t,place=place,positive=not m[2],anchors=anchors)
        if a:return [a]
    m=full(rf"({TERM}) (?:{COP}) (not )?(first )?({PAT})",body)
    if m:
        a=atom(scope,m[1],"passive:"+("first:" if m[3] else "")+PAST[m[4].lower()],"",i,time=t,place=place,positive=not m[2],anchors=anchors)
        if a:return [a]
    m=full(rf"({TERM}) did not ({BASE}) ({TERM})",body)
    if m:
        a=atom(scope,m[1],FORMS[m[2].lower()],m[3],i,time=t,place=place,positive=False,anchors=anchors)
        if a:return [a]
    m=full(rf"({TERM}) ({PAT})(?: ({TERM}))?",body)
    if m:
        a=atom(scope,m[1],PAST[m[2].lower()],m[3] or "",i,time=t,place=place,anchors=anchors)
        if a:return [a]
    m=full(rf"({TERM}) (?:{COP}) (not )?({TERM})",s)
    if m and not re.search(rf"\b(?:{PAT})\b",m[3],re.I):
        a=atom(scope,m[1],"is",m[3],i,positive=not m[2],anchors=anchors)
        if a:return [a]
    return []

def parse_graph(sentences,scope):
    facts=[];unknown=[];last=None
    for i,text in enumerate(sentences):
        z=old.tag_scope(text)
        if not z or z[0]!=scope:continue
        s=z[1].strip().rstrip(".")
        if not s:continue
        # A semicolon separates explicitly complete statements, not a subordinate clause.
        cursor=0
        for raw_clause in s.split(";"):
            clause=raw_clause
            shift=cursor+len(raw_clause)-len(raw_clause.lstrip())
            cursor+=len(raw_clause)+1
            clause=clause.strip();anchors=()
            # Only an immediately preceding, single-mentioned entity can bind it.
            # No transfer between attribution scopes.
            if re.match(r"^(?:It|He|She) ",clause,re.I):
                if last is None:
                    unknown.append((i,clause));continue
                prev,pi=last;clause=prev+" "+clause.split(" ",1)[1];anchors=(pi,)
            elif re.match(r"^(?:They|This|That|These|Those) ",clause,re.I):
                unknown.append((i,clause));last=None;continue
            # Explicit appositive type, entity retained in the main clause.
            app=full(rf"({TERM}), (?:a|an|the) ({TERM}), (.+)",clause)
            if app and term(app[1]) and term(app[2]):
                main=simple(app[1]+" "+app[3],scope,i,anchors)
                typ=atom(scope,app[1],"is",app[2],i,anchors=anchors)
                out=([typ] if typ else [])+main if main else []
            else:
                # A right-edge relative 'X ... Y, which ...' attaches to
                # the explicit preceding object only. No inferred actor.
                rel=full(r"(.+), which (.+)",clause)
                out=[]
                if rel:
                    main=simple(rel[1],scope,i,anchors)
                    if len(main)==1 and main[0].object and main[0].relation not in ("is","has","located","label"):
                        sub=simple(main[0].surface+" "+rel[2],scope,i,anchors)
                        if sub:out=main+sub
                if not out:out=simple(clause,scope,i,anchors)
            if not out and not anchors:
                leaves=decompose(clause,simple,term,PAT,scope,i)
                if leaves:
                    from dataclasses import replace
                    # Preserve original sentence citation and exact scoped-body
                    # character offsets (for single unsplit semicolon clauses).
                    out=[replace(f,clause_span=(shift+leaf.span[0],shift+leaf.span[1]),inherited_subject=leaf.inherited_subject) for leaf in leaves for f in simple(leaf.text,scope,i,anchors)]
            if out:
                facts.extend(out)
                ents={f.subject_surface for f in out}
                # No gender inference or guess between subject and object.
                last=(next(iter(ents)),i) if len(ents)==1 and all(not f.object and not f.place for f in out) and all(f.polarity for f in out) else None
            else:
                unknown.append((i,clause));last=None
    return facts,unknown

def parse_query(q):
    q=q.strip().rstrip("?").strip();scope=[]
    while (m:=re.match(r"According to (.+?),\s*",q,re.I)):
        scope.append(norm(m[1]));q=q[m.end():]
        if len(scope)>8:return None
    # Keep legacy administrative and historical record grammar authoritative.
    if re.match(r"At time \d+,",q,re.I) or re.search(r"\b(?:status|owner) of\b",q,re.I):return None
    m=full(rf"how many ({TERM}) (?:does|did) ({TERM}) (?:have|contain|comprise)",q)
    if m and term(m[1]) and term(m[2]):return dict(scope=tuple(scope),kind="object",subject=norm(m[2]),relation="count:"+norm(m[1]))
    m=full(rf"how many ({TERM}) (?:comprise|make up) ({TERM})",q)
    if m and term(m[1]) and term(m[2]):return dict(scope=tuple(scope),kind="object",subject=norm(m[2]),relation="count:"+norm(m[1]))
    m=full(rf"how many ({TERM}) (?:are|were) (?:there )?in ({TERM})",q)
    if m and term(m[1]) and term(m[2]):return dict(scope=tuple(scope),kind="object",subject=norm(m[2]),relation="count:"+norm(m[1]))
    m=full(rf"(?:when|in what year|what year|on what date) (?:was|were) ({TERM}) (first )?({PAT})",q)
    if m and term(m[1]):return dict(scope=tuple(scope),kind="passive_time",subject=norm(m[1]),relation=PAST[m[3].lower()],first=bool(m[2]),year="year" in q.lower())
    # Explicit relational subordinate query: resolve a relative subject, then its location.
    m=full(rf"where (?:is|was) (?:the )?({TERM}) (?:that|which) ({TERM}) ({PAT})(?: located)?",q)
    if m and term(m[1]) and term(m[2]):return dict(scope=tuple(scope),kind="join",subject=norm(m[2]),relation=PAST[m[3].lower()],description=norm(m[1]))
    m=full(rf"(?:when|in what year|what year|on what date) did ({TERM}) ({BASE})(?: ({TERM}))?",q)
    if m and term(m[1]) and (not m[3] or term(m[3])):return dict(scope=tuple(scope),kind="time",subject=norm(m[1]),relation=FORMS[m[2].lower()],object=norm(m[3] or ""))
    m=full(rf"(?:when|in what year|on what date) (?:was|were) ({TERM}) (?:({PAT}) by ({TERM})|born)",q)
    if m and term(m[1]) and (not m[3] or term(m[3])):return dict(scope=tuple(scope),kind="time",subject=norm(m[3] or m[1]),relation=PAST[m[2].lower()] if m[2] else "born",object=norm(m[1]) if m[2] else "")
    m=full(rf"where did ({TERM}) ({BASE})(?: ({TERM}))?",q)
    if m and term(m[1]) and (not m[3] or term(m[3])):return dict(scope=tuple(scope),kind="place",subject=norm(m[1]),relation=FORMS[m[2].lower()],object=norm(m[3] or ""))
    m=full(rf"where (?:{COP}) ({TERM})(?: (?:located|situated|based))?",q)
    if m and term(m[1]):return dict(scope=tuple(scope),kind="object",subject=norm(m[1]),relation="located")
    m=full(rf"who ({PAT}) ({TERM})",q)
    if m and term(m[2]):return dict(scope=tuple(scope),kind="subject",relation=PAST[m[1].lower()],object=norm(m[2]))
    m=full(rf"(?:what|who) did ({TERM}) ({BASE})",q)
    if m and term(m[1]):return dict(scope=tuple(scope),kind="object",subject=norm(m[1]),relation=FORMS[m[2].lower()])
    m=full(rf"(?:what|who) (?:{COP}) ({TERM}) (?:called|known as)",q)
    if m and term(m[1]):return dict(scope=tuple(scope),kind="object",subject=norm(m[1]),relation="label")
    m=full(rf"what (?:{COP}) (?:the )?capital of ({TERM})",q)
    if m and term(m[1]):return dict(scope=tuple(scope),kind="subject",relation="capital_of",object=norm(m[1]))
    m=full(rf"(?:what|who) (?:{COP}) ({TERM})",q)
    if m and term(m[1]):return dict(scope=tuple(scope),kind="object",subject=norm(m[1]),relation="is")
    return None

def proof(sentences,question):
    q=parse_query(question)
    if not q:return None
    if len(sentences)>256 or len(question)>2048 or any(len(s)>8192 for s in sentences):return [],"compositional bounds",[]
    try:facts,unknown=parse_graph(sentences,q["scope"])
    except ValueError:return [],"malformed scope",[]
    hits=[];negative=[]
    def candidate(f):
        if q["kind"]=="subject":return f.subject_surface
        if q["kind"]=="object":return f.surface
        if q["kind"] in ("time","passive_time"):
            if q.get("year") and f.time:
                m=re.search(r"\d{4}$",f.time)
                return m[0] if m else None
            return f.time
        if q["kind"]=="place":return f.place
    def match(f):
        if q["kind"]=="passive_time":
            if q["first"]:return f.subject==q["subject"] and f.relation=="passive:first:"+q["relation"]
            return (f.subject==q["subject"] and f.relation in ("passive:"+q["relation"],"passive:first:"+q["relation"])) or (f.object==q["subject"] and f.relation==q["relation"])
        return f.relation==q["relation"] and all(getattr(f,k)==q[k] for k in ("subject","object") if k in q)
    def add(f,v,anchors=()):
        if v:
            hits.append(dict(value=v,citation=f.citations[-1],anchors=sorted(set((*anchors,*f.citations[:-1]))),key=old.digest(asdict(f))))
    if q.get("year") and any(match(f) and f.time and re.fullmatch(r"\d{4}[–-]\d{4}",f.time) for f in facts):
        return [],"nonunique year interval",facts
    if q["kind"]=="join":
        first=[f for f in facts if match(f) and (f.object==q["description"] or f.object.endswith(" "+q["description"]))]
        if any(not f.polarity for f in first):return [],"negative join",facts
        if len({f.object for f in first})>1:return [],"ambiguous join referent",facts
        for f in first:
            for g in facts:
                if g.subject==f.object and g.relation=="located":
                    if not g.polarity:return [],"negative join",facts
                    add(g,g.surface,f.citations)
    else:
        for f in facts:
            if not match(f):continue
            v=candidate(f)
            if f.polarity:add(f,v)
            else:negative.append(v)
        if any(v is None or any(norm(v)==norm(h["value"]) for h in hits) for v in negative):return [],"compositional contradiction",facts
    # Do not let a related unparsed assertion silently coexist with a positive proof.
    if hits:
        involved=[q[k] for k in ("subject","object") if k in q and q[k]]
        words={q["relation"],*LEX.get(q["relation"],())}
        if q["relation"]=="located":words|={"located","situated","based","in"}
        if q["relation"].startswith("count:"):
            words|={"has","have","had","contains","consists","consist","comprises","comprised"}
            involved.append(q["relation"].split(":",1)[1])
        if q["relation"]=="is":words|={"is","was","are","were"}
        for _,s in unknown:
            n=norm(s)
            if involved and all(x in n for x in involved) and any(re.search(r"\b"+re.escape(w)+r"\b",n) for w in words):
                # Modal mention does not establish a completed event, but cannot
                # contradict a positive asserted completion by itself.
                if not re.search(MODAL,s,re.I):return [],"unparsed related clause",facts
    return hits,"compositional graph",facts

def answer(root,sentences,question):
    # Legacy remains authoritative for its already-tested finite grammar.
    base,reason=old.semantic(sentences,question)
    # Never override an explicit legacy contradiction or malformed scope.
    if reason in ("contradiction","invalid reference","equivocation","ambiguous correction referent","malformed scope","bounds") or any(len({old.norm(x["value"]) for x in step})>1 for step in base):
        return old.gate(root,base,reason,sentences,question)
    if reason=="status" or reason=="price-theme bridge":return old.gate(root,base,reason,sentences,question)
    r=proof(sentences,question)
    if r is None:return old.gate(root,base,reason,sentences,question)
    hits,why,facts=r
    if why!="compositional graph":
        result=old.gate(root,[[]],why,sentences,question)
    elif base and base[-1]:
        # Combine successfully parsed proofs; disagreements abstain.
        # Retain the original exact citation on equivalent legacy proof.
        result=old.gate(root,[base[-1]+hits],why,sentences,question)
    else:result=old.gate(root,[hits],why,sentences,question)
    result["atoms"]=[asdict(f) for f in facts]
    return result

def answer_prompt(root,prompt):
    try:s,q=old.split_prompt(prompt)
    except ValueError:return dict(answer=None,citation=None,reason="invalid prompt envelope",native=None,archives=0,trace=[])
    return answer(root,s,q)
