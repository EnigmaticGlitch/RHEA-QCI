"""Executed comparisons; no training from evaluation labels.

Each invocation writes a new run directory. Prospective mode requires an exact
code/model freeze manifest and refuses previously used output directories.
"""
from pathlib import Path
import sys,os,json,hashlib,time,statistics,resource,contextlib,argparse
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'));sys.path.insert(0,str(P.parent/'v61'))
import audit_v56 as A
CODE=('typed_structure_v62.py','probe_v62.py','evaluate_v62.py')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(c,r):
    if c.get('accepted') is not None:
        acc=c['accepted']
        if not acc:return r.get('answer') is None
        return any(r.get('answer')==(a['answer'] if isinstance(a,dict) else a[0]) and r.get('citation')==(a['citation'] if isinstance(a,dict) else a[1]) for a in acc)
    gold=c.get('gold');gold=[gold] if isinstance(gold,int) else gold
    return r.get('answer')==c.get('expected') and (gold is None or r.get('citation') in gold)
def norm(r):return dict(answer=r.get('answer'),citation=r.get('citation'))
def data_for(mode):
    if mode=='regression':return [r['case'] for r in read(P.parent/'v56/replay_v56.json')]
    if mode=='development':return read(P/'development_v62.json')
    if mode=='audit':return read(P/'audit_controls_v62.json')
    if mode=='legacy':return read(P/'legacy_supplement_v62.json')
    if mode=='v61_development':return read(P.parent/'v61/development_v61.json')
    if mode=='exposed_holdout':return read(P.parent/'v60/holdout_v60.json')['cases']
    if mode=='prospective':return read(P/'prospective_v62.json')
    raise ValueError(mode)

