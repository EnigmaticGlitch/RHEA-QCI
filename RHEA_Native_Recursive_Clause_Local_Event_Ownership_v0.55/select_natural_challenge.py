"""Source-only prospective selection for a secondary investigator-authored challenge.
No model outputs or candidate frames are used. Excludes training, all frozen
holdouts, and prior legacy passage content. Ranking by SHA256 of source text.
"""
import json,re,hashlib,difflib,pathlib
P=pathlib.Path(__file__).resolve().parent
rd=lambda f:json.loads((P/f).read_text())
def norm(s):return ' '.join(re.findall(r'\w+',s.casefold()))
old=[]
for x in rd('screening_legacy_fresh.json'):old.append(norm(' '.join(x['sentences'])))
for f in ['external_frozen_cases.json','external_new_frozen.json']+[f'external_holdout_v{n}.json' for n in range(43,56)]+['training_v44.json']:
 for x in rd(f):old.append(norm(' '.join(x['sentences'])))
old=set(old);cache={}
def overlap(n):
 if n not in cache:cache[n]=n in old or any(n in p or p in n or (.8<len(n)/max(1,len(p))<1.25 and difflib.SequenceMatcher(None,n,p).quick_ratio()>=.92 and difflib.SequenceMatcher(None,n,p).ratio()>=.92) for p in old)
 return cache[n]
def split(c):return re.split(r'(?<=[.!?])\s+(?=[A-Z0-9“"(])',c)
poss=[];passages=set()
for x in rd('temporal_dev1_pool_v55.json'):
 c=x['context'];n=norm(c)
 if n in passages:continue
 passages.add(n)
 for i,s in enumerate(split(c)):
  if len(re.findall(r'\b\d{4}\b',s))<2 or not re.search(r'\b(?:and|but)\b|;',s,re.I) or len(s)>550:continue
  if overlap(n):continue
  poss.append(dict(title=x['title'],context=c,source=s,source_index=i,passage_hash=hashlib.sha256(c.encode()).hexdigest(),rank=hashlib.sha256(('v55-natural-source:'+s).encode()).hexdigest()))
poss.sort(key=lambda x:x['rank']);out=[];used=set()
for x in poss:
 if x['passage_hash'] in used:continue
 used.add(x['passage_hash']);out.append(x)
 if len(out)==30:break
(P/'natural_source_candidates_v55.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print('source candidates',len(out))
for i,x in enumerate(out):print(i,x['title'],'|',x['source'])
