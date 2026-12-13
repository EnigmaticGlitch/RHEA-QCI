"""Bounded v0.59 audit with encrypted per-decision receipts; no parent writes."""
from __future__ import annotations
import collections,hashlib,json,os,pathlib,resource,statistics,sys,time
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v58'))
sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
from probe_v58 import configure
from probe_v59 import answer
from native_meaning_graph_v58 import sha


def get_cases():
    mode=sys.argv[sys.argv.index('--mode')+1]
    if mode=='regression':
        old=A.read('replay_v56.json');return mode,[dict(index=i,case=r['case'],previous=r['selected']) for i,r in enumerate(old)]
    if mode=='new_holdout':
        freeze=json.loads((P.parent/'v58/natural_freeze_v59.json').read_text());file=P.parent/'v58/natural_holdout_v59.json'
        assert hashlib.sha256(file.read_bytes()).hexdigest()==freeze['cases_sha256']
        x=json.loads(file.read_text())['cases'];return mode,[dict(index=i,case=x,previous=None) for i,x in enumerate(x)]
    if mode=='dev_old_natural':
        x=json.loads((P.parent/'v58/natural_holdout_v58.json').read_text())['cases'];return mode,[dict(index=i,case=x,previous=None) for i,x in enumerate(x)]
    if mode=='controlled':
        x=json.loads((P/'controlled_v59.json').read_text());return mode,[dict(index=i,case=x,previous=None) for i,x in enumerate(x)]
    if mode=='exhausted':
        x=A.read('fresh_v56.json');return mode,[dict(index=i,case={**c,'family':'exhausted-fresh-human'},previous=None) for i,c in enumerate(x)]
    raise ValueError(mode)


def scoring(c,r):
    accepted=c.get('accepted')
    if accepted is not None:return [r['answer'],r['citation']] in accepted if accepted else r['answer'] is None
    return r['answer']==c.get('expected') and (c.get('gold') is None or r['citation'] in c['gold'])


