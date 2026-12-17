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
(P/'external_holdout_v55.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
m=dict(source='https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v1.1.json',source_blob_sha='e9a3f913ad1468ebe105b891334ca7b0bc0e2510',secondary_source_blob_sha='c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca',license='SQuAD data CC BY-SA 4.0; https://rajpurkar.github.io/SQuAD-explorer/',selection='Full SQuAD1.1 dev blob (10570 questions, 928 temporal-wh); SQuAD2 dev pool 11873, SHA256 v55:id order; temporal-wh and conjunction/year source stratum; positive label has year in annotated span in one such record; genuine human negatives sought first; if exhausted, constructed same-topic mismatches with absent annotated answer and >=2 absent content terms; all earlier training and evaluation overlap excluded, max five per title/label, distinct passage for every row',pool_sha256=sha('temporal_dev1_pool_v55.json'),secondary_pool_sha256=sha('holdout_pool_v51_all.json'),cases_sha256=sha('external_holdout_v55.json'),human_answerable=len(P0),human_unanswerable=sum(z['origin']=='squad2-human-unanswerable' for z in N),constructed_negative=sum(z['origin'].startswith('constructed') for z in N),answerable=len(P0),unanswerable=len(N),topics=len({z['title'] for z in out}),excluded=dict(excluded),gate=dict(candidate_recall_min=.8,correct_cited_min=2,fresh_net_improvement_min=1,unsupported_max=0,inherited_losses_max=0,control_failures_max=0))
(P/'external_manifest_v55.json').write_text(json.dumps(m,indent=2));print(m)
