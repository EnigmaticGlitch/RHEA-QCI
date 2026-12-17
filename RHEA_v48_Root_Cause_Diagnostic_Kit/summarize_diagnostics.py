"""Post-score aggregation and annotated failure-review CSV."""
import json,csv,collections,pathlib
P=pathlib.Path(__file__).resolve().parent
def read(s):return json.loads((P/s).read_text())
rows=read('diagnostic_ledger_v48.json')
probes={r['id']:r for r in read('scope_currency_probe_v48.json')}
notes=read('review_notes_v48.json')
pos=[r for r in rows if r['accepted']];neg=[r for r in rows if not r['accepted']]
miss=[r for r in pos if r['production']['answer'] is None]
present=[r for r in miss if r['candidate_rank'] is not None and r['candidate_rank']<=2048]
absent=[r for r in miss if r not in present]
assert len(rows)==120 and len(miss)==59 and len(present)==52 and len(absent)==7
def routed(r):return any(r['question_routes'].values())
def count_routes(rs):return {k:sum(bool(r['question_routes'][k]) for r in rs) for k in rs[0]['question_routes']}
def stats(r):
    return dict(total=len(r),retained=sum(x['candidate_rank'] is not None and x['candidate_rank']<=2048 for x in r),unlimited=sum(x['candidate_rank'] is not None for x in r),rank_one=sum(x['candidate_rank']==1 for x in r),top_32=sum(x['candidate_rank'] is not None and x['candidate_rank']<=32 for x in r),any_tested_route=sum(routed(x) for x in r),routes=count_routes(r),raw_cloze=sum(bool(x['cloze_raw']) for x in r),raw_compiler=sum(bool(x['compiler_raw']) for x in r),queries_with_nonempty_pmr=sum(any(c['nonempty_steps']>0 for c in x['production']['gate_calls']) for x in r),injection_admitted=sum(bool(x['injection'] and x['injection']['admitted']) for x in r))
correct=lambda x,y: [y['answer'],y['citation']] in x['accepted'] if x['accepted'] else y['answer'] is None
summary=dict(answerable=stats(pos),missed=stats(miss),retained_but_missed=stats(present),missing_candidate=stats(absent),unanswerable=stats(neg),production_correct=sum(correct(x,x['production']) for x in rows),uncapped_correct=sum(correct(x,x['unlimited']) for x in rows),all_decisions_unchanged_at_unlimited=all((x['production']['answer'],x['production']['citation'],x['production']['reason'])==(x['unlimited']['answer'],x['unlimited']['citation'],x['unlimited']['reason']) for x in rows),calls=sum(len(x['production']['gate_calls']) for x in rows),candidate_probe={k:sum(probes[x['id']]['stages'][k]['within_cap'] for x in pos) for k in next(iter(probes.values()))['stages']},review=dict(collections.Counter(n[1] for n in notes.values())))
(P/'diagnostic_summary_v48.json').write_text(json.dumps(summary,indent=2))
fields=['index','id','topic','question','accepted_answers_with_citation','supporting_sentences','candidate_rank','first_block','question_routes','raw_cloze_matches','raw_compiler_matches','pmr_nonempty','cap_ablation_answer','scope_probe_rank','currency_probe_rank','manual_obstacles','manual_annotation_status','review_note']
with (P/'failure_review_v48.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
    for x in miss:
        note=notes[str(x['index'])];p=probes[x['id']]['stages']
        block=('candidate scope selection' if p['quote_access']['rank'] is not None else 'candidate leading symbol') if x['candidate_rank'] is None else ('no tested question route' if not routed(x) else 'no structural proof')
        w.writerow(dict(index=x['index'],id=x['id'],topic=x['title'],question=x['question'],accepted_answers_with_citation=json.dumps(x['accepted'],ensure_ascii=False),supporting_sentences=json.dumps({i:x['sentences'][i] for a,i in x['accepted']},ensure_ascii=False),candidate_rank=x['candidate_rank'],first_block=block,question_routes='; '.join(k for k,v in x['question_routes'].items() if v),raw_cloze_matches=len(x['cloze_raw']),raw_compiler_matches=len(x['compiler_raw']),pmr_nonempty=any(c['nonempty_steps'] for c in x['production']['gate_calls']),cap_ablation_answer=x['unlimited']['answer'],scope_probe_rank=p['quote_access']['rank'],currency_probe_rank=p['currency_access']['rank'],manual_obstacles=note[0],manual_annotation_status=note[1],review_note=note[2]))
print(json.dumps(summary,indent=2))
