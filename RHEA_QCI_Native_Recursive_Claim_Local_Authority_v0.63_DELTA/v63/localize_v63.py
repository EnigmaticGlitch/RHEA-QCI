"""Post-freeze shadow diagnostic on all missed source-based positives; no admission."""
from pathlib import Path
import os,sys,json,contextlib
from collections import Counter
P=Path(__file__).resolve().parent
for d in ('v56','v61','v62'):sys.path.insert(0,str(P.parent/d))
import audit_v56 as A
def main():
 from probe_v61 import configure,answer
 from claim_authority_v63 import compile_local,forms,node_list,parse_node
 from typed_structure_v62 import canonical,load_authenticated
 from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
 crypto=RHEACryptoMethod();crypto._root=(P.parent/'RHEA_v62_Receipt_Key.bin').read_bytes()
 model=load_authenticated(P.parent/'v62/model_v62.json',crypto);crypto.close()
 ctx=configure();E=ctx[4];out=[]
 for name,file in [('new',P/'prospective_v63.json'),('exposed',P.parent/'v62/prospective_v62.json')]:
  cases=json.loads(file.read_text());results=json.loads((P/'runs_v63'/('fresh_final' if name=='new' else 'prospective_final')/'records.json').read_text())
  for c,r in zip(cases,results):
   if c['expected'] is None or r['methods']['dependency']['correct']:continue
   ss,q=c['sentences'],c['question'];_,prior,tr=answer(ss,q,ctx)
   shadow=compile_local(ss,q,model,bounds=E.bounds,graph=E.graph)
   bd=E.bounds(ss,q);count=None
   if bd is not None:
    scope,query,h=bd
    try:
     nodes,_=node_list(ss,scope,h,E.graph,'dependency')
     pattern={tuple(x['source_pattern']):x['id'] for x in model['payload']['rules']}
     count=sum(len(parse_node(n,pattern)) for n in nodes)
    except ValueError:pass
   out.append(dict(corpus=name,id=c['id'],question=q,expected=c['expected'],prior_state=tr.get('v61',{}).get('state'),prior_allowed=tr.get('allowed'),selected_state=r['diagnostics']['dependency']['state'],shadow_state=shadow['state'],parsed_proposition_count=count,shadow=shadow))
 stats={name:dict(misses=sum(x['corpus']==name for x in out),selected_states=dict(Counter(x['selected_state'] for x in out if x['corpus']==name)),shadow_states=dict(Counter(x['shadow_state'] for x in out if x['corpus']==name)),zero_parsed=sum(x['corpus']==name and x['parsed_proposition_count']==0 for x in out)) for name in ('new','exposed')}
 data=dict(stats=stats,records=out,scope='post-freeze shadow only; no code changes and no authority bypass')
 print(json.dumps(stats,indent=2),file=sys.__stdout__)
 (P/'failure_localization_v63.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
 crypto=RHEACryptoMethod();crypto._root=(P.parent/'RHEA_v63_Receipt_Key.bin').read_bytes()
 packet=crypto.seal(canonical(data),context='v63/localization',purpose='semantic-audit')
 assert crypto.open(packet,context='v63/localization',purpose='semantic-audit')==canonical(data)
 (P/'failure_localization_v63.sealed.bin').write_bytes(packet);crypto.close()
A.A.verify_receipts=main;sys.argv.append('--verify')
with open(os.devnull,'w') as sink:
 with contextlib.redirect_stdout(sink):A.A.main()
