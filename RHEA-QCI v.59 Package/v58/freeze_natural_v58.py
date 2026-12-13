"""Preselect development-disjoint SQuAD-derived temporal evaluation without inference.
Data are human-authored QA, official SQuAD excerpt already in frozen parent.
Negative actor swaps are mechanical investigator proxies, not SQuAD2 negatives.
"""
import hashlib,json, re, pathlib
P=pathlib.Path(__file__).resolve().parent; F=P.parent/'v55';G=P.parent/'v56'
rows=json.loads((F/'v1_pool_v51.json').read_text())
prior=json.loads((G/'fresh_v56.json').read_text())
old=json.loads((F/'training_v44.json').read_text())
old+=json.loads((F/'external_holdout_v55.json').read_text())
old+=json.loads((F/'natural_challenge_v55.json').read_text())
# Use exact normalized paragraph overlap plus 20-token 5-shingles to avoid
# repeated contexts in the explicitly used corpora. It cannot certify absence
# of all semantic overlap with earlier archived corpora.
def norm(s):return ' '.join(re.findall('[a-z0-9]+',s.casefold()))
def shingles(s):
 w=norm(s).split();return {' '.join(w[i:i+8]) for i in range(len(w)-7)}
prev=[norm(' '.join(x['sentences'])) for x in prior if x.get('sentences')]
prev += [norm(x.get('context') or ' '.join(x.get('sentences',[]))) for x in old]
prev=[x for x in prev if len(x)>30]
P8=set()
for x in prev:P8|=shingles(x)
used=set();candidates=[]
for e in rows:
 q=e['question'];raw=e['context'];ctx=norm(raw)
 if not re.match(r'^(?:when|what year|which year|in what year)\b',q,re.I):continue
 if len(raw)>7000 or not 80<len(raw) or not re.search(r'\b(?:1[0-9]{3}|20[0-9]{2})\b',raw):continue
 if ctx in prev or ctx in used:continue
 if len(shingles(raw)&P8)/max(1,len(shingles(raw)))>0.35:continue
 gold=[a['text'] for a in e['answers'] if re.search(r'\b(?:1[0-9]{3}|20[0-9]{2})\b',a['text']) and len(a['text'])<30]
 if not gold:continue
 values=sorted(set(gold),key=lambda x:(len(x),x))
 if not any(v in raw for v in values):continue
 candidates.append((hashlib.sha256((e['id']+q).encode()).hexdigest(),e,values))
candidates.sort()
selected=[]
for _,e,vals in candidates:
 if len(selected)>=30:break
 if e['title'] in {x['title'] for x in selected}:continue
 selected.append(dict(id=e['id'],title=e['title'],sentences=[e['context']],question=e['question'],accepted=[[v,0] for v in vals],origin='preselected-squad-temporal-positive'))
assert len(selected)>=20, len(selected)
negatives=[]
for j,e in enumerate(selected):
 q=e['question']
 # Swap the prominent nominal requester with an artificial actor only when
 # the question itself presents an explicit "did X VERB" anchor. The substitute
 # does not occur in any original passage.
 m=re.search(r'\bdid\s+(.+?)\s+([a-z]+(?:ing|ed|e|s)?)\b',q,re.I)
 if not m:continue
 bogus='the Unobserved Zircon Ensemble'
 if bogus.casefold() in e['sentences'][0].casefold():continue
 qq=q[:m.start(1)]+bogus+q[m.end(1):]
 negatives.append(dict(id=f'neg-{e["id"]}',title=e['title'],sentences=e['sentences'],question=qq,accepted=[],origin='constructed-actor-negative'))
raw=dict(source='SQuAD 1.1 records already present in archived v1_pool_v51.json',method='sha256 sorted; one title per positive; exact/multishingle exclusion of checked corpora; no model scoring',eligible=len(candidates),positives=len(selected),negatives=len(negatives),cases=selected+negatives)
(P/'natural_holdout_v58.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2))
(P/'natural_freeze_v58.json').write_text(json.dumps(dict(cases_sha256=hashlib.sha256((P/'natural_holdout_v58.json').read_bytes()).hexdigest(),selected_ids=[x['id'] for x in selected],negative_ids=[x['id'] for x in negatives],prior_exclusion=len(prev),earliest_execution='after-freeze',selection_no_model_output=True),indent=2))
print(json.dumps(dict(eligible=len(candidates),positives=len(selected),negatives=len(negatives),hash=json.load((P/'natural_freeze_v58.json').open())['cases_sha256'])))