def main():
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from segmented_substrate import canonical
    mode,cs=get_cases()
    start=int(sys.argv[sys.argv.index('--start')+1]) if '--start' in sys.argv else 0
    stop=int(sys.argv[sys.argv.index('--stop')+1]) if '--stop' in sys.argv else len(cs)
    assert 0<=start<stop<=len(cs)
    output=P/'runs_v59';output.mkdir(exist_ok=True)
    ctx=configure()
    key=P.parent/'RHEA_v59_Receipt_Key.bin'
    crypto=RHEACryptoMethod()
    if key.exists():
        assert key.stat().st_size==32;crypto._root=key.read_bytes()
    else:
        fd=os.open(key,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        with os.fdopen(fd,'wb') as f:f.write(crypto._root)
    codehash=hashlib.sha256((P/'compositional_span_v59.py').read_bytes()).hexdigest()
    adapterhash=hashlib.sha256((P/'probe_v59.py').read_bytes()).hexdigest()
    v58hash=hashlib.sha256((P.parent/'v58/native_meaning_graph_v58.py').read_bytes()).hexdigest()
    v58known={}
    if mode=='regression':
        for a,b in ((0,1000),(1000,2200),(2200,3400),(3400,4518)):
            prevpath=P.parent/f'v58/runs_v58/regression_{a:04d}_{b:04d}.json'
            for r in json.loads(prevpath.read_text()):v58known[r['index']]=r
        assert len(v58known)==4518
    rows=[];packets=[]
    for obj in cs[start:stop]:
        i=obj['index'];c=obj['case']
        ss,q=c['sentences'],c['question']
        prompt=c.get('prompt')
        if prompt:
            from semantic_investigation import core
            try:ss,q=core.split_prompt(prompt)
            except ValueError:pass
        t0=time.perf_counter_ns()
        base,selected,r58,r59,tr=answer(ss,q,ctx,prompt=prompt)
        ms=(time.perf_counter_ns()-t0)/1e6
        if obj['previous'] is not None:
            pr=obj['previous'];assert (selected['answer'],selected['citation'])==(pr['answer'],pr['citation']),(i,'prior-replay-drift')
        if mode=='regression':
            old=v58known[i]
            assert (r58['answer'],r58['citation'])==(old['answer'],old['citation']),(i,'v58-parent-drift',r58['answer'],old['answer'])
        before=scoring(c,r58);after=scoring(c,r59)
        changed=(r58['answer'],r58['citation'])!=(r59['answer'],r59['citation'])
        trace=r59.get('trace',[])
        authority=bool(trace and trace[-1].get('local_roots') and trace[-1].get('local_roots')==trace[-1].get('parent_roots')) if r59['answer'] is not None else None
        row=dict(index=i,id=c['id'],family=c.get('origin',c.get('family',mode)),question_sha256=hashlib.sha256(q.encode()).hexdigest(),source_sha256=[hashlib.sha256(s.encode()).hexdigest() for s in ss],
          parent_answer=r58['answer'],parent_citation=r58['citation'],answer=r59['answer'],citation=r59['citation'],correct_before=before,correct_after=after,changed=changed,
          graph_state=tr['v59']['state'],typed_before=tr['v58']['typed_before'],typed_after=tr['v58']['typed_after'],native_authority=authority,
          number_proposals=len(tr['v59'].get('proposals',[])),elapsed_ms=round(ms,4),code_sha256=codehash,adapter_sha256=adapterhash,v58_sha256=v58hash)
        if row['answer'] is not None:
            assert authority,('PMR-authority-not-matched',i)
            assert row['citation'] is not None and 0<=row['citation']<len(ss)
            if changed:assert row['answer'] in ss[row['citation']],('source-unanchored',i)
        b=canonical(row)
        z=crypto.seal(b,context=f'v59/{mode}/{i}',purpose='semantic-audit')
        assert crypto.open(z,context=f'v59/{mode}/{i}',purpose='semantic-audit')==b
        rows.append(row);packets.append(z.hex())
        if len(rows)%250==0:print('v59',mode,start,stop,'rows',len(rows),flush=True)
    crypto.close()
    stem=f'{mode}_{start:04d}_{stop:04d}'
    (output/f'{stem}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2,allow_nan=False))
    (output/f'{stem}.sealed.json').write_text(json.dumps(packets,allow_nan=False))
    fams={}
    for f in sorted({x['family'] for x in rows}):
        group=[x for x in rows if x['family']==f]
        fams[f]=dict(total=len(group),before=sum(x['correct_before'] for x in group),after=sum(x['correct_after'] for x in group),gained=sum(not x['correct_before'] and x['correct_after'] for x in group),lost=sum(x['correct_before'] and not x['correct_after'] for x in group),new_unsupported=sum(x['parent_answer'] is None and x['answer'] is not None and not x['correct_after'] for x in group),mean_ms=statistics.mean(x['elapsed_ms'] for x in group))
    summary=dict(mode=mode,start=start,stop=stop,code_sha256=codehash,adapter_sha256=adapterhash,v58_sha256=v58hash,receipt_count=len(packets),families=fams,
       before=sum(x['correct_before'] for x in rows),after=sum(x['correct_after'] for x in rows),gained=sum(not x['correct_before'] and x['correct_after'] for x in rows),lost=sum(x['correct_before'] and not x['correct_after'] for x in rows),changed=sum(x['changed'] for x in rows),
       new_unsupported=[x['index'] for x in rows if x['parent_answer'] is None and x['answer'] is not None and not x['correct_after']],new_wrong_outputs=[x['index'] for x in rows if x['changed'] and not x['correct_after'] and x['answer'] is not None],peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,mean_ms=round(statistics.mean(x['elapsed_ms'] for x in rows),4),p95_ms=round(sorted(x['elapsed_ms'] for x in rows)[int(.95*(len(rows)-1))],4))
    (output/f'{stem}.summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    print('SUMMARY',json.dumps(summary,indent=2),flush=True)

if __name__=='__main__':
    A.A.verify_receipts=main
    sys.argv.append('--verify')
    A.A.main()
