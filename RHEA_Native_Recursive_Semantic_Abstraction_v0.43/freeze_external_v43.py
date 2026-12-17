import json,re,hashlib,pathlib,collections,difflib
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return ' '.join(re.findall(r'\w+',s.lower()))
prior=json.loads((P/'screening_legacy_fresh.json').read_text())
old=[norm(' '.join(x['sentences'])) for x in prior]
ids={q['id'] for x in prior for q in x['pair']}
for f in ['external_frozen_cases.json','external_new_frozen.json']:
 for x in json.loads((P/f).read_text()):old.append(norm(' '.join(x['sentences'])));ids.add(x['id'])
pool=json.loads((P/'external_pool_v43.json').read_text())
out=[];counts=collections.Counter();titles=collections.Counter();reasons=collections.Counter()
for x in pool:
 b=int(x['is_impossible']);t=x['title']
 if counts[b]>=60 or titles[t,b]>=4:continue
 c=x['context'];n=norm(c)
 if x['id'] in ids or any(n==p or n in p or p in n or (0.8<len(n)/max(1,len(p))<1.25 and difflib.SequenceMatcher(None,n,p).quick_ratio()>=.92 and difflib.SequenceMatcher(None,n,p).ratio()>=.92) for p in old):reasons['overlap']+=1;continue
 # Splitting with raw offsets; answer spans must be contained verbatim.
 spans=[];start=0
 for m in re.finditer(r'(?<=[.!?])\s+(?=[A-Z0-9“"(])',c):
  spans.append((start,m.start()));start=m.end()
 spans.append((start,len(c)))
 s=[c[i:j].strip() for i,j in spans]
 accepted=[]
 if not b:
  for a in x['answers']:
   i=a['answer_start'];v=a['text'];j=i+len(v)
   if c[i:j]!=v:continue
   for k,(u,w) in enumerate(spans):
    if u<=i and j<=w and v in s[k] and [v,k] not in accepted:accepted.append([v,k])
  if not accepted:reasons['annotation']+=1;continue
 out.append(dict(id=x['id'],title=t,question=x['question'],sentences=s,accepted=accepted));counts[b]+=1;titles[t,b]+=1
(P/'external_holdout_v43.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
m=dict(source='https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v2.0.json',source_blob_sha='c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca',dataset='SQuAD 2.0 Dev',source_total=11873,pool_sha256=sha(P/'external_pool_v43.json'),cases_sha256=sha(P/'external_holdout_v43.json'),answerable=counts[0],unanswerable=counts[1],topics=len(set(x['title'] for x in out)),excluded=dict(reasons),selection='FNV1a rank of v43:id, first 180 per class in source pool, max 6 per topic per class; screened vs archived and prior external; up to 60 per class, max 4 per topic per class',license='CC BY-SA 4.0; Rajpurkar, Jia, Liang; https://rajpurkar.github.io/SQuAD-explorer/; derived punctuation segmentation and filtered sample')
(P/'external_manifest_v43.json').write_text(json.dumps(m,indent=2));print(m)
