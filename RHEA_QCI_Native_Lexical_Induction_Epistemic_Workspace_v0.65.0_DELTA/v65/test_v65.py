"""Executable bounded v0.65 development checks on the recovered v0.64.1 runtime."""
from __future__ import annotations
from pathlib import Path
import contextlib, json, os, secrets, sqlite3, sys, tempfile, time
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'v64'))
sys.path.insert(0,str(ROOT/'v65'))
import evaluate_v64 as E


def test():
 from epistemic_workspace_v65 import EpistemicWorkspace,IntegrityError
 from probe_v65 import answer
 ctx,old,model,crypto=E.setup()
 t0=time.perf_counter()
 results=[]
 def verify(label, cond, value=None):
  results.append(dict(test=label,pass_=bool(cond),detail=value))
  if not cond:raise AssertionError(label + ': '+str(value))
 src='The amber bridge was inspected February 4, 1962.'
 definition='For this record, "checked" means "inspected".'
 q='When was the amber bridge checked?'
 with tempfile.TemporaryDirectory(prefix='rhea_v65_test_') as d:
  path=Path(d)/'epistemic.sqlite';key=secrets.token_bytes(32)
  with EpistemicWorkspace(path,key,'document-01') as ws:
   _,parent,_=E.setup if False else __import__('probe_v64').answer([src,definition],q,ctx,old,model)
   verify('original native v64 lacks this exact taught synonym',parent['answer'] is None)
   result,state=answer([src,definition],q,ctx,old,model,ws)
   verify('native learned answer with original question',result['answer']=='February 4, 1962',state['action'])
   verify('original source citation preserved',result['citation']==0)
   verify('explicit definition dependency anchored',result.get('anchors')==[1])
   verify('planner and factual authority roots distinct',state['planner_roots']!=state['factual_roots'])
   verify('native source-backed meaning recorded',ws.current('checked')['canonical']=='inspected')
   verify('encrypted definition not plaintext at rest',b'"checked" means' not in path.read_bytes())
   prior_count=ws.events_count()
   result2,state2=answer([src],q,ctx,old,model,ws)
   verify('cross-turn reuse without repeated definition',result2['answer']=='February 4, 1962',state2['action'])
   verify('no duplicate learned BIND event',sum(e['kind']=='BIND' for e in ws._events)==1)
  with EpistemicWorkspace(path,key,'document-01') as reopened:
   again,state3=answer([src],q,ctx,old,model,reopened)
   verify('cross-session encrypted workspace reopens and reuses',again['answer']=='February 4, 1962')
   verify('receipt chain authenticated after reopen',reopened.verify()['count']>=prior_count)
   swap,_=answer([src],'When was the river hall checked?',ctx,old,model,reopened)
   verify('unrelated patient denied',swap['answer'] is None)
   absent,_=answer(['The sapphire tower was inspected March 5, 1973.'],
                   'When was the sapphire tower checked?',ctx,old,model,reopened)
   verify('no transfer to new fact source in same scope',absent['answer'] is None)
   bad,_=answer([src], 'When was the amber bridge allegedly checked?',ctx,old,model,reopened)
   verify('reported uncertainty cannot be normalized away',bad['answer'] is None)
   revoked='For this record, the definition of "checked" is withdrawn.'
   lost,st=answer([src,revoked],q,ctx,old,model,reopened)
   verify('explicit revision revokes learned binding',lost['answer'] is None and reopened.current('checked') is None)
   verify('revocation executes native PMR action',any(a['action']=='REVOKE' for a in st['induction']['actions']))
   lost2,_=answer([src],q,ctx,old,model,reopened)
   verify('revoked binding remains absent on later turn',lost2['answer'] is None)
   replayed,_=answer([src,definition],q,ctx,old,model,reopened)
   verify('withdrawn exact definition cannot reauthorize by replay',replayed['answer'] is None and reopened.current('checked') is None)
  try:EpistemicWorkspace(path,secrets.token_bytes(32),'document-01')
  except IntegrityError:passed=True
  else:passed=False
  verify('wrong independent workspace secret rejected',passed)
  try:EpistemicWorkspace(path,key,'different-document')
  except IntegrityError:passed=True
  else:passed=False
  verify('scope cannot inherit another scope meaning',passed)
  db=sqlite3.connect(path)
  oldbyte=db.execute('SELECT ciphertext FROM events WHERE seq=1').fetchone()[0]
  altered=bytearray(oldbyte);altered[-2]^=1
  db.execute('UPDATE events SET ciphertext=? WHERE seq=1',(bytes(altered),));db.commit();db.close()
  try:EpistemicWorkspace(path,key,'document-01')
  except IntegrityError:passed=True
  else:passed=False
  verify('ciphertext tamper rejected before use',passed)
  # Independent scope for adversarial alternative meanings, no carryover.
  with EpistemicWorkspace(Path(d)/'negative.sqlite',secrets.token_bytes(32),'doc-02') as badws:
   conflicting='For this record, "checked" means "measured".'
   r,st=answer([src,definition,conflicting],q,ctx,old,model,badws)
   verify('conflicting same-record definitions never authorize a claim',r['answer'] is None and bool(st['induction']['conflicts']))
   verify('ambiguous hypothesis not admitted',badws.current('checked') is None)
   verify('native conflict persisted as encrypted event',bool(badws.conflicted_aliases()))
   reintroduced,_=answer([src,definition],q,ctx,old,model,badws)
   verify('prior conflicting semantic evidence blocks later unilateral replay',reintroduced['answer'] is None)
   r,_=answer([src,'For this record, "checked" may mean "inspected".'],q,ctx,old,model,badws)
   verify('non-asserted modal teaching withheld',r['answer'] is None and badws.current('checked') is None)
   r,_=answer([src,'For this record, "checked" does not mean "inspected".'],q,ctx,old,model,badws)
   verify('negated definition never becomes affirmative',r['answer'] is None)
   direct,_=answer([src],'When was the amber bridge inspected?',ctx,old,model,badws)
   verify('existing native v64 answer retained exactly',direct['answer']=='February 4, 1962' and direct['citation']==0)
   missing,_=answer([definition],q,ctx,old,model,badws)
   verify('meaning without original factual evidence abstains',missing['answer'] is None)
  # Conflict introduced in a later turn must remain visible after a reopen.
  cross_key=secrets.token_bytes(32);cross_path=Path(d)/'cross-conflict.sqlite'
  with EpistemicWorkspace(cross_path,cross_key,'doc-cross') as cross:
   first,_=answer([src,definition],q,ctx,old,model,cross)
   verify('cross-turn conflict prerequisite learns original',first['answer']=='February 4, 1962')
   opposing='For this record, "checked" means "measured".'
   disputed,_=answer([src,opposing],q,ctx,old,model,cross)
   verify('cross-turn contrary definition blocks old mapping',disputed['answer'] is None and 'checked' in cross.conflicted_aliases())
  with EpistemicWorkspace(cross_path,cross_key,'doc-cross') as cross:
   replayed,_=answer([src],q,ctx,old,model,cross)
   verify('cross-session conflict still prevents answer',replayed['answer'] is None)
 crypto.close()
 summary=dict(version='0.65.0-preliminary',scope='constructed local development, parent v0.64.1 native runtime',
              checks=len(results),passed=sum(r['pass_'] for r in results),failures=[r for r in results if not r['pass_']],
              elapsed_s=round(time.perf_counter()-t0,3),results=results)
 (ROOT/'v65'/'reproduction_test_results_v65.json').write_text(json.dumps(summary,indent=2))
 print(json.dumps({k:v for k,v in summary.items() if k!='results'},indent=2),file=sys.__stdout__,flush=True)

if __name__=='__main__':
 E.A.A.verify_receipts=test
 sys.argv.append('--verify')
 with open(os.devnull,'w') as sink:
  with contextlib.redirect_stdout(sink):E.A.A.main()
