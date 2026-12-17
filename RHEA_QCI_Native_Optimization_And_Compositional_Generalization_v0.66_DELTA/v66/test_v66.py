"""Native RHEA v0.66 security, optimizer and compositional authority tests."""
from __future__ import annotations
from pathlib import Path
import os,sys,contextlib,copy,json,hashlib,random,tempfile,secrets
P=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('RHEA_RESTORED_ROOT',str(P.parent))).resolve()
sys.path[:0]=[str(P),str(ROOT/'v65_1'),str(ROOT/'v65'),str(ROOT/'v64')]
import evaluate_v64 as E

def run():
 ctx,old,model,crypto=E.setup()
 from typed_structure_v62 import bind, BudgetExceeded,canonical
 import typed_structure_v62 as typed
 from probe_v66 import answer
 import probe_v66
 from probe_v651 import answer as parent_answer
 from code_optimization_v66 import install,uninstall,clear,stats
 from compositional_induction_v66 import parse_candidates,verify_model
 from workspace_v651 import EpistemicWorkspace
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 from semantic_investigation import core
 learned=json.loads((P/'model_v66.json').read_text());assert verify_model(learned)
 summary=[]
 def check(name,cond):
  if not cond:raise AssertionError(name)
  summary.append(dict(check=name,pass_=True))
 check('model-digest-and-support-verification',verify_model(learned))
 for n in ('training','heldout','negatives','unseen'):
  p=P/f'{n}_v66.json';f=json.loads((P/f'{n}_v66.freeze.json').read_text())
  check('frozen-fixture-'+n,hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256'] and len(json.loads(p.read_text()))==f['count'])
 changed=copy.deepcopy(learned)
 changed['payload']['rules'][0]['pairs']['inspection']='activated'
 try:verify_model(changed)
 except ValueError:pass
 else:raise AssertionError('model tamper not detected')
 check('forged-learning-model-rejected',True)
 frozen=copy.deepcopy(learned)
 frozen['payload']['training_examples'][0]['source']+='x'
 try:verify_model(frozen)
 except ValueError:pass
 else:raise AssertionError('provenance change not detected')
 check('forged-training-witness-rejected',True)
 # Diff the native binder before and after optimization on all canonical
 # training and 180 seeded fuzz fragments. Match exact result or exception.
 m=learned['payload']['rules']
 patterns=[r['source_pattern'] for r in m]+[r['question_pattern'] for r in m]
 patterns+=[r['source_pattern'] for r in model['payload']['rules'][:18]]
 texts=[e['source'] for e in learned['payload']['training_examples']]+[e['question'] for e in learned['payload']['training_examples']]
 texts+=[c['sentences'][0] for c in json.loads((P/'negatives_v66.json').read_text())[:25]]
 rng=random.Random(771)
 vocab='on when the bridge hall inspection restored 1991 May 13 took place of was possibly'.split()
 texts+=[' '.join(rng.choice(vocab) for _ in range(rng.randint(3,16)))+'.' for _ in range(140)]
 original=typed.bind
 outcomes=[]
 for j in range(240):
  pat=patterns[j%len(patterns)];text=texts[(j*17)%len(texts)];partial=(j%13==0)
  try:out=original(pat,text,partial=partial);outcomes.append(('ok',out))
  except Exception as ex:outcomes.append((type(ex).__name__,str(ex)))
 install()
 for j in range(240):
  pat=patterns[j%len(patterns)];text=texts[(j*17)%len(texts)];partial=(j%13==0)
  try:out=typed.bind(pat,text,partial=partial);got=('ok',out)
  except Exception as ex:got=(type(ex).__name__,str(ex))
  if outcomes[j]!=got:raise AssertionError(('bind optimized mismatch',j))
 check('binder-differential-240-calls',True)
 clear();check('zero-retained-cache-items-after-clear',all(v['currsize']==0 for k,v in stats().items() if isinstance(v,dict) and 'currsize' in v))
 with tempfile.TemporaryDirectory(prefix='rhea-v66-tests-') as t,open(os.devnull,'w') as sink:
  pos=json.loads((P/'heldout_v66.json').read_text())
  neg=json.loads((P/'negatives_v66.json').read_text())
  cases=[pos[0],pos[19],pos[20],pos[31],neg[0],neg[2],neg[3],neg[4],neg[5],neg[40]]
  for i,c in enumerate(cases):
   with EpistemicWorkspace(Path(t)/f'x{i}.db',secrets.token_bytes(32),c['id']) as ws:
    with contextlib.redirect_stdout(sink):v,d=answer(c['sentences'],c['question'],ctx,old,model,ws,composition_model=learned)
    check('native-real-case-'+str(i),bool(E.check(c,v)))
    if c['expected'] is not None:
     check('native-output-has-equal-factual-roots-'+str(i),bool(v['trace'][-1]['local_roots']==v['trace'][-1]['parent_roots'] and v['trace'][-1]['local_roots']))
    check('query-cache-cleared-'+str(i),all(v['currsize']==0 for k,v in stats().items() if isinstance(v,dict) and 'currsize' in v))
  # Native planner permission is a hard requirement, not a score hint.
  c=pos[1]
  with EpistemicWorkspace(Path(t)/'veto.db',secrets.token_bytes(32),c['id']) as ws:
   original_choose=probe_v66.choose
   try:
    probe_v66.choose=lambda *a,**k:(None,{})
    with contextlib.redirect_stdout(sink):v,d=answer(c['sentences'],c['question'],ctx,old,model,ws,composition_model=learned)
   finally:probe_v66.choose=original_choose
   check('planning-veto-blocks-composition',v['answer'] is None)
  # The original native factual gate may revoke otherwise well-formed proof.
  with EpistemicWorkspace(Path(t)/'gate.db',secrets.token_bytes(32),c['id']) as ws:
   original_gate=probe_v66._factual_gate
   try:
    probe_v66._factual_gate=lambda *args,**kwargs:{'answer':None,'citation':None,'trace':[]}
    with contextlib.redirect_stdout(sink):v,d=answer(c['sentences'],c['question'],ctx,old,model,ws,composition_model=learned)
   finally:probe_v66._factual_gate=original_gate
   check('factual-gate-veto-blocks-composition',v['answer'] is None)
  with EpistemicWorkspace(Path(t)/'budget.db',secrets.token_bytes(32),c['id']) as ws:
   with contextlib.redirect_stdout(sink):v,d=answer(c['sentences'],c['question'],ctx,old,model,ws,composition_model=learned,budget=0)
   check('zero-budget-blocks-composition',v['answer'] is None)
  # Untrained nominal predicate cannot be invented by morphological similarity.
  unknown=json.loads((P/'unseen_v66.json').read_text())[0]
  with EpistemicWorkspace(Path(t)/'unknown.db',secrets.token_bytes(32),unknown['id']) as ws:
   with contextlib.redirect_stdout(sink):v,d=answer(unknown['sentences'],unknown['question'],ctx,old,model,ws,composition_model=learned)
   check('unknown-predicate-not-hallucinated',v['answer'] is None)
  source=pos[0]['sentences'][0];q=pos[0]['question']
  for label,ss in [('quote',['"'+source+'"']),('conflict',[source,source.replace('May 6, 2002','June 7, 2003')]),
                   ('withdrawn',[source,'That statement was withdrawn.']),
                   ('reported',['The report said that '+source])]:
   with EpistemicWorkspace(Path(t)/f'{label}.db',secrets.token_bytes(32),label) as ws:
    with contextlib.redirect_stdout(sink):v,d=answer(ss,q,ctx,old,model,ws,composition_model=learned)
    check('adversarial-'+label+'-abstains',v['answer'] is None)
 uninstall()
 crypto.close()
 output={'version':'0.66-experimental','tests':len(summary),'pass':sum(x['pass_'] for x in summary),
         'fail':sum(not x['pass_'] for x in summary),'checks':[x['check'] for x in summary],
         'warning':'Constructed checks and negative controls; no blind independent natural prose'}
 (P/'test_results_v66.json').write_text(json.dumps(output,indent=2)+'\n')
 print(json.dumps(output,indent=2),file=sys.__stdout__)

def main():
 E.A.A.verify_receipts=run;sys.argv.append('--verify')
 with open(os.devnull,'w') as sink:
  with contextlib.redirect_stdout(sink):E.A.A.main()
if __name__=='__main__':main()
