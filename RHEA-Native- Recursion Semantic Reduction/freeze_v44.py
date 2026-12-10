import json,re,hashlib,pathlib,collections,difflib
P=pathlib.Path(__file__).resolve().parent
def read(f):return json.loads((P/f).read_text())
def sha(f):return hashlib.sha256((P/f).read_bytes()).hexdigest()
def norm(s):return ' '.join(re.findall(r'\w+',s.lower()))
def convert(x):
 c=x['context'];spans=[];start=0
 for m in re.finditer(r'(?<=[.!?])\s+(?=[A-Z0-9“"(])',c):
  spans.append((start,m.start()));start=m.end()
 spans.append((start,len(c)));s=[c[i:j].strip() for i,j in spans];a=[]
 if not x['is_impossible']:
  for z in x['answers']:
   i=z['answer_start'];v=z['text'];j=i+len(v)
   if c[i:j]!=v:continue
   for k,(u,w) in enumerate(spans):
    if u<=i and j<=w and v in s[k] and [v,k] not in a:a.append([v,k])
  if not a:return None
 return dict(id=x['id'],title=x['title'],question=x['question'],sentences=s,accepted=a)
train=[z for x in read('training_pool_v44.json') if (z:=convert(x))]
(P/'training_v44.json').write_text(json.dumps(train,ensure_ascii=False,indent=2))
old=[];ids=set()
for x in read('screening_legacy_fresh.json'):
 old.append(norm(' '.join(x['sentences'])));ids.update(z['id'] for z in x['pair'])
for f in ['external_frozen_cases.json','external_new_frozen.json','external_holdout_v43.json','training_v44.json']:
 for x in read(f):old.append(norm(' '.join(x['sentences'])));ids.add(x['id'])
old=set(old);counts=collections.Counter();titles=collections.Counter();excluded=collections.Counter();out=[]
for x in read('holdout_pool_v44.json'):
 b=int(x['is_impossible']);t=x['title']
 if counts[b]>=60 or titles[t,b]>=6:continue
 n=norm(x['context'])
 if x['id'] in ids or any(n==p or n in p or p in n or (.8<len(n)/max(1,len(p))<1.25 and difflib.SequenceMatcher(None,n,p).quick_ratio()>=.92 and difflib.SequenceMatcher(None,n,p).ratio()>=.92) for p in old):excluded['overlap']+=1;continue
 z=convert(x)
 if not z:excluded['annotation']+=1;continue
 out.append(z);counts[b]+=1;titles[t,b]+=1
(P/'external_holdout_v44.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
m=dict(source='https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v2.0.json',source_blob_sha='c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca',license='SQuAD 2.0, Rajpurkar, Jia, Liang; CC BY-SA 4.0; https://rajpurkar.github.io/SQuAD-explorer/',selection='FNV1a v44-topic: title ranks first 17 holdout topics; 18 training topics; FNV1a v44:id within class, up to 3200 positives and 1200 negatives training (all 3038 available positives), 210 per class holdout pool; screen against prior evaluation and training, up to 60/class, 6/class/topic',training_pool_sha256=sha('training_pool_v44.json'),holdout_pool_sha256=sha('holdout_pool_v44.json'),training_sha256=sha('training_v44.json'),cases_sha256=sha('external_holdout_v44.json'),training_answerable=sum(bool(x['accepted']) for x in train),training_unanswerable=sum(not x['accepted'] for x in train),holdout_answerable=counts[0],holdout_unanswerable=counts[1],holdout_topics=len(set(x['title'] for x in out)),excluded=dict(excluded),gate={'fresh_correct_cited_min':6,'fresh_unsupported_max':0,'inherited_losses_max':0,'controlled_failures_max':0})
(P/'external_manifest_v44.json').write_text(json.dumps(m,indent=2));print(m)
