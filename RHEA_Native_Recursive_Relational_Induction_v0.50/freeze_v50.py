import json,re,hashlib,pathlib,collections,difflib
P=pathlib.Path(__file__).resolve().parent
def read(f):return json.loads((P/f).read_text())
def sha(f):return hashlib.sha256((P/f).read_bytes()).hexdigest()
def norm(s):return ' '.join(re.findall(r'\w+',s.lower()))
old=[];ids=set()
for x in read('screening_legacy_fresh.json'):
 old.append(norm(' '.join(x['sentences'])));ids.update(z['id'] for z in x['pair'])
for f in ['external_frozen_cases.json','external_new_frozen.json','external_holdout_v43.json','external_holdout_v44.json','external_holdout_v45.json','external_holdout_v46.json','external_holdout_v47.json','external_holdout_v48.json','external_holdout_v49.json','training_v44.json']:
 for x in read(f):old.append(norm(' '.join(x['sentences'])));ids.add(x['id'])
old=set(old);out=[];counts=collections.Counter();titles=collections.Counter();ex=collections.Counter()
for x in sorted(read('holdout_pool_v50.json'),key=lambda x:hashlib.sha256(('v50:'+x['id']).encode()).digest()):
 b=int(x['is_impossible']);t=x['title']
 if counts[b]>=60 or titles[t,b]>=6:continue
 c=x['context'];n=norm(c)
 if x['id'] in ids or any(n==p or n in p or p in n or (.8<len(n)/max(1,len(p))<1.25 and difflib.SequenceMatcher(None,n,p).quick_ratio()>=.92 and difflib.SequenceMatcher(None,n,p).ratio()>=.92) for p in old):ex['overlap']+=1;continue
 spans=[];start=0
 for m in re.finditer(r'(?<=[.!?])\s+(?=[A-Z0-9“"(])',c):
  spans.append((start,m.start()));start=m.end()
 spans.append((start,len(c)));s=[c[i:j].strip() for i,j in spans];a=[]
 if not b:
  for v in x['answers']:
   i=v['answer_start'];z=v['text'];j=i+len(z)
   if c[i:j]!=z:continue
   for k,(u,w) in enumerate(spans):
    if u<=i and j<=w and z in s[k] and [z,k] not in a:a.append([z,k])
  if not a:ex['annotation']+=1;continue
 out.append(dict(id=x['id'],title=t,question=x['question'],sentences=s,accepted=a));counts[b]+=1;titles[t,b]+=1
(P/'external_holdout_v50.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
m=dict(source='https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v2.0.json',source_blob_sha='c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca',license='SQuAD 2.0, Rajpurkar, Jia, Liang; CC BY-SA 4.0; https://rajpurkar.github.io/SQuAD-explorer/',selection='SHA256 v50:id unused excluded-topic pool, V44 excluded training topics; full 17 excluded topics; overlap screen against prior evaluated and training sources; max 60/class and 6/class/topic',pool_sha256=sha('holdout_pool_v50.json'),cases_sha256=sha('external_holdout_v50.json'),answerable=counts[0],unanswerable=counts[1],topics=len(set(x['title'] for x in out)),excluded=dict(ex),gate=dict(candidate_recall_min=.8,correct_cited_min=6,unsupported_max=0,inherited_losses_max=0,control_failures_max=0))
(P/'external_manifest_v50.json').write_text(json.dumps(m,indent=2));print(m)
