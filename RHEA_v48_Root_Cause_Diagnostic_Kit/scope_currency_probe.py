"""Mechanism-specific candidate generation probe. No answer admissions.
The relaxed scope view is deliberately unsafe for production; it only measures
enumeration access, with exact source offsets. Quotation ownership is unchanged
in the archived engine.
"""
import argparse,hashlib,importlib.util,json,os,pathlib,sys
from dataclasses import asdict
class Done(Exception):pass
def main(kit,out):
    kit=kit.resolve();out=out.resolve()
    sys.path.insert(0,str(kit))
    spec=importlib.util.spec_from_file_location('audit48',kit/'audit_v48.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    cases=json.loads((kit/'external_holdout_v48.json').read_text());rows=[]
    def run(root):
        import semantic_hypotheses as H
        import semantic_context as core
        normal_body=H.seg.selected_body;normal_word=H.word
        def relaxed_body(p,ss,scope):
            b=normal_body(p,ss,scope)
            if b is not None:return b
            # Shadow enumeration only. Never alter tag_scope or treat an
            # unattributed quotation as an asserted semantic fact.
            if scope==() and p.scope==() and core.tag_scope(p.text) is None:
                return p.text.strip().rstrip('.')
            return None
        def symbol_word(t):return normal_word(t) or t in ('$', '€', '£', '¥')
        for i,x in enumerate(cases):
            ss,q=x['sentences'],x['question'];view=H.bounds(ss,q);scope,q2,h,parts=view
            generated={}
            for name,s,w in [('original',False,False),('quote_access',True,False),('currency_access',False,True),('both',True,True)]:
                H.seg.selected_body=relaxed_body if s else normal_body
                H.word=symbol_word if w else normal_word
                try:pool,n=H.generate(parts,ss,scope,q2,cap=None)
                finally:H.seg.selected_body=normal_body;H.word=normal_word
                pairs={(a,j) for a,j in x['accepted']}
                for z in pool:assert ss[z.source][z.start:z.end]==z.value
                hit=next((k+1 for k,z in enumerate(pool) if (z.value,z.source) in pairs),None)
                generated[name]=dict(rank=hit,total=n,within_cap=hit is not None and hit<=H.CAP)
            rows.append(dict(index=i,id=x['id'],answerable=bool(x['accepted']),stages=generated))
        out.write_text(json.dumps(rows,indent=2))
        raise Done
    cwd=pathlib.Path.cwd();mod.run=run
    try:mod.main()
    except Done:pass
    finally:os.chdir(cwd)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--kit',required=True,type=pathlib.Path);p.add_argument('--out',type=pathlib.Path,required=True);a=p.parse_args();main(a.kit,a.out)
