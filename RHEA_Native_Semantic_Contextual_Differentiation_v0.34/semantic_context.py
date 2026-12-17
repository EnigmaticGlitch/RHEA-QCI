"""Bounded native-QCI semantic ingress. No external parser, ranker or model.
Rules produce categorical proof candidates, not learned semantics.
"""
import re,hashlib,json
from native_pmr import snapshot
from reconcile_pmr import ReconciledPMR

VERBS=dict(thank="thanked",visit="visited",hire="hired",invite="invited",reward="rewarded",assist="assisted",
           readjust="readjusted",approve="approved",reject="rejected",inspect="inspected",notify="notified",
           acquire="acquired",release="released",open="opened",close="closed",design="designed",build="built",found="founded",create="created",discover="discovered",invent="invented",
           establish="established",publish="published",write="wrote",lead="led",rule="ruled",win="won",
           enter="entered",attack="attacked",leave="left",develop="developed",start="started",end="ended",
           form="formed",produce="produced",introduce="introduced",name="named",locate="located")
PAST={v:k for k,v in VERBS.items()}
V="|".join(sorted(VERBS,key=len,reverse=True));P="|".join(sorted(PAST,key=len,reverse=True))
YEAR=r"\d{4}(?:[–-]\d{4})?"
NAME=r"[\w][\w .&'-]{0,95}?"
def norm(s):
    s=" ".join(s.casefold().split())
    return re.sub(r"^(?:the|a|an) ","",s)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def exact(s,p):return re.fullmatch(p,s.strip().rstrip("."),re.I)
def tag_scope(text,scope=()):
    """Only explicit attribution is traversed. Unqualified quotations never leak."""
    if len(scope)>8:raise ValueError("scope depth")
    text=text.strip()
    m=re.fullmatch(r'([\w][\w .&-]{0,95}?) (?:said|reported|wrote)\s*[:,]?\s*(["“\'‘])(.*)(["”\'’])\s*\.?',text,re.I|re.S)
    if m:
        a,op,body,cl=m.groups()
        if dict(zip('“‘"\'','”’"\''))[op]!=cl:raise ValueError("unbalanced quotation")
        if not norm(a) or len(a)>96:raise ValueError("attribution")
        return tag_scope(body,scope+(norm(a),))
    if any(c in text for c in ('“','”','"','‘','’')):return None
    return scope,text

def query(q):
    q=q.strip().rstrip("?").strip();scope=[]
    while (m:=re.match(r"According to (.+?),\s*",q,re.I)):
        scope.append(norm(m[1]));q=q[m.end():]
        if len(scope)>8:return None
    asof=2**63-1
    if (m:=re.match(r"At time (\d+),\s*",q,re.I)):asof=int(m[1]);q=q[m.end():]
    if (m:=exact(q,rf"(?:what (?:is|was) the (\w+) of ({NAME}))")):
        return dict(scope=tuple(scope),kind="status",entity=norm(m[2]),field=norm(m[1]),asof=asof)
    if (m:=exact(q,rf"when did ({NAME}) ({V}) ({NAME})")):
        return dict(scope=tuple(scope),kind="role",actor=norm(m[1]),verb=m[2].lower(),patient=norm(m[3]),asof=asof)
    if (m:=exact(q,rf"when was ({NAME}) ({P}) by ({NAME})")):
        return dict(scope=tuple(scope),kind="role",actor=norm(m[3]),verb=PAST[m[2].lower()],patient=norm(m[1]),asof=asof)
    if (m:=exact(q,rf"when did ({NAME}) (?:finally )?return(?:ed)? to (?:its|their|the) ({NAME}) levels")):
        return dict(scope=tuple(scope),kind="return",theme=norm(m[1]),level=norm(m[2]),asof=asof)
    # Explicit extractive clause forms, no answer options or model ranking.
    if (m:=exact(q,rf"who ({P}) (.+)")):
        return dict(scope=tuple(scope),kind="subject",tail=norm(m[1]+" "+m[2]),asof=asof)
    if (m:=exact(q,rf"(?:what|who) (is|was|are|were) (.+?) called")):
        return dict(scope=tuple(scope),kind="copula",entity=norm(m[2]),cop=m[1].lower(),suffix=" called",asof=asof)
    if (m:=exact(q,rf"(?:what|who) (is|was|are|were) (.+)")):
        return dict(scope=tuple(scope),kind="copula",entity=norm(m[2]),cop=m[1].lower(),suffix="",asof=asof)
    if (m:=exact(q,rf"where (is|was|are|were) (.+?) located")):
        return dict(scope=tuple(scope),kind="location",entity=norm(m[2]),cop=m[1].lower(),asof=asof)
    if (m:=exact(q,rf"when (is|was|are|were) (.+?) ({P})")):
        return dict(scope=tuple(scope),kind="datepassive",entity=norm(m[2]),cop=m[1].lower(),past=m[3].lower(),asof=asof)
    return None

