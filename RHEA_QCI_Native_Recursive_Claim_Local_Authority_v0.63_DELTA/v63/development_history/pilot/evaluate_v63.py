"""Reexecute native decisions, preserve complete raw comparisons and native encrypted receipts."""
from pathlib import Path
import sys,os,json,hashlib,time,statistics,resource,contextlib,argparse
P=Path(__file__).resolve().parent
for d in ('v56','v61','v62'):sys.path.insert(0,str(P.parent/d))
import audit_v56 as A
from evaluate_v62 import check,data_for,sha
CODE=('claim_authority_v63.py','probe_v63.py','evaluate_v63.py')
def read(p):return json.loads(p.read_text())
def norm(r):return dict(answer=r.get('answer'),citation=r.get('citation'))
def main(args):
 from probe_v63 import configure,extend
 from probe_v61 import answer as parent_answer
 from probe_v62 import extend as old_extend
 from typed_structure_v62 import canonical,load_authenticated
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 ctx=configure()
 old=RHEACryptoMethod();old._root=(P.parent/'RHEA_v62_Receipt_Key.bin').read_bytes()
 model=load_authenticated(P.parent/'v62/model_v62.json',old);old.close()
 crypto=RHEACryptoMethod();key=P.parent/'RHEA_v63_Receipt_Key.bin'
 if key.exists():crypto._root=key.read_bytes()
 else:
  fd=os.open(key,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
  with os.fdopen(fd,'wb') as f:f.write(crypto._root)
 data=read(P/'controls_v63.json') if args.mode=='controls' else read(P/'prospective_v63.json') if args.mode=='fresh' else data_for(args.mode)
 hashes={n:sha(P/n) for n in CODE}
 if args.mode=='fresh':
  assert sha(P/'prospective_v63.json')==(P/'prospective_v63.sha256').read_text().strip()
  frozen=read(P/'freeze_v63.json')
  assert frozen['code_sha256']==hashes and frozen['model_id']==model['model_id'] and frozen['selected_method']==args.method
 folder=P/'runs_v63'/args.run;folder.mkdir(parents=True,exist_ok=False)
 archived={}
 mapping={'regression':'regression_final','development':'development_final','audit':'audit_final','legacy':'legacy_final','prospective':'prospective_final'}
 if args.mode in mapping:
  af=P.parent/'v62/runs_v62'/mapping[args.mode]/'records.json'
  archived={r['index']:r for r in read(af)}
 methods=['local','dependency'] if args.compare else [args.method]
 rows=[];packets=[];stop=min(args.stop or len(data),len(data))
 assert 0<=args.start<stop<=len(data)
 sink=open(os.devnull,'w')
 for i in range(args.start,stop):
  c=data[i];ss,q=c['sentences'],c['question'];prompt=c.get('prompt');valid=True
  if prompt:
   from semantic_investigation import core
   try:ss,q=core.split_prompt(prompt)
   except ValueError:valid=False
  t=time.perf_counter_ns()
  with contextlib.redirect_stdout(sink):
   _,prior,tr=parent_answer(ss,q,ctx,prompt=prompt)
   if valid:_,base62,z62=old_extend(ss,q,ctx,model,prior,tr)
   else:base62=prior;z62={'v62':dict(state='INVALID_PROMPT',hypotheses=[],ambiguities=[])}
  base_ms=(time.perf_counter_ns()-t)/1e6
  if archived:
   ar=archived[i]
   assert norm(prior)==norm(ar['parent']),('v61 parent drift',i,norm(prior),norm(ar['parent']))
   assert norm(base62)==norm(ar['methods']['typed']),('v62 parent drift',i,norm(base62),norm(ar['methods']['typed']))
  outputs={};diagnostics={};times={}
  for method in methods:
   t=time.perf_counter_ns()
   with contextlib.redirect_stdout(sink):
    if valid:out,d=extend(ss,q,ctx,model,prior,tr,base62,z62,method)
    else:out=base62;d=dict(state='INVALID_PROMPT',hypotheses=[],ambiguities=[],edges=[])
   times[method]=(time.perf_counter_ns()-t)/1e6
   if norm(out)!=norm(prior) and norm(out)!=norm(base62) and out.get('answer') is not None:
    assert out['answer'] in ss[out['citation']]
    trace=out['trace'][-1]
    assert trace['local_roots'] and trace['local_roots']==trace['parent_roots']
   outputs[method]=dict(**norm(out),correct=check(c,out))
   diagnostics[method]=d
  row=dict(index=i,id=c['id'],family=c.get('family','prospective'),positive=c.get('expected') is not None,expected=c.get('expected'),gold=c.get('gold'),parent=dict(**norm(prior),correct=check(c,prior)),v62=dict(**norm(base62),correct=check(c,base62)),methods=outputs,diagnostics=diagnostics,base_ms=base_ms,extra_ms=times,code_sha256=hashes,model_id=model['model_id'],source_hashes=[hashlib.sha256(x.encode()).hexdigest() for x in ss],question_hash=hashlib.sha256(q.encode()).hexdigest())
  blob=crypto.seal(canonical(row),context=f'v63/{args.run}/{i}',purpose='semantic-audit')
  assert crypto.open(blob,context=f'v63/{args.run}/{i}',purpose='semantic-audit')==canonical(row)
  rows.append(row);packets.append(blob.hex())
  if (i-args.start+1)%100==0:print('PROGRESS',args.run,i+1,'/',stop,file=sys.__stdout__,flush=True)
 sink.close();crypto.close()
 totals={}
 for name in ['parent','v62']+methods:
  get=lambda r:r[name] if name in ('parent','v62') else r['methods'][name]
  totals[name]=dict(correct=sum(get(r)['correct'] for r in rows),positive_correct=sum(r['positive'] and get(r)['correct'] for r in rows),unsupported=sum(not r['positive'] and get(r)['answer'] is not None for r in rows),wrong_positive=sum(r['positive'] and not get(r)['correct'] and get(r)['answer'] is not None for r in rows),new_correct=sum(not r['parent']['correct'] and get(r)['correct'] for r in rows),lost_correct=sum(r['parent']['correct'] and not get(r)['correct'] for r in rows),lost_vs_v62=sum(r['v62']['correct'] and not get(r)['correct'] for r in rows),new_wrong=[r['index'] for r in rows if norm(get(r))!=norm(r['parent']) and not get(r)['correct'] and get(r)['answer'] is not None])
 summary=dict(mode=args.mode,run=args.run,range=[args.start,stop],records=len(rows),positives=sum(r['positive'] for r in rows),negatives=sum(not r['positive'] for r in rows),methods=totals,code_sha256=hashes,model_id=model['model_id'],base_mean_ms=statistics.mean(r['base_ms'] for r in rows),extra_mean_ms={m:statistics.mean(r['extra_ms'][m] for r in rows) for m in methods},peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 (folder/'records.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
 (folder/'receipts.sealed.json').write_text(json.dumps(packets))
 (folder/'summary.json').write_text(json.dumps(summary,indent=2))
 print(json.dumps(summary,indent=2),file=sys.__stdout__,flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--mode',required=True);ap.add_argument('--run',required=True);ap.add_argument('--compare',action='store_true');ap.add_argument('--method',default='dependency',choices=('local','dependency'));ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int)
 args=ap.parse_args();A.A.verify_receipts=lambda:main(args);sys.argv.append('--verify')
 with open(os.devnull,'w') as sink:
  with contextlib.redirect_stdout(sink):A.A.main()
