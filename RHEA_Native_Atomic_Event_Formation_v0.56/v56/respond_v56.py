"""Actual native RHEA answer API / deterministic CLI; never generates facts.
Feed the strict Context:/Question: prompt through stdin.
"""
import sys, json, contextlib
import audit_v56 as A

def run():
 from atomic_event_formation import answer_prompt
 N,M,modes,root=A.setup()
 manifest=A.read('selected_manifest_v56.json')
 for n,h in manifest['hashes'].items():assert A.sha(A.P/n)==h,n
 mode=manifest['mode'];m=modes[mode]
 model=A.read('variant_rulebooks_v56.json')[mode]['rules']
 m.BOOK=tuple(m.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model)
 prompt=sys.stdin.read()
 result=answer_prompt(root,m,prompt,False)
 if '--text' in sys.argv:
  if result['answer'] is None:out='Abstained: '+result['reason']
  else:
   ss,q=N.core.split_prompt(prompt);i=result['citation']
   out=f"Answer: {result['answer']}\nCitation (record {i+1}): {ss[i]}"
 else:out=json.dumps(result,indent=2,ensure_ascii=False)
 print(out,file=sys.__stdout__)

if __name__=='__main__':
 A.A.verify_receipts=run
 sys.argv.append('--verify')
 with contextlib.redirect_stdout(sys.stderr):A.A.main()