def short_span(x):
    # Do not extract clauses, lists, or negated/tentative text as a value.
    return bool(re.fullmatch(r"[\w][\w .&'’–-]{0,80}",x)) and len(x.split())<=6 and not re.search(r"\b(?:not|never|perhaps|possibly|might|may|could|and|or|but|which|who|that|although|according)\b",x,re.I)

def literal_clause(s,q):
    text=s.strip().rstrip(".")
    if q["kind"]=="subject":
        m=re.fullmatch(r"(.+?) "+re.escape(q["tail"]),text,re.I)
        if m and short_span(m[1]):return m[1]
    else:
        lead=r"(?:the )?"+re.escape(q["entity"])+r" "+re.escape(q["cop"])
        tail= q.get("suffix","")+" "
        if q["kind"]=="location":tail=" located in "
        if q["kind"]=="datepassive":tail=" "+q["past"]+" in "
        m=re.fullmatch(lead+re.escape(tail)+r"(.+)",text,re.I)
        if m and short_span(m[1]) and (q["kind"]!="datepassive" or re.fullmatch(YEAR,m[1])):return m[1]
    return None

def literal_hits(scoped,q):
    hits=[];negative=[]
    for i,s in scoped:
        x=literal_clause(s,q)
        if x:hits.append(dict(value=x,citation=i,key=f"literal{i}"))
        if q["kind"]!="subject":
            # A direct same-value negative is conflicting evidence, not a distractor.
            neg=re.sub(r"\b(is|was|are|were) not\b",r"\1",s,count=1,flags=re.I)
            if neg!=s:
                x=literal_clause(neg,q)
                if x:negative.append(norm(x))
    if any(norm(h["value"]) in negative for h in hits):return []
    return hits

def role(s):
    m=exact(s,rf"({NAME}) (?:was|were) (not )?({P}) by ({NAME}) in ({YEAR})")
    if m:return dict(actor=norm(m[4]),verb=PAST[m[3].lower()],patient=norm(m[1]),value=m[5],neg=bool(m[2]))
    m=exact(s,rf"({NAME}) ({P}) ({NAME}) in ({YEAR})")
    if m:return dict(actor=norm(m[1]),verb=PAST[m[2].lower()],patient=norm(m[3]),value=m[4],neg=False)
    m=exact(s,rf"({NAME}) did not ({V}) ({NAME}) in ({YEAR})")
    if m:return dict(actor=norm(m[1]),verb=m[2].lower(),patient=norm(m[3]),value=m[4],neg=True)
    # Time-fronted active, including multiword names.
    m=exact(s,rf"In ({YEAR}), ({NAME}) ({P}) ({NAME})")
    if m:return dict(actor=norm(m[2]),verb=PAST[m[3].lower()],patient=norm(m[4]),value=m[1],neg=False)
    return None

def status_rows(scoped,q):
    rows=[];entities=set()
    for i,s in scoped:
        m=exact(s,rf"The initial (\w+) of ({NAME}) was ([\w-]+)")
        if m:entities.add((norm(m[2]),norm(m[1])))
    for i,s in scoped:
        m=exact(s,rf"At time (\d+), record ([\w-]+) (reports|corrects|withdraws|suggests)(?: the record ([\w,-]+))? for ({NAME}) (\w+): ([\w-]+)")
        if m:
            t,id,op,refs,ent,field,value=m.groups()
            rows.append(dict(i=i,t=int(t),id=id,op=op.lower(),refs=tuple(refs.split(",")) if refs else (),entity=norm(ent),field=norm(field),value=value))
            continue
        m=exact(s,rf"The initial (\w+) of ({NAME}) was ([\w-]+)")
        if m:
            rows.append(dict(i=i,t=0,id=f"initial-{i}",op="reports",refs=(),entity=norm(m[2]),field=norm(m[1]),value=m[3]));continue
        m=exact(s,rf"(?:The inspector|[\w ]+) later corrected (?:the (\w+) of ({NAME})|its (\w+)) to ([\w-]+)")
        if m:
            field,ent,pron,value=m.groups()
            if pron:
                possible=[x for x in entities if x[1]==norm(pron)]
                if len(possible)!=1:
                    if (q["entity"],q["field"]) in possible:raise ValueError("ambiguous correction referent")
                    continue
                ent,field=possible[0]
            else:ent,field=norm(ent),norm(field)
            refs=tuple(f"initial-{j}" for j,z in scoped if (a:=exact(z,rf"The initial (\w+) of ({NAME}) was ([\w-]+)")) and (norm(a[2]),norm(a[1]))==(ent,field))
            rows.append(dict(i=i,t=1,id=f"correction-{i}",op="corrects",refs=refs,entity=ent,field=field,value=value))
    return rows

