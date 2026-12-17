"""Bounded, certificate-backed risk screen of authenticated v56 outputs.

Reads the separate v56 records verified by seal_diagnostics_v56.py. Does not
pretend cached data is a new inference execution.
"""
import json,pathlib,hashlib,collections
P=pathlib.Path(__file__).resolve().parent
records=json.loads((P.parent/'v56/replay_v56.json').read_text())
assert len(records)==4518
out={'total_cached':len(records),'cached_correct':sum(x['selected']['correct'] for x in records),
  'cached_emissions':0,'cached_abstentions':0,
  'local_parent_root_mismatches':[],'emissions_without_roots':[],
  'emissions_without_valid_source_index':[],'raw_prompts_to_reconstruct':[],
  'positive_with_did_not':[],'positive_with_later_did_not':[],
  'positive_with_same_record_did_not':[], 'changed_v56':[],'families':{}}
for i,x in enumerate(records):
 c=x['case'];r=x['selected'];b=x['base']
 out['families'][c['family']]=out['families'].get(c['family'],0)+1
 if (b['answer'],b['citation'])!=(r['answer'],r['citation']):out['changed_v56'].append(i)
 if r['answer'] is None:out['cached_abstentions']+=1;continue
 out['cached_emissions']+=1
 ts=r['roots'] or []
 loc=set(v for t in ts for v in t.get('local_roots',[]));parents=set(v for t in ts for v in t.get('parent_roots',[]))
 if not loc:out['emissions_without_roots'].append(i)
 if loc!=parents:out['local_parent_root_mismatches'].append(i)
 ss=c['sentences'];citation=r['citation']
 if c.get('prompt') is not None:out['raw_prompts_to_reconstruct'].append(i)
 elif citation is None or citation<0 or citation>=len(ss):out['emissions_without_valid_source_index'].append(i)
 if any('did not' in s.casefold() for s in ss):out['positive_with_did_not'].append(i)
 if citation is not None and 0<=citation<len(ss):
  if any('did not' in s.casefold() for s in ss[citation+1:]):out['positive_with_later_did_not'].append(i)
  if 'did not' in ss[citation].casefold():out['positive_with_same_record_did_not'].append(i)
# Every new strict negative veto requires an emitted prior affirmative proof and
# a later plain owned 'did not'; this is a necessary, not sufficient condition.
# Raw-prompt cases must be re-run through the true semantic_context splitter.
assert not out['local_parent_root_mismatches'] and not out['emissions_without_roots']
assert not out['emissions_without_valid_source_index']
assert not out['positive_with_later_did_not']
# Source-line parsing still needed for raw prompts, and for potential
# within-record corrections (the strict negative check requires later index).
risk=set(out['raw_prompts_to_reconstruct']+out['positive_with_did_not']+out['changed_v56'])
for i,x in enumerate(records):
 if x['case']['family'] in ('adversarial','fresh-human'):risk.add(i)
# Add stable deterministic stratified inherited examples including historical
# actor roles, nested sources, OPEC and other frozen family cases.
byfam=collections.defaultdict(list)
for i,x in enumerate(records):byfam[x['case']['family']].append(i)
for family,idxs in sorted(byfam.items()):
 if len(risk)>260:break
 risk.add(idxs[0]);risk.add(idxs[len(idxs)//2])
out['live_replay_indices']=sorted(risk)
out['live_replay_requested']=len(risk)
out['cache_file_sha256']=hashlib.sha256((P.parent/'v56/replay_v56.json').read_bytes()).hexdigest()
(P/'screen_v57.json').write_text(json.dumps(out,indent=2))
print(json.dumps({k:v for k,v in out.items() if k in ('total_cached','cached_correct','cached_emissions','cached_abstentions','emissions_without_roots','local_parent_root_mismatches','positive_with_did_not','positive_with_later_did_not','raw_prompts_to_reconstruct','live_replay_requested','changed_v56')},indent=2))
