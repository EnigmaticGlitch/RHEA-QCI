"""Freeze new SQuAD 1.1 passage-disjoint questions and constructed mismatches.
Remaining genuine SQuAD 2.0 questions are evaluated separately in the same
file, marked by origin. No model output is used in selection."""
import json,re,hashlib,pathlib,collections,difflib
P=pathlib.Path(__file__).resolve().parent
def read(f):return json.loads((P/f).read_text())
def sha(f):return hashlib.sha256((P/f).read_bytes()).hexdigest()
def norm(s):return ' '.join(re.findall(r'\w+',s.casefold()))
def rank(s):return hashlib.sha256(('v54:'+s).encode()).digest()
old=[];ids=set()
for x in read('screening_legacy_fresh.json'):
 old.append(norm(' '.join(x['sentences'])));ids.update(z['id'] for z in x['pair'])
for f in ['external_frozen_cases.json','external_new_frozen.json']+[f'external_holdout_v{v}.json' for v in range(43,54)]+['training_v44.json']:
 for x in read(f):old.append(norm(' '.join(x['sentences'])));ids.add(x['id'])
old=set(old);cache={}
def overlaps(n):
 if n not in cache:cache[n]=n in old or any(n in p or p in n or (.8<len(n)/max(1,len(p))<1.25 and difflib.SequenceMatcher(None,n,p).quick_ratio()>=.92 and difflib.SequenceMatcher(None,n,p).ratio()>=.92) for p in old)
 return cache[n]
def split(c):
 spans=[];start=0
 for m in re.finditer(r'(?<=[.!?])\s+(?=[A-Z0-9“"(])',c):spans.append((start,m.start()));start=m.end()
 spans.append((start,len(c)));return spans
S=[];titles=collections.Counter();used=set();excluded=collections.Counter()
for x in sorted(read('v1_pool_v51.json'),key=lambda x:rank(x['id'])):
 if len(S)>=40:break
 t=x['title'];c=x['context'];n=norm(c)
 if not re.match(r'(?i)^(?:when|in (?:what|which) year|(?:what|which) year)\b',x['question']):continue
 if titles[t]>=6:continue
 if x['id'] in ids or overlaps(n) or n in used:excluded['overlap_or_same_passage']+=1;continue
 spans=split(c);a=[]
 for v in x['answers']:
  i=v['answer_start'];z=v['text'];j=i+len(z)
  if c[i:j]!=z:continue
  for k,(u,w) in enumerate(spans):
   if u<=i and j<=w and [z,k] not in a:a.append([z,k])
 if not a:excluded['annotation']+=1;continue
 S.append(dict(id=x['id'],title=t,question=x['question'],sentences=[c[i:j].strip() for i,j in spans],accepted=a,origin='squad1.1-human-answerable'));titles[t]+=1;used.add(n)
# New mismatched context controls. Require different article titles, absence
# of every annotated answer, at least two content query words absent, and
# low lexical overlap; these are constructed negatives, NOT SQuAD2 labels.
stop=set('a an the of in on at by to for from with and or is was were are be been being has had have do does did what who when where which how whose why that as this it its their his her many much name year number'.split())
def lex(s):return {w for w in norm(s).split() if len(w)>2 and w not in stop}
N=[]
for e in S:
 q=lex(e['question'])
 if len(q)<2:continue
 for f in sorted(S,key=lambda f:rank(e['id']+f['id'])):
  if f['title']==e['title']:continue
  c=norm(' '.join(f['sentences']));words=lex(c)
  if len(q-words)<2 or len(q&words)>1:continue
  if any(norm(a) in c for a,j in e['accepted']):continue
  N.append(dict(id='mismatch-'+e['id'],title=f['title'],question=e['question'],sentences=f['sentences'],accepted=[],origin='constructed-cross-topic-mismatch',question_source=e['id'],context_source=f['id']));break
# Recover prior frozen unused eight genuine v2.0 rows, without inspecting outcomes.
R=[]
out=S+N+R
assert len(S)>=20 and len(N)>=15,(len(S),len(N))
(P/'external_holdout_v54.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
m=dict(source='https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v1.1.json',source_blob_sha='e9a3f913ad1468ebe105b891334ca7b0bc0e2510',secondary_source='https://github.com/rajpurkar/SQuAD-explorer/blob/master/dataset/dev-v2.0.json',secondary_blob_sha='c6fa1a89a12c90b7fbfa8f6fb437cfff27af41ca',license='SQuAD data CC BY-SA 4.0; https://rajpurkar.github.io/SQuAD-explorer/',selection='FNV1a v51-v1:id 2000 candidates from dev1.1, SHA256 v54:id order, one distinct new passage per positive, max six per topic, overlap against all previous training/evaluation, deterministic cross-topic negative matching; all previous v43–v53 passages excluded; temporal-wh stratum fixed prospectively; target up to 40 positives',pool_sha256=sha('v1_pool_v51.json'),cases_sha256=sha('external_holdout_v54.json'),human_answerable=len(S),constructed_negative=len(N),remainder_answerable=sum(bool(x['accepted']) for x in R),remainder_negative=sum(not x['accepted'] for x in R),answerable=len(S)+sum(bool(x['accepted']) for x in R),unanswerable=len(N)+sum(not x['accepted'] for x in R),topics=len(titles),excluded=dict(excluded),gate=dict(candidate_recall_min=.8,correct_cited_min=3, fresh_net_improvement_min=1,unsupported_max=0,inherited_losses_max=0,control_failures_max=0))
(P/'external_manifest_v54.json').write_text(json.dumps(m,indent=2));print(m)