def semantic(sentences,question):
    """Return ordered categorical proof snapshots + exact source sentence indices."""
    if len(sentences)>256 or any(not isinstance(s,str) or len(s)>8192 for s in sentences) or len(question)>2048:return [],"bounds"
    q=query(question)
    if q is None:return [],"unsupported grammar"
    scoped=[];unknown=[]
    try:
        for i,s in enumerate(sentences):
            item=tag_scope(s)
            if item and item[0]==q["scope"]:scoped.append((i,item[1]))
    except ValueError:return [],"malformed scope"
    if q["kind"]=="status":
        try:rows=status_rows(scoped,q)
        except ValueError:return [],"ambiguous correction referent"
        if not rows and q["asof"]==2**63-1:
            cq=dict(kind="copula",entity=q["field"]+" of "+q["entity"],cop="is",suffix="")
            return [literal_hits(scoped,cq)],"literal clause"
        seen={};active={};timeline=[]
        for e in sorted(rows,key=lambda x:(x["t"],x["id"])):
            if (e["entity"],e["field"])!=(q["entity"],q["field"]) or e["t"]>q["asof"]:continue
            id=e["id"];same={k:v for k,v in e.items() if k!="i"}
            if id in seen:
                if seen[id][0]!=same:return timeline+[[]],"equivocation"
                continue
            seen[id]=(same,e)
            if e["op"]=="suggests":continue
            refs=e["refs"]
            if (e["op"]=="reports")==bool(refs) or (e["op"]=="withdraws")!=(e["value"].casefold()=="withdrawn") or any(r not in seen or seen[r][1]["t"]>=e["t"] or seen[r][1]["op"] not in ("reports","corrects") for r in refs):
                return timeline+[[]],"invalid reference"
            for r in refs:active.pop(r,None)
            if e["op"]!="withdraws":active[id]=dict(value=e["value"],citation=e["i"],key=id)
            timeline.append(list(active.values()))
        return timeline,"status"
    hits=[];negative=[];unresolved=False
    if q["kind"]=="role":
        for i,s in scoped:
            f=role(s)
            if f and all(f[k]==q[k] for k in ("actor","verb","patient")):
                (negative if f["neg"] else hits).append(dict(value=f["value"],citation=i,key=f"r{i}"))
            elif not f and all(x in norm(s) for x in (q["actor"],q["patient"])) and (q["verb"] in norm(s) or VERBS[q["verb"]] in norm(s)):
                unresolved=True
        if unresolved:return [[]],"unparsed relevant relation"
        if any(x["value"]==y["value"] for x in hits for y in negative):return [[]],"contradiction"
        return [hits],"role"
    if q["kind"] in ("subject","copula","location","datepassive"):
        return [literal_hits(scoped,q)],"literal clause"
    # Narrow price-theme bridge: explicit price of a unique commodity in same
    # scope is prerequisite; pronoun and return-to-level sentence must match.
    themes=set();anchors=[]
    for i,s in scoped:
        for m in re.finditer(r"\bprice of ([A-Za-z][\w-]*)\b",s,re.I):
            themes.add(norm(m[1]));anchors.append(i)
    for i,s in scoped:
        m=re.fullmatch(rf"(?:The )?(?:substantial )?price increases of ({YEAR}) (?:largely )?returned their prices(?: and corresponding incomes)? to (.+?) levels(?: in terms of [\w ,.-]+)?\.?",s,re.I)
        if m and themes=={q["theme"]} and norm(m[2])==q["level"] and any(j<i for j in anchors):
            hits.append(dict(value=m[1],citation=i,key=f"return{i}",anchors=[j for j in anchors if j<i]))
    return [hits],"price-theme bridge" if hits else "unsupported return"

