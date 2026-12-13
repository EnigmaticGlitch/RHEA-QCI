"""RHEA-QCI v60 audit: no parent writes; fixed sealed results per batch.

The frozen v60 holdout is read only by '--mode frozen_holdout', which must be
run after code selection and inherited regression approval.
"""
from __future__ import annotations
import hashlib,json,os,pathlib,resource,statistics,sys,time
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from probe_v60 import answer,configure
import audit_v56 as A
from referent_proposition_v60 import IdentityLattice

def cases_for(mode):
    if mode=='regression':
        old=A.read('replay_v56.json')
        return [dict(index=i,case=r['case'],prior=r['selected']) for i,r in enumerate(old)]
    if mode=='controlled':
        cs=json.loads((P/'controlled_v60.json').read_text())
    elif mode=='exposed_natural':
        cs=json.loads((P.parent/'v58/natural_holdout_v59.json').read_text())['cases']
    elif mode=='frozen_holdout':
        freeze=json.loads((P/'holdout_freeze_v60.json').read_text())
        file=P/'holdout_v60.json'
        assert hashlib.sha256(file.read_bytes()).hexdigest()==freeze['sha256']
        cs=json.loads(file.read_text())['cases']
    else:raise ValueError(mode)
    return [dict(index=i,case=e,prior=None) for i,e in enumerate(cs)]

def scoring(c,r):
    acc=c.get('accepted')
    if acc is not None:return [r['answer'],r['citation']] in acc if acc else r['answer'] is None
    return r['answer']==c.get('expected') and (c.get('gold') is None or r['citation'] in c['gold'])