def run(args):
    from probe_v62 import configure,extend
    from probe_v61 import answer as parent_answer
    from typed_structure_v62 import verify_model,canonical,compile_hypotheses,load_authenticated
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    crypto=RHEACryptoMethod();crypto._root=(P.parent/'RHEA_v62_Receipt_Key.bin').read_bytes()
    model=load_authenticated(P/'model_v62.json',crypto)
    hashes={n:sha(P/n) for n in CODE}
    if args.mode=='prospective':
        frozen=read(P/'freeze_v62.json')
        assert frozen['code_sha256']==hashes,'post-freeze source change'
        assert frozen['model_sha256']==sha(P/'model_v62.json'),'post-freeze model change'
        assert frozen['prospective_sha256']==sha(P/'prospective_v62.json'),'post-freeze data change'
        assert frozen['selected_method']=='typed'
    folder=P/'runs_v62'/args.run
    folder.mkdir(parents=True,exist_ok=False)
    data=data_for(args.mode);stop=min(args.stop or len(data),len(data))
    assert 0<=args.start<stop<=len(data)
    arch={}
    if args.mode=='regression':
        for f in sorted((P.parent/'v61/runs_v61').glob('regression_*.json')):
            if '.sealed.' in f.name or '.summary.' in f.name:continue
            for r in read(f):arch[r['index']]=r
        assert len(arch)==4518
    methods=['exact','untyped','typed','partial'] if args.compare else ['typed']
    ctx=configure()
    rows=[];sealed=[];lat=[]
    sink=open(os.devnull,'w')
    for i in range(args.start,stop):
        c=data[i];ss,q=c['sentences'],c['question'];prompt=c.get('prompt')
        if prompt:
            from semantic_investigation import core
            try:ss,q=core.split_prompt(prompt)
            except ValueError:pass
        start=time.perf_counter_ns()
        with contextlib.redirect_stdout(sink):_,prior,oldtrace=parent_answer(ss,q,ctx,prompt=prompt)
        parent_ms=(time.perf_counter_ns()-start)/1e6
        if arch:
            ar=arch[i]
            assert (prior.get('answer'),prior.get('citation'))==(ar['after_answer'],ar['after_citation']),('parent drift',i)
        outputs={};diagnostics={};timings={}
        for method in methods:
            t=time.perf_counter_ns()
            with contextlib.redirect_stdout(sink):_,out,tr=extend(ss,q,ctx,model,prior,oldtrace,method)
            timings[method]=(time.perf_counter_ns()-t)/1e6
            changed=norm(out)!=norm(prior)
            if changed:
                if out.get('answer') is None:
                    assert tr.get('output_review') and prior.get('answer') is not None
                    assert not out['trace'][-1]['local_roots'] and not out['trace'][-1]['parent_roots']
                else:
                    assert prior.get('answer') is None
                    assert out['answer'] in ss[out['citation']]
                    assert out['trace'][-1]['local_roots']==out['trace'][-1]['parent_roots'] and out['trace'][-1]['local_roots']
            outputs[method]=dict(**norm(out),correct=check(c,out),changed=changed)
            diagnostics[method]=dict(state=tr['v62']['state'],allowed=tr['allowed'],hypotheses=tr['v62']['hypotheses'],ambiguities=tr['v62']['ambiguities'])
        representation={}
        if args.mode in ('development','audit','prospective'):
            for method in methods:
                z=compile_hypotheses(ss,q,model,bounds=ctx[4].bounds,graph=ctx[4].graph,method=method)
                proposal=({'answer':z['hypotheses'][0]['value'],'citation':z['hypotheses'][0]['source']} if z['state']=='PROOF_CANDIDATE' else {'answer':None,'citation':None})
                representation[method]=dict(**proposal,state=z['state'],correct=check(c,proposal))
        row=dict(index=i,id=c['id'],family=c.get('family','prospective'),positive=c.get('expected') is not None,
            parent=dict(**norm(prior),correct=check(c,prior)),methods=outputs,diagnostics=diagnostics,
            source_hashes=[sha256str(s) for s in ss],question_hash=sha256str(q),model_id=model['model_id'],
            code_sha256=hashes,parent_ms=round(parent_ms,6),extra_ms={k:round(v,6) for k,v in timings.items()},representation=representation)
        blob=crypto.seal(canonical(row),context=f'v62/{args.run}/{i}',purpose='semantic-audit')
        assert crypto.open(blob,context=f'v62/{args.run}/{i}',purpose='semantic-audit')==canonical(row)
        rows.append(row);sealed.append(blob.hex());lat.append(parent_ms+timings['typed'])
        if (i-args.start+1)%250==0:print(f'PROGRESS {args.run} {i+1}/{stop}',file=sys.__stdout__,flush=True)
    sink.close();crypto.close()
    totals={}
    for name in ['parent']+methods:
        result=lambda r:r['parent'] if name=='parent' else r['methods'][name]
        totals[name]=dict(correct=sum(result(r)['correct'] for r in rows),positive_correct=sum(r['positive'] and result(r)['correct'] for r in rows),
          unsupported=sum(not r['positive'] and result(r)['answer'] is not None for r in rows),
          wrong_positive=sum(r['positive'] and not result(r)['correct'] and result(r)['answer'] is not None for r in rows),
          emitted=sum(result(r)['answer'] is not None for r in rows),
          new_correct=sum(not r['parent']['correct'] and result(r)['correct'] for r in rows),
          lost_correct=sum(r['parent']['correct'] and not result(r)['correct'] for r in rows),
          newly_wrong=[r['index'] for r in rows if norm(result(r))!=norm(r['parent']) and result(r)['answer'] is not None and not result(r)['correct']],
          output_vetoes=sum(norm(result(r))!=norm(r['parent']) and result(r)['answer'] is None for r in rows),
          representation_correct=sum(r.get('representation',{}).get(name,{}).get('correct',False) for r in rows) if name!='parent' else None)
    summary=dict(mode=args.mode,run=args.run,range=[args.start,stop],records=len(rows),positives=sum(r['positive'] for r in rows),
      negatives=sum(not r['positive'] for r in rows),methods=totals,code_sha256=hashes,model_id=model['model_id'],
      median_ms=statistics.median(lat),mean_ms=statistics.mean(lat),p95_ms=sorted(lat)[int(.95*(len(lat)-1))],
      parent_mean_ms=statistics.mean(r['parent_ms'] for r in rows),extra_mean_ms=statistics.mean(r['extra_ms']['typed'] for r in rows),
      peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (folder/'records.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
    (folder/'receipts.sealed.json').write_text(json.dumps(sealed))
    (folder/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2),file=sys.__stdout__,flush=True)

def sha256str(x):return hashlib.sha256(x.encode()).hexdigest()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--mode',required=True);ap.add_argument('--run',required=True);ap.add_argument('--compare',action='store_true');ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int)
    args=ap.parse_args();A.A.verify_receipts=lambda:run(args);sys.argv.append('--verify')
    with open(os.devnull,'w') as sink:
        with contextlib.redirect_stdout(sink):A.A.main()
