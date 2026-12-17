"""Create transparent constructed semantic teaching fixtures from exposed v64 controls."""
import json,hashlib,re
from pathlib import Path
P=Path(__file__).resolve().parent
prior=json.loads((P.parent/'v64/controls_v64.json').read_text())
variants={'restore':'mend','restored':'mended','repair':'fix','repaired':'fixed'}
positives=[];negatives=[]
for old in prior:
 matches=[k for k in variants if re.search(r'\b'+k+r'\b',old['question'],re.I)]
 if len(matches)!=1:continue
 k=matches[0];alias=variants[k]
 q=re.sub(r'\b'+k+r'\b',alias,old['question'],flags=re.I)
 ss=list(old['sentences'])+[f'For this record, "{alias}" means "{k}".']
 case={'id':'explicit-'+old['id'],'sentences':ss,'question':q,'expected':old['expected'],
       'gold':old.get('gold'),'original_id':old['id'],'canonical_question':old['question'],
       'provenance':'constructed mutation of exposed v64 controlled fixture; not independent'}
 if old['expected'] is None:negatives.append(case)
 else:positives.append(case)
# Deterministic bounded, cover different structural variants and two predicate families.
selected=positives[:20]+negatives[:25]
assert len(positives)>=20 and len(negatives)>=25,(len(positives),len(negatives))
raw=json.dumps(selected,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
(P/'constructed_v65.json').write_text(json.dumps(selected,indent=2,ensure_ascii=False))
(P/'constructed_v65.sha256').write_text(hashlib.sha256((P/'constructed_v65.json').read_bytes()).hexdigest()+'\n')
print('FROZEN',len(selected),'cases; positive',len([x for x in selected if x['expected']]),'negative',len([x for x in selected if not x['expected']]),'sha256',hashlib.sha256((P/'constructed_v65.json').read_bytes()).hexdigest())