def gate(root,timeline,reason,sentences,question):
    """Native PMR handles support transitions; categorical values remain separate.
    One root for equal categorical supports, none for ambiguity/contradiction.
    Structural observation=1, sigma=.05 is a diagnostic coding, not probability.
    """
    if not timeline:return dict(answer=None,citation=None,reason=reason,native=None,archives=0,trace=[])
    p=ReconciledPMR(root,max_archive_generations=256)
    p.create("local","semantic-support");p.create("parent","semantic-support");p.link("local","parent")
    trace=[];last=None
    try:
        for active in timeline:
            vals={norm(x["value"]) for x in active}
            selected=min(active,key=lambda x:x["citation"]) if len(vals)==1 else None
            ids=set()
            if selected:
                k=p.registry.admit("semantic",digest(dict(proof=selected,question=question,sentence=sentences[selected["citation"]],anchors=[sentences[i] for i in selected.get("anchors",[])])),"semantic-support","query",1.,.05);ids.add(k)
            if set(p.nodes["local"].roots)!=ids:
                p._transaction(lambda:p.direct.__setitem__("local",ids.copy()),"semantic support transition")
            last=selected
            # Internal parent propagation exercises actual native reconciliation
            # under later corrections; nothing is emitted as an answer yet.
            if selected and set(p.nodes["parent"].roots)!=ids:
                for n in ("local","parent"):
                    if n in p.held:p.release(n)
                p.calculate("local")
                state=p.nodes["local"].interpreter.state
                if state.τ>=.50 and state.pmr=="open" and p.nodes["local"].fresh:
                    p.propagate("local","parent",reconcile=True)
            trace.append(dict(support=[x["citation"] for x in active],values=sorted(vals),roots=len(ids),
                              local_roots=list(p.nodes["local"].roots),parent_roots=list(p.nodes["parent"].roots),archives=len(p.archive)))
        if last:
            for n in ("local","parent"):
                if n in p.held:p.release(n)
            p.calculate("local")
            s=p.nodes["local"].interpreter.state
            if s.τ>=.50 and s.pmr=="open" and p.nodes["local"].fresh:
                p.propagate("local","parent",reconcile=True)
                return dict(answer=last["value"],citation=last["citation"],reason=reason,native=snapshot(p.nodes["local"].interpreter),archives=len(p.archive),trace=trace,anchors=last.get("anchors",[]))
        return dict(answer=None,citation=None,reason="conflict or no support" if reason in ("role","status") else reason,native=snapshot(p.nodes["local"].interpreter),archives=len(p.archive),trace=trace)
    finally:p.close()

def answer(root,sentences,q):
    t,r=semantic(sentences,q)
    return gate(root,t,r,sentences,q)

def split_prompt(prompt):
    """Strict data envelope. A question delimiter inside quoted context is data."""
    if not isinstance(prompt,str) or len(prompt)>2_000_000:raise ValueError("prompt bounds")
    lines=prompt.splitlines()
    if not lines or lines[0].strip()!="Context:":raise ValueError("missing context header")
    stack=[];sentences=[];buffer=[];question=None
    closes={"“":"”","‘":"’",'"':'"',"'":"'"}
    for line in lines[1:]:
        if question is not None:
            if line.strip():raise ValueError("trailing question text")
            continue
        if not stack and line.startswith("Question:"):
            if buffer:raise ValueError("incomplete context")
            question=line[len("Question:"):].strip()
            continue
        buffer.append(line.strip())
        for i,ch in enumerate(line):
            # Apostrophes inside words are not quotation delimiters.
            if ch in ("'","’") and i and i+1<len(line) and line[i-1].isalnum() and line[i+1].isalnum():continue
            if stack and ch==stack[-1]:stack.pop()
            elif ch in closes:
                stack.append(closes[ch])
                if len(stack)>8:raise ValueError("scope depth")
            elif ch in ("”","’"):raise ValueError("unbalanced quote")
        if not stack:
            value=" ".join(buffer).strip()
            if value:sentences.append(value)
            buffer=[]
    if stack or buffer or not question:raise ValueError("incomplete prompt")
    return sentences,question

def answer_prompt(root,prompt):
    try:s,q=split_prompt(prompt)
    except ValueError:return dict(answer=None,citation=None,reason="invalid prompt envelope",native=None,archives=0,trace=[])
    return answer(root,s,q)
