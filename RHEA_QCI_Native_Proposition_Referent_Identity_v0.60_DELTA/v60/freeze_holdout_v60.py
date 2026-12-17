"""Freeze independent SQuAD temporal cases before v60 inference. No inference import."""
from __future__ import annotations
import hashlib,json,pathlib,re
P=pathlib.Path(__file__).resolve().parent
D=P.parent
rows=json.loads((D/'v55/v1_pool_v51.json').read_text())
prior=[]
for filename in ('v55/training_v44.json','v55/external_holdout_v55.json','v55/natural_challenge_v55.json','v56/fresh_v56.json'):
    old=json.loads((D/filename).read_text());prior.extend(old)
for filename in ('v58/natural_holdout_v58.json','v58/natural_holdout_v59.json'):
    prior.extend(json.loads((D/filename).read_text())['cases'])
def norm(s):return ' '.join(re.findall(r'[a-z0-9]+',s.casefold()))
def sh(s):
    w=norm(s).split();return {' '.join(w[i:i+8]) for i in range(max(0,len(w)-7))}
seen={norm(x.get('context') or ' '.join(x.get('sentences',[]))) for x in prior}
used_ids={x.get('id') for x in prior}
usedsh=set().union(*(sh(s) for s in seen if s))
proposals=[]
for e in rows:
    q=e['question'];s=e['context'];ctx=norm(s)
    if not re.match(r'^(?:when|what year|which year|in what year)\b',q,re.I):continue
    if not 80<len(s)<=7000 or ctx in seen or e['id'] in used_ids:continue
    matches=[a['text'] for a in e.get('answers',[]) if 1<len(a['text'])<31 and re.search(r'\b(?:1[0-9]{3}|20[0-9]{2})\b',a['text']) and a['text'] in s]
    if not matches:continue
    ss=sh(s)
    if len(ss&usedsh)/max(1,len(ss))>0.35:continue
    k=hashlib.sha256(('qci-v60-unseen-reserved:'+e['id']+q).encode()).hexdigest()
    proposals.append((k,e,sorted(set(matches))))
proposals.sort()
selected=[];titles={};contexts=set()
for k,e,golds in proposals:
    ctx=norm(e['context'])
    if titles.get(e['title'],0)>=3 or ctx in contexts:continue
    selected.append(dict(id=e['id'],title=e['title'],sentences=[e['context']],question=e['question'],accepted=[[x,0] for x in golds],origin='unseen-squad-temporal-positive-v60'))
    titles[e['title']]=titles.get(e['title'],0)+1;contexts.add(ctx)
    if len(selected)>=25:break
assert len(selected)>=15, len(selected)
neg=[]
for e in selected:
    q=e['question'];m=re.search(r'\bdid\s+(.+?)\s+([A-Za-z]{3,}(?:ed|ing|e|s)?)\b',q,re.I)
    if not m:continue
    nonsense='the Unmentioned Jade Committee'
    if nonsense.casefold() in e['sentences'][0].casefold():continue
    qq=q[:m.start(1)]+nonsense+q[m.end(1):]
    neg.append(dict(id='swap-'+e['id'],title=e['title'],sentences=e['sentences'],question=qq,accepted=[],origin='constructed-role-swap-negative-v60'))
    if len(neg)>=15:break
body=dict(source='archived SQuAD human-authored QA / source excerpts; controls mechanically altered',method='SHA256 seeded prior to v60 model execution; source/context overlap filtered',eligible=len(proposals),positives=len(selected),negatives=len(neg),cases=selected+neg)
out=P/'holdout_v60.json'
assert not out.exists()
out.write_text(json.dumps(body,ensure_ascii=False,indent=2))
manifest={'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'source_pool_sha256':hashlib.sha256((D/'v55/v1_pool_v51.json').read_bytes()).hexdigest(),'positives':len(selected),'negatives':len(neg),'frozen_before_v60_inference':True,'selected_ids':[x['id'] for x in selected], 'excluded_prior_count':len(prior)}
(P/'holdout_freeze_v60.json').write_text(json.dumps(manifest,indent=2))
out.chmod(0o444)
(P/'holdout_freeze_v60.json').chmod(0o444)
print(json.dumps({'eligible':len(proposals),'positives':len(selected),'negatives':len(neg),'sha256':manifest['sha256']}))
