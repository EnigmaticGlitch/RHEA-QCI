"""Prospective source-shape stratification, SQuAD2 genuine positives and negatives.
No engine or model output is used to select cases. All earlier passage content excluded.
"""
import json,re,hashlib,pathlib,collections,difflib
P=pathlib.Path(__file__).resolve().parent
read=lambda f:json.loads((P/f).read_text());sha=lambda f:hashlib.sha256((P/f).read_bytes()).hexdigest()
def norm(s):return ' '.join(re.findall(r'\w+',s.casefold()))
def rank(s):return hashlib.sha256(('v55:'+s).encode()).digest()
old=[];ids=set()
for x in read('screening_legacy_fresh.json'):
 old.append(norm(' '.join(x['sentences'])));ids.update(z['id'] for z in x['pair'])
for f in ['external_frozen_cases.json','external_new_frozen.json']+[f'external_holdout_v{v}.json' for v in range(43,55)]+['training_v44.json']:
 for x in read(f):old.append(norm(' '.join(x['sentences'])));ids.add(x['id'])
old=set(old);cache={}
def overlaps(n):
 if n not in cache:cache[n]=n in old or any(n in p or p in n or (.8<len(n)/max(1,len(p))<1.25 and difflib.SequenceMatcher(None,n,p).quick_ratio()>=.92 and difflib.SequenceMatcher(None,n,p).ratio()>=.92) for p in old)
 return cache[n]
def split(c):
 spans=[];start=0
 for m in re.finditer(r'(?<=[.!?])\s+(?=[A-Z0-9“"(])',c):spans.append((start,m.start()));start=m.end()
 spans.append((start,len(c)));return spans
# Surface-only stratification, not evidence/entailment classification. Require
# temporal question + at least one source record with a year and conjunction.
def shape(s):return bool(re.search(r'\b(?:and|but)\b|;',s,re.I) and re.search(r'\b\d{4}\b',s))
P0=[];N=[];titles=collections.Counter();used=set();excluded=collections.Counter();pool=read('temporal_dev1_pool_v55.json')+read('holdout_pool_v51_all.json')
for x in sorted(pool,key=lambda x:rank(x['id'])):
 if len(P0)>=30 and len(N)>=30:break
 q=x['question'].strip();t=x['title'];c=x['context'];n=norm(c);impossible=x['is_impossible'];group='negative' if impossible else 'positive'
 if len(N if impossible else P0)>=30 or titles[group,t]>=5:continue
 if not re.match(r'(?i)^(?:when|in (?:what|which) year|(?:what|which) year)\b',q):continue
 spans=split(c);ss=[c[i:j].strip() for i,j in spans];a=[]
 if not any(shape(s) for s in ss):continue
 if not impossible:
  for v in x['answers']:
   i=v['answer_start'];z=v['text'];j=i+len(z)
   if c[i:j]!=z:continue
   for k,(u,w) in enumerate(spans):
    if u<=i and j<=w and [z,k] not in a:a.append([z,k])
  if not a or not any(shape(ss[k]) and re.search(r'\b\d{4}\b',z) for z,k in a):continue
 if x['id'] in ids or overlaps(n) or n in used:excluded['prior_or_same_passage']+=1;continue
 row=dict(id=x['id'],title=t,question=q,sentences=ss,accepted=a,origin='squad2-human-unanswerable' if impossible else 'squad1-or-2-human-answerable');(N if impossible else P0).append(row);titles[group,t]+=1;used.add(n)
out=P0+N
assert len(P0)>=5,(len(P0),len(N))
# Source negative pool exhausted in prior trials. Construct same-topic cross-passage
# mismatches, explicitly NOT human unanswerable labels. Require absent all gold
# spans and at least two absent content terms, while retaining lexical overlap.
stop=set('what which when where did does do was were has have had the a an of in on at to for with from and or by is be been year as how that this'.split())
lex=lambda s:{w for w in norm(s).split() if len(w)>2 and w not in stop}
for x in P0:
 if len(N)>=30:break
 q=lex(x['question']);cands=[y for y in pool if y['title']==x['title'] and y['id']!=x['id'] and norm(y['context']) not in used and norm(y['context']) not in old and not y['is_impossible']]
 for y in sorted(cands,key=lambda z:rank(x['id']+z['id'])):
  c=norm(y['context']);w=lex(c)
  if len(q-w)<2 or not q&w or any(norm(a) in c for a,j in x['accepted']):continue
  if overlaps(c):continue
  ss=[y['context'][i:j].strip() for i,j in split(y['context'])]
  if not any(shape(z) for z in ss):continue
  N.append(dict(id='mismatch-'+x['id'],title=y['title'],question=x['question'],sentences=ss,accepted=[],origin='constructed-same-topic-cross-passage-mismatch',question_source=x['id'],context_source=y['id']));used.add(c);break
frozen=read('external_holdout_v55.json');m=read('external_manifest_v55.json')
assert P0==frozen and len(P0)==m['human_answerable'] and len(N)==m['constructed_negative'] and all(not z['accepted'] for z in N)
assert sha('external_holdout_v55.json')==m['cases_sha256']
file=P/'recovered_negative_holdout_v55.json';file.write_text(json.dumps(N,ensure_ascii=False,indent=2))
meta=dict(cases_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),original_positive_cases_sha256=m['cases_sha256'],original_selection_script_sha256=sha('freeze_v55.py'),original_engine_sha256=m['engine_sha256'],original_rulebook_sha256=m['rulebook_sha256'],count=len(N),origin='constructed-same-topic-cross-passage-mismatch',note='Original deterministic selection generated 23 negatives but froze a list copy before appending them. Recovery changes only output serialization; positives byte/row-identical, no engine changes, negative content not scored previously. Separate post-scoring recovery, not part of the original frozen case digest.')
(P/'negative_recovery_manifest_v55.json').write_text(json.dumps(meta,indent=2));print(meta)
