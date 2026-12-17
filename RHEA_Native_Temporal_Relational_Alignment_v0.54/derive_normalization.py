import json,re,hashlib,pathlib,collections
import semantic_normalization as N
P=pathlib.Path(__file__).resolve().parent
data=json.loads((P/'training_v44.json').read_text());seen=set();out=[];counts=collections.Counter()
def emit(title,s,q,value,kind):
 k=(s,q,value)
 if k in seen or counts[kind]>=55:return
 seen.add(k);ps,ws,_,_=N.proposals([s],q)
 if not any(w['value']==value and w['key'][0]==kind for w in ws):return
 # Self-supervised label is sourced by an independent explicit syntax
 # extractor (not a human answer annotation), not a new gold QA sample.
 out.append(dict(id='derived-'+hashlib.sha256(repr(k).encode()).hexdigest()[:20],title=title,sentences=[s],question=q,accepted=[[value,0]],origin='natural-structural-derived'));counts[kind]+=1
for e in data:
 for s in e['sentences']:
  if N.BLOCK.search(s) or N.EXTRA.search(s):continue
  g=N.E.graph(s,0)
  if g['malformed']:continue
  for c in g['claims']:
   if c['owner'] or c['kind']!='plain':continue
   for ab,short,lo,hi in N.acronym_pairs(s,c['start'],c['end']):
    emit(e['title'],s,f'What does {ab} stand for?',s[lo:hi],'acronym')
   x=s[c['start']:c['end']]
   # Independent explicit copula classification seed, no passive verbal
   # complements. Only proper-name subject and article-prefixed noun.
   m=re.fullmatch(r"([A-Z][\w-]*(?: [A-Z][\w-]*){0,6}) (is|was) ((?:a|an|the) [^,;.!?]{3,100})",x)
   if m and N.good(m[1]) and N.good(m[3]):
    emit(e['title'],s,f'What {m[2]} {m[1]}?',m[3],'definition')
   # Explicit possessive relation. Generate inverse question form with
   # exact owner and property strings, no learned synonym.
   m=re.fullmatch(r"([A-Z][\w .&-]{0,80}?)(?:'s|’s) ([a-z][\w -]{2,50}?) (is|was) ([^,;.!?]{1,100})",x)
   if m and all(N.good(m[i]) for i in (1,2,4)):
    emit(e['title'],s,f'What {m[3]} the {m[2]} of {m[1]}?',m[4],'property')
   m=re.fullmatch(r"The ([a-z][\w -]{2,50}?) of ([A-Z][\w .&-]{0,80}?) (is|was) ([^,;.!?]{1,100})",x)
   if m and all(N.good(m[i]) for i in (1,2,4)):
    emit(e['title'],s,f"What {m[3]} {m[2]}'s {m[1]}?",m[4],'property')
(P/'normalization_derived_v53.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
print('source-derived',len(out),dict(counts))
