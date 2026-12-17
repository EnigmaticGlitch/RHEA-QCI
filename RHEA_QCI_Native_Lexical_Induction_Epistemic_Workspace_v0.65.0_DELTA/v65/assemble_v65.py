"""Deterministically assemble independently executed replay chunks.

No cases are silently omitted or double-counted. Historical replay is not
fresh independent evaluation; recorded decisions are exact comparators.
"""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
intervals=[(0,400),(400,1200),(1200,2000),(2000,2800),(2800,3600),(3600,4400),(4400,5200),(5200,5688)]
allrows=[];by_set={};peak=0;changed=loss=gain=newwrong=0;time_weight=0
for a,b in intervals:
 s=json.loads((ROOT/f'replay_summary_v65_{a}-{b}.json').read_text())
 rows=[json.loads(line) for line in (ROOT/f'replay_rows_v65_{a}-{b}.jsonl').read_text().splitlines()]
 assert len(rows)==s['records']==b-a and s['offset']==a,(a,b)
 assert s['mismatches']==[]
 assert s['changed_outputs']==0 and s['lost_correct']==0 and s['new_wrong_emissions']==0,(a,b)
 allrows.extend(rows)
 peak=max(peak,s['peak_rss_kib'])
 time_weight+=s['mean_ms']*len(rows)
 changed+=s['changed_outputs'];loss+=s['lost_correct'];gain+=s['gained_correct'];newwrong+=s['new_wrong_emissions']
 for k,v in s['by_set'].items():
  slot=by_set.setdefault(k,dict(records=0,archived_correct=0,new_correct=0,changed=0))
  for z,n in v.items():slot[z]+=n
assert len(allrows)==5688
assert len({(r['set'],r['index'],r['id']) for r in allrows})==5688
assert sum(r['baseline_correct'] for r in allrows)==4608
assert sum(r['extension_correct'] for r in allrows)==4608
assert all(r['same'] for r in allrows)
raw=''.join(json.dumps(r,separators=(',',':'),sort_keys=True,ensure_ascii=False)+'\n' for r in allrows).encode()
(ROOT/'replay_rows_v65.jsonl').write_bytes(raw)
summary=dict(version='0.65.0',parent='v0.64.1 selected research candidate',records=5688,
             correct_before=4608,correct_after=4608,changed_outputs=changed,
             lost_correct=loss,gained_correct=gain,new_wrong_emissions=newwrong,
             mean_candidate_ms=round(time_weight/5688,4),
             peak_individual_worker_rss_kib=peak,by_set=by_set,
             data_sha256=hashlib.sha256(raw).hexdigest(),
             provenance='Exact 12 frozen inherited research sets, overlapping cases possible; not independent')
(ROOT/'replay_summary_v65.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(summary,indent=2))
