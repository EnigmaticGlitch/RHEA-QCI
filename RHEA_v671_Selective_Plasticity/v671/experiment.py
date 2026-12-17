"""Bounded supervised plasticity pilot; original v66 fit and answer authority."""
import os,sys,json,contextlib,tempfile,secrets,time,hashlib,resource
from pathlib import Path
P=Path(__file__).resolve().parent; R=P.parent
sys.path[:0]=[str(R/x) for x in ('v66','v65_1','v65','v64')]
import evaluate_v64 as E
sys.path[:0]=[str(R/x) for x in ("v58","v59","v60")]

def run():
 from compositional_induction_v66 import fit,verify_model
 from plasticity import consolidate
 from typed_structure_v62 import canonical
 from semantic_investigation import core
 from probe_v66 import answer
 from workspace_v651 import EpistemicWorkspace
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 ctx,old,parent,pc=E.setup()
 base=json.loads((R/'v66/model_v66.json').read_text()); assert verify_model(base)
 ck=RHEACryptoMethod(); ck._root=Path('/mnt/data/files/RHEA_v66_Model_Key.bin').read_bytes()
 assert ck.open((R/'v66/model_v66.sealed.bin').read_bytes(),context='v66/model/'+base['model_id'],purpose='semantic-model')==canonical(base); ck.close()
 def example(n,v,j):
  patient=f'pilot unit {j}'; dt=f'March {j+1}, 1984'; s=f'The {n} of the {patient} took place on {dt}.'; q=f'When was the {patient} {v}?'
  def span(t,x):return [t.index(x),t.index(x)+len(x)]
  return dict(id=f'pilot-{n}-{v}-{j}',source=s,question=q,source_roles={k:span(s,x) for k,x in [('predicate',n),('patient','the '+patient),('time',dt)]},question_roles={k:span(q,x) for k,x in [('predicate',v),('patient','the '+patient)]},expected=dt,asserted=True)
 pairs=[('velation','velated'),('norification','norified')]
 new=[example(n,v,j) for n,v in pairs for j in (1,2)]
 cases=[]
 for n,v in pairs:
  for j in range(5,13):
   e=example(n,v,j); cases.append(dict(id=e['id'],sentences=[e['source']],question=e['question'],expected=e['expected'],gold=0))
   cases.append(dict(id=e['id']+'-swap',sentences=[e['source']],question=e['question'].replace(v,'inspected'),expected=None,gold=None))
 # Old unknown negatives are retained; new supported predicates are distinct.
 ex=base['payload']['training_examples']; neg=base['payload']['negative_examples']
 # Freeze evaluation before fit; held-out cases are not training contrasts.
 frozen=hashlib.sha256(canonical(cases)).hexdigest()
 candidate=consolidate(ctx[3],base,new,core.gate); assert verify_model(candidate)
 full=fit(ctx[3],ex+new,neg,core.gate)
 assert candidate['payload']['rules']==full['payload']['rules']
 unchanged=sum(r in candidate['payload']['rules'] for r in base['payload']['rules'])
 assert unchanged>=1
 conflict=False
 try:consolidate(ctx[3],candidate,[example('velation','norified',3)],core.gate)
 except ValueError:conflict=True
 assert conflict
 key=secrets.token_bytes(32); crypto=RHEACryptoMethod();crypto._root=key
 packet=crypto.seal(canonical(candidate),context='v671/selective',purpose='semantic-model')
 crypto.close(); crypto=RHEACryptoMethod();crypto._root=key
 restored=json.loads(crypto.open(packet,context='v671/selective',purpose='semantic-model'));assert verify_model(restored)
 rows=[]
 cases+=json.loads((R/'v66/heldout_v66.json').read_text())+json.loads((R/'v66/negatives_v66.json').read_text())+json.loads((R/'v66/unseen_v66.json').read_text())
 with tempfile.TemporaryDirectory() as tmp:
  for i,c in enumerate(cases):
   row={'id':c['id'],'expected':c['expected']}
   for label,m in [('base',base),('plastic',restored)]:
    with EpistemicWorkspace(Path(tmp)/f'{i}-{label}.db',secrets.token_bytes(32),c['id']) as ws:
     t=time.perf_counter_ns(); out,d=answer(c['sentences'],c['question'],ctx,old,parent,ws,composition_model=m); ms=(time.perf_counter_ns()-t)/1e6
    row[label]=dict(answer=out.get('answer'),citation=out.get('citation'),correct=bool(E.check(c,out)),ms=ms)
   rows.append(row)
 summary=dict(unchanged_frames=unchanged,full_refit_rule_equivalence=True,new_cases=32,base_new=sum(r['base']['correct'] for r in rows[:32]),plastic_new=sum(r['plastic']['correct'] for r in rows[:32]),old_cases=len(rows)-32,old_changes=sum((r['base']['answer'],r['base']['citation'])!=(r['plastic']['answer'],r['plastic']['citation']) for r in rows[32:]),conflict_rejected=conflict,authenticated_reload=True,freeze_sha256=frozen,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 result=dict(summary=summary,rows=rows)
 (P/'results.json').write_text(json.dumps(result,indent=2)); (P/'model.sealed.bin').write_bytes(packet)
 (P/'audit.sealed.bin').write_bytes(crypto.seal(canonical(result),context='v671/selective/audit',purpose='semantic-audit'))
 fd=os.open('/mnt/data/RHEA_v671_Key.bin',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.write(fd,key);os.close(fd)
 crypto.close();pc.close();print(summary,file=sys.__stdout__)
E.A.A.verify_receipts=run
sys.argv.append('--verify')
with open(os.devnull,'w') as sink,contextlib.redirect_stdout(sink): E.A.A.main()
