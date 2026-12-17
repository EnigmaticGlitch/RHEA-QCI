"""Select unused temporal SQuAD cases, with labels but without model outputs."""
import json,hashlib,re,pathlib,collections,difflib
P=pathlib.Path(__file__).resolve().parent;F=P.parent/'v55'
rd=lambda n:json.loads((F/n).read_text())
def norm(x):return ' '.join(re.findall(r'\w+',x.casefold()))
def rank(x):return hashlib.sha256(('v56:'+x).encode()).digest()
old=set();ids=set()
for x in rd('screening_legacy_fresh.json'):
 old.add(norm(' '.join(x['sentences'])));ids.update(z['id'] for z in x['pair'])
files=['external_frozen_cases.json','external_new_frozen.json']+[f'external_holdout_v{v}.json' for v in range(43,56)]+['training_v44.json','recovered_negative_holdout_v55.json','natural_challenge_v55.json']
for f in files:
 for x in rd(f):old.add(norm(' '.join(x['sentences'])));ids.add(x['id'])
# Index near duplicates on shared shingles, which is sufficient for this
# screening heuristic; report this as passage screening, not total independence.
index=collections.defaultdict(set)
def shingles(x):
 w=x.split();return {' '.join(w[i:i+5]) for i in range(len(w)-4)}
for x in old:
 for a in shingles(x):index[a].add(x)
def overlaps(n):
 if n in old:return True
 cand=set()
 for g in shingles(n):cand.update(index.get(g,()))
 return any(n in p or p in n or (.8<len(n)/max(1,len(p))<1.25 and difflib.SequenceMatcher(None,n,p).quick_ratio()>=.92 and difflib.SequenceMatcher(None,n,p).ratio()>=.92) for p in cand)
def split(c):
 spans=[];start=0
 for m in re.finditer(r'(?<=[.!?])\s+(?=[A-Z0-9“"(])',c):spans.append((start,m.start()));start=m.end()
 return spans+[(start,len(c))]
pool=rd('temporal_dev1_pool_v55.json')+rd('holdout_pool_v51_all.json')
pos=[];neg=[];used=set();topics=collections.Counter()
for x in sorted(pool,key=lambda x:rank(x['id'])):
 if len(pos)>=40 and len(neg)>=40:break
 q=x['question'].strip();c=x['context'];n=norm(c);group='neg' if x['is_impossible'] else 'pos';target=neg if group=='neg' else pos
 if len(target)>=40 or topics[group,x['title']]>=5 or x['id'] in ids or n in used:continue
 if not re.match(r'(?i)^(?:when|in (?:what|which) year|(?:what|which) year)\b',q):continue
 if not re.search(r'\b\d{4}\b',c):continue
 spans=split(c);ss=[c[a:b].strip() for a,b in spans];accepted=[]
 if group=='pos':
  for v in x['answers']:
   a=v['answer_start'];b=a+len(v['text'])
   if c[a:b]!=v['text']:continue
   for j,(u,w) in enumerate(spans):
    if u<=a and b<=w and [v['text'],j] not in accepted:accepted.append([v['text'],j])
  if not any(re.search(r'\b\d{4}\b',v) for v,j in accepted):continue
 if overlaps(n):continue
 target.append(dict(id=x['id'],title=x['title'],sentences=ss,question=q,accepted=accepted,origin='human-unanswerable' if group=='neg' else 'human-answerable'));used.add(n);topics[group,x['title']]+=1
out=pos+neg
assert out and len(out)==len(pos)+len(neg) and len({x['id'] for x in out})==len(out)
p=P/'fresh_v56.json';p.write_text(json.dumps(out,indent=2,ensure_ascii=False))
m=dict(source='SQuAD1.1/2.0 official development pools embedded in v55; CC BY-SA 4.0',selection='SHA256 v56:id order; temporal WH, at least one year, positive annotation contains year; max 5/title/group; no model output; exact normalized content, containment, shared 5-word shingles and near-duplicate ratio 0.92 screened against earlier cases and training; one case per passage; no conjunction requirement',answerable=len(pos),unanswerable=len(neg),cases_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),topics=len({x['title'] for x in out}),pool_sizes=[len(rd('temporal_dev1_pool_v55.json')),len(rd('holdout_pool_v51_all.json'))])
(P/'fresh_manifest_v56.json').write_text(json.dumps(m,indent=2));print(m)