def main():
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from segmented_substrate import canonical
    mode=sys.argv[sys.argv.index('--mode')+1]
    cs=cases_for(mode)
    start=int(sys.argv[sys.argv.index('--start')+1]) if '--start' in sys.argv else 0
    stop=int(sys.argv[sys.argv.index('--stop')+1]) if '--stop' in sys.argv else len(cs)
    assert 0<=start<stop<=len(cs)
    codehash=hashlib.sha256((P/'referent_proposition_v60.py').read_bytes()).hexdigest()
    adapterhash=hashlib.sha256((P/'probe_v60.py').read_bytes()).hexdigest()
    parenthash=hashlib.sha256((P.parent/'v59/compositional_span_v59.py').read_bytes()).hexdigest()
    prev={}
    if mode=='regression':
        for a,b in [(0,1000),(1000,2200),(2200,2800),(2800,3400),(3400,4518)]:
            pp=P.parent/f'v59/runs_v59/regression_{a:04d}_{b:04d}.json'
            for x in json.loads(pp.read_text()):prev[x['index']]=x
        assert len(prev)==4518
    key=P.parent/'RHEA_v60_Receipt_Key.bin';crypto=RHEACryptoMethod()
    if not key.exists():
        fd=os.open(str(key),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        with os.fdopen(fd,'wb') as f:f.write(crypto._root)
    else:crypto._root=key.read_bytes()
    assert key.stat().st_size==32
    ctx=configure();output=P/'runs_v60';output.mkdir(exist_ok=True)
    rows=[];receipts=[]
    for iobj in cs[start:stop]:
        i=iobj['index'];c=iobj['case'];ss,q=c['sentences'],c['question'];prompt=c.get('prompt')
        if prompt:
            from semantic_investigation import core
            try:ss,q=core.split_prompt(prompt)
            except ValueError:pass
        t0=time.perf_counter_ns()
        base,selected,r58,r59,r60,tr=answer(ss,q,ctx,prompt=prompt)
        ms=(time.perf_counter_ns()-t0)/1e6
        if mode=='regression':
            x=prev[i]
            assert (r59['answer'],r59['citation'])==(x['answer'],x['citation']),(i,'v59-replay-drift',x['answer'],r59['answer'])
            v56=iobj['prior']
            assert (selected['answer'],selected['citation'])==(v56['answer'],v56['citation']),(i,'v56-drift')
        bef,after=scoring(c,r59),scoring(c,r60)
        changed=(r59['answer'],r59['citation'])!=(r60['answer'],r60['citation'])
        trace=r60.get('trace',[])
        rootmatch=bool(trace and trace[-1].get('local_roots') and trace[-1].get('local_roots')==trace[-1].get('parent_roots')) if r60['answer'] is not None else None
        row=dict(index=i,id=c['id'],family=c.get('origin',c.get('family',mode)),question_sha256=hashlib.sha256(q.encode()).hexdigest(),source_sha256=[hashlib.sha256(s.encode()).hexdigest() for s in ss],
                 prior_answer=r59['answer'],prior_citation=r59['citation'],answer=r60['answer'],citation=r60['citation'],correct_before=bef,correct_after=after,changed=changed,
                 state=tr['v60']['state'],proof_candidates=len(tr['v60'].get('candidates',[])),identity_edges=len(tr['v60'].get('aliases',[])),native_authority=rootmatch,
                 code_sha256=codehash,adapter_sha256=adapterhash,parent_sha256=parenthash,elapsed_ms=round(ms,4))
        if r60['answer'] is not None:
            assert rootmatch,('no-authority-root',i)
            assert 0<=r60['citation']<len(ss)
            if changed:assert r60['answer'] in ss[r60['citation']],('value-not-source-substring',i)
        raw=canonical(row)
        sealed=crypto.seal(raw,context=f'v60/{mode}/{i}',purpose='semantic-audit')
        assert crypto.open(sealed,context=f'v60/{mode}/{i}',purpose='semantic-audit')==raw
        rows.append(row);receipts.append(sealed.hex())
        if len(rows)%250==0:print('PROGRESS',mode,start,stop,len(rows),flush=True)
    crypto.close()
    stem=f'{mode}_{start:04d}_{stop:04d}'
    (output/(stem+'.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2,allow_nan=False))
    (output/(stem+'.sealed.json')).write_text(json.dumps(receipts,ensure_ascii=False,allow_nan=False))
    times=[r['elapsed_ms'] for r in rows]
    fam={}
    for f in sorted({r['family'] for r in rows}):
        rr=[r for r in rows if r['family']==f]
        fam[f]=dict(total=len(rr),correct_before=sum(x['correct_before'] for x in rr),correct_after=sum(x['correct_after'] for x in rr),gained=sum(not x['correct_before'] and x['correct_after'] for x in rr),lost=sum(x['correct_before'] and not x['correct_after'] for x in rr))
    summary=dict(mode=mode,start=start,stop=stop,code_sha256=codehash,adapter_sha256=adapterhash,parent_sha256=parenthash,receipts=len(receipts),total=len(rows),correct_before=sum(x['correct_before'] for x in rows),correct_after=sum(x['correct_after'] for x in rows),
                 gained=sum(not x['correct_before'] and x['correct_after'] for x in rows),lost=sum(x['correct_before'] and not x['correct_after'] for x in rows),changed=sum(x['changed'] for x in rows),
                 new_unsupported=[r['index'] for r in rows if r['prior_answer'] is None and r['answer'] is not None and not r['correct_after']],
                 new_wrong_outputs=[r['index'] for r in rows if r['changed'] and r['answer'] is not None and not r['correct_after']],
                 mean_ms=round(statistics.mean(times),4),median_ms=round(statistics.median(times),4),p95_ms=round(sorted(times)[int(.95*(len(times)-1))],4),peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,families=fam)
    (output/(stem+'.summary.json')).write_text(json.dumps(summary,indent=2,allow_nan=False))
    print('SUMMARY',json.dumps({k:v for k,v in summary.items() if k!='families'},indent=2),flush=True)

if __name__=='__main__':
    A.A.verify_receipts=main
    sys.argv.append('--verify')
    A.A.main()
