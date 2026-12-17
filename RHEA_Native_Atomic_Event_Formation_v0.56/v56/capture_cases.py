"""Reconstruct exact original test inputs from parent audit's case enumerator.
No parent results, code, rules or manifests are modified."""
import ast,json,hashlib,types,importlib.util
from pathlib import Path
def capture(A,root):
    source=(A.ROOT/'audit_v55.py').read_text()
    section=source[source.index('    for voice,pair in stress.challenge():'):source.index('    candidate_rows=[]')]
    import textwrap
    tree=ast.parse(textwrap.dedent(section))
    class Filter(ast.NodeTransformer):
        def visit_Expr(self,n):
            if isinstance(n.value,ast.Call):
                f=n.value.func
                if (isinstance(f,ast.Name) and f.id.startswith('check_')) or (isinstance(f,ast.Attribute) and f.attr=='write_text'):return None
            return self.generic_visit(n)
    tree=Filter().visit(tree);ast.fix_missing_locations(tree)
    out=[]
    rd=lambda n:json.loads((A.ROOT/n).read_text())
    manifest44=rd('external_manifest_v44.json')
    import semantic_induction as induction
    from dataclasses import asdict
    def module(name,file):
        spec=importlib.util.spec_from_file_location(name,root/file);m=importlib.util.module_from_spec(spec);__import__('sys').modules[name]=m;spec.loader.exec_module(m);return m
    module('context','legacy_context.py'); fixtures=module('fixtures','legacy_fixtures.py');stress=module('stress','legacy_stress.py')
    def trial(family,id,s,q,expected,gold=None,prompt=None,accepted=None):
        out.append(dict(family=family,id=id,sentences=s,question=q,expected=expected,gold=gold,prompt=prompt,accepted=accepted))
        return {}
    def fake(*a):return {'answer':None,'citation':None}
    # comparisons are irrelevant; dummy responses used only to construct
    # comparison dicts which are discarded. Actual scoring occurs separately.
    class Fake:
        answer=staticmethod(fake)
    model=rd('induced_rules_v55.json')
    book=tuple(induction.Rule(**dict(r,q=tuple(r['q']),s=tuple(r['s']),evidence=tuple(r['evidence']))) for r in model['rules'])
    namespace=dict(globals(),ROOT=A.ROOT,root=root,stress=stress,fixtures=fixtures,trial=trial,comparisons=[],results=[],baseline=fake,induction=induction,book=book,manifest44=manifest44,asdict=asdict,**{n:Fake() for n in ('rel','clause','operator','normalization','alignment')})
    exec(compile(tree,'parent-case-enumerator','exec'),namespace)
    for v in range(45,56):
        for z in rd(f'external_holdout_v{v}.json'):
            a=z['accepted'];trial(f'external-v{v}-frozen-prose',z['id'],z['sentences'],z['question'],a[0][0] if a else None,sorted({j for _,j in a}) if a else None,accepted=a)
    ref=rd('results_v55.json')['results']
    assert len(out)==len(ref),(len(out),len(ref))
    for x,y in zip(out,ref):
        assert all(x[k]==y[k] for k in ('family','id','question','expected','gold')),(x,y)
        assert x['accepted']==y.get('accepted_answers'),(x,y)
    return out
