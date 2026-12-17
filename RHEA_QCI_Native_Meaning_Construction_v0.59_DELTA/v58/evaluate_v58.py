"""Auditable v0.58 evaluation. Never mutates frozen v0.55/v0.56/v0.57."""
from __future__ import annotations
import collections, hashlib, json, os, pathlib, resource, statistics, sys, time
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v56'))
sys.path.insert(0,str(P.parent/'v57'))
import audit_v56 as A
from probe_v58 import configure,answer
from native_meaning_graph_v58 import sha

def get_cases():
    mode=sys.argv[sys.argv.index('--mode')+1]
    if mode=='regression':
        prior=A.read('replay_v56.json')
        return mode,[dict(index=i,case=z['case'],previous=z['selected']) for i,z in enumerate(prior)]
    if mode=='natural':
        obj=json.loads((P/'natural_holdout_v58.json').read_text());freeze=json.loads((P/'natural_freeze_v58.json').read_text());assert hashlib.sha256((P/'natural_holdout_v58.json').read_bytes()).hexdigest()==freeze['cases_sha256']
        return mode,[dict(index=i,case={**c,'family':c['origin'],'prompt':None},previous=None) for i,c in enumerate(obj['cases'])]
    if mode=='exhausted':
        obj=A.read('fresh_v56.json')
        return mode,[dict(index=i,case={**c,'family':'exhausted-fresh-human','prompt':None},previous=None) for i,c in enumerate(obj)]
    if mode=='development':
        data=[]
        for fname in ('dev_cases_v58.json','complex_dev_v58.json','adversarial_new_v58.json'):
            data+=json.loads((P/fname).read_text())
        return mode,[dict(index=i,case={**c,'family':'controlled-dev','prompt':None},previous=None) for i,c in enumerate(data)]
    raise ValueError(mode)

def score(c,r):
    gold=c.get('accepted')
    if gold is not None:return ([r['answer'],r['citation']] in gold if gold else r['answer'] is None)
    return r['answer']==c.get('expected') and (c.get('gold') is None or r['citation'] in c['gold'])

def run():
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from segmented_substrate import canonical
    N,M,m,root,E,T,R=configure()
    ctx=(N,M,m,root,E,T,R)
    mode,cases=get_cases()
    start=int(sys.argv[sys.argv.index('--start')+1]) if '--start' in sys.argv else 0
    stop=int(sys.argv[sys.argv.index('--stop')+1]) if '--stop' in sys.argv else len(cases)
    if not (0<=start<stop<=len(cases)):raise ValueError((start,stop,len(cases)))
    output=P/'runs_v58';output.mkdir(exist_ok=True)
    key=P.parent/'RHEA_v58_Receipt_Key.bin'
    crypto=RHEACryptoMethod()
    if key.exists():
        if key.stat().st_size!=32:raise ValueError('wrong key size')
        crypto._root=key.read_bytes()
    else:
        import secrets
        fd=os.open(key,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        with os.fdopen(fd,'wb') as f:f.write(crypto._root)
    packets=[];rows=[]
    model_digest=hashlib.sha256((P/'native_meaning_graph_v58.py').read_bytes()).hexdigest()
    for obj in cases[start:stop]:
        c=obj['case'];i=obj['index']
        ss,q=c['sentences'],c['question']
        prompt=c.get('prompt')
        if prompt:
            from semantic_investigation import core
            try:ss,q=core.split_prompt(prompt)
            except ValueError:pass
        t0=time.perf_counter_ns()
        base,selected,result,tr=answer(ss,q,ctx,prompt=prompt)
        elapsed=(time.perf_counter_ns()-t0)/1e6
        prev=obj['previous']
        if prev is not None:
            assert (selected['answer'],selected['citation'])==(prev['answer'],prev['citation']),(i,c['id'],'parent-not-reproduced',selected['answer'],prev['answer'])
        before=score(c,selected);after=score(c,result)
        changed=(selected['answer'],selected['citation'])!=(result['answer'],result['citation'])
        row=dict(index=i,id=c['id'],family=c.get('family',mode),source_sha256=[hashlib.sha256(s.encode()).hexdigest() for s in ss],question_sha256=hashlib.sha256(q.encode()).hexdigest(),
          parent_answer=selected['answer'],parent_citation=selected['citation'],answer=result['answer'],citation=result['citation'],
          correct_before=before,correct_after=after,changed=changed,typed_before=tr['typed_before'],typed_after=tr['typed_after'],
          can_investigate=tr['can_enter'],semantic_state=tr['graph']['state'],events_compiled=len(tr['graph'].get('events',[])),
          number_opaque=len(tr['graph'].get('opaque',[])),pmr_trace=result.get('trace',[])[-1] if result.get('trace') else None,
          native_authority=bool(result.get('trace') and result['trace'][-1].get('local_roots') and result['trace'][-1].get('local_roots')==result['trace'][-1].get('parent_roots')) if result['answer'] is not None else None,
          elapsed_ms=round(elapsed,4),compiler_sha256=model_digest)
        if row['answer'] is not None:
            assert row['native_authority'],('no-PMR-roots',i)
            assert row['citation'] is not None and 0<=row['citation']<len(ss)
            if changed:assert row['answer'] in ss[row['citation']],('new-answer-not-in-cited-source',i)
        raw=canonical(row)
        ctext=crypto.seal(raw,context=f'v58/{mode}/{i}',purpose='semantic-audit')
        assert crypto.open(ctext,context=f'v58/{mode}/{i}',purpose='semantic-audit')==raw
        rows.append(row);packets.append(ctext.hex())
        if (len(rows))%250==0:print('v58',mode,start,stop,'processed',len(rows),flush=True)
    crypto.close()
    filename=f'{mode}_{start:04d}_{stop:04d}'
    (output/f'{filename}.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False,allow_nan=False))
    (output/f'{filename}.sealed.json').write_text(json.dumps(packets))
    families={}
    for fam in sorted({r['family'] for r in rows}):
        z=[r for r in rows if r['family']==fam]
        families[fam]=dict(total=len(z),correct_parent=sum(r['correct_before'] for r in z),correct_v58=sum(r['correct_after'] for r in z),changes=sum(r['changed'] for r in z),gained=sum(not r['correct_before'] and r['correct_after'] for r in z),lost=sum(r['correct_before'] and not r['correct_after'] for r in z),new_unsupported=sum((r['parent_answer'] is None and r['answer'] is not None and not r['correct_after']) for r in z),mean_ms=round(statistics.mean(r['elapsed_ms'] for r in z),3),p95_ms=round(sorted(r['elapsed_ms'] for r in z)[int(.95*(len(z)-1))],3))
    summary=dict(mode=mode,start=start,stop=stop,code_sha256=model_digest,receipt_count=len(packets),families=families,correct_before=sum(r['correct_before'] for r in rows),correct_after=sum(r['correct_after'] for r in rows),gained=sum(not r['correct_before'] and r['correct_after'] for r in rows),lost=sum(r['correct_before'] and not r['correct_after'] for r in rows),changed=sum(r['changed'] for r in rows),new_false_positives=[r['index'] for r in rows if not r['correct_after'] and r['answer'] is not None and r['parent_answer'] is None],new_wrong_answers=[r['index'] for r in rows if not r['correct_after'] and r['answer'] is not None],peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (output/f'{filename}.summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    print('SUMMARY',json.dumps(summary,indent=2),flush=True)

if __name__=='__main__':
    A.A.verify_receipts=run
    sys.argv.append('--verify')
    A.A.main()
