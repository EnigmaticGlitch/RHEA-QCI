"""Matched native RUM/PMR provenance and hierarchical reconstruction audit."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="0e6b735f1d5d99cc3b6066440e425327761bd7a87e2cd56d8ebaf77834c56b1d"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    data=(ROOT/"RHEA_Native_Context_Integration_v0.22.zip").read_bytes()
    assert hashlib.sha256(data).hexdigest()==PARENT
    for name in ("RHEA_Native_Event_Lifecycle_v0.21.zip","RHEA_Native_Context_Authority_v0.20.zip","RHEA_Native_Polyphasic_Context_v0.19.zip","RHEA_Native_Evidence_Regulation_v0.18.zip"):
        data=member(data,name)
    v18=data;v17=member(v18,"RHEA_Native_Trust_Continuity_v0.17.zip")
    v16=member(v17,"RHEA_Native_Recursive_Temporal_v0.16.zip")
    v14=member(v16,"RHEA_Native_Closure_v0.14.zip")
    assert hashlib.sha256(v14).hexdigest()==BASE
    n17={'__file__':str(ROOT/'parent17.py'),'__name__':'parent17'}
    n18={'__file__':str(ROOT/'parent18.py'),'__name__':'parent18'}
    exec(compile(member(v17,'audit_v17.py'),'parent17','exec'),n17)
    exec(compile(member(v18,'audit_v18.py'),'parent18','exec'),n18)
    with tempfile.TemporaryDirectory(dir="/dev/shm") as tmp:
        root=pathlib.Path(tmp)
        with zipfile.ZipFile(io.BytesIO(v14)) as z:z.extractall(root)
        p=root/'rhea_ucm/language/rhea_interpreter.py';p.write_text(n17['patch_source'](p.read_text()))
        for p,old,new in n18['changes'](root):p.write_text(new)
        # The underlying PMR function is byte-identical at the AST level.
        import ast
        before=ast.parse(member(v14,'rhea_ucm/language/grammar.py').decode('utf-8-sig'))
        after=ast.parse((root/'rhea_ucm/language/grammar.py').read_text())
        def pmr(tree):return next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='PMR')
        assert ast.dump(pmr(before))==ast.dump(pmr(after))
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v23.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out,indent=2,allow_nan=False))
def run(root):
    from native_pmr import NativePMR,observe,snapshot
    from rhea_ucm.language.rhea_interpreter import RHEAInterpreter
    from rhea_ucm.language.grammar import Grammar
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from cryptography.exceptions import InvalidTag
    crypto=RHEACryptoMethod();checks=[];comparisons=[]
    def check(name,condition,detail=None):
        assert condition,(name,detail)
        row=dict(name=name,passed=True,detail=detail)
        raw=json.dumps(row,sort_keys=True,allow_nan=False).encode()
        assert crypto.open(crypto.seal(raw,context="v23",purpose="audit"),context="v23",purpose="audit")==raw
        checks.append(row)
    def reject(name,fn):
        try:fn()
        except (ValueError,KeyError,InvalidTag,OverflowError):check(name,True)
        else:raise AssertionError(name)
    def new():return RHEAInterpreter(log_dir=tempfile.mkdtemp(dir=root))
    def full(g):return (snapshot(g),g.state.Ω,g.state.evidence_digest,g.grammar.state)
    def relclock(g):
        s,t=g.state.Δ,g.state.τ
        return 1+math.log1p(-t)/math.log1p(s) if s>0 and 0<t<1 else None
    # Diamond DAG: overlap and independently provisioned contradictory samples.
    for shared in (1,10,100):
        for independent in (1,3,10):
            h=NativePMR(root)
            a=[h.admit("source",str(i),"q","root-"+str(i),.3,.05) for i in range(shared)]
            b=[h.admit("other",str(i),"q","other-"+str(i),.9,.05) for i in range(independent)]
            h.branch("left","q",roots=a);h.branch("right","q",roots=a+b)
            h.branch("parent","q",children=("left","right"))
            h.branch("reverse","q",children=("right","left"))
            h.branch("flat","q",roots=a+b)
            h.branch("deep","q",children=("parent","reverse","flat"))
            g,obs=h.evaluate("deep");f,_=h.evaluate("flat");reverse,_=h.evaluate("reverse")
            check(f"diamond {shared}/{independent} exact native flat state",full(g)==full(f)==full(reverse))
            direct=new()
            for o in obs:observe(direct,o.value,o.sigma,o.identity)
            check(f"diamond {shared}/{independent} direct native replay",full(g)==full(direct))
            check(f"diamond {shared}/{independent} root cardinality",len(obs)==shared+independent and len(g.state.evidence_digest)==len(obs))
            naive=new()
            for i,k in enumerate(a+a+b):
                o=h._read(k);observe(naive,o.value,o.sigma,f"{k}-path-{i}")
            # Native baseline for treating child PMR as new evidence (deliberate invalid control).
            left,_=h.evaluate("left");right,_=h.evaluate("right")
            child=new()
            for i,z in enumerate((left,right)):
                observe(child,z.state.Ω[-1],z.state.σ,f"child-{i}")
            expected=(.3*(shared+1)+.9*independent)/(shared+independent+1)
            check(f"diamond {shared}/{independent} native Bayes control",math.isclose(g.state.μ,expected,abs_tol=1e-12))
            row=dict(shared=shared,independent=independent,qualified=snapshot(g),naive=snapshot(naive),derived_as_evidence=snapshot(child),clock=relclock(g))
            comparisons.append(row)
            h.close()
    h=NativePMR(root,max_roots=8,max_nodes=32,max_depth=3)
    one=h.admit("source","1","q","dep",.3,.05)
    check("same original root is idempotent",h.admit("source","1","q","dep",.3,.05)==one and len(h._observations)==1)
    reject("same original root conflicting value",lambda:h.admit("source","1","q","dep",.9,.05))
    reject("same root conflicting dependency",lambda:h.admit("source","1","q","different",.3,.05))
    alias=h.admit("alias","1","q","dep",.3,.05)
    bad=h.admit("source","2","different_quantity","other",.3,.05)
    h.branch("leaf","q",roots=[one])
    h.branch("alias","q",roots=[alias])
    h.branch("merged","q",children=("leaf","alias"))
    reject("unresolved shared dependency rejected",lambda:h.evaluate("merged"))
    reject("cross-quantity observation rejected",lambda:h.branch("wrong","q",roots=[bad]))
    reject("forward edge or cycle rejected",lambda:h.branch("cycle","q",children=["cycle"]))
    h.branch("depth3","q",children=["merged"])
    reject("hierarchy above depth bound rejected",lambda:h.branch("depth4","q",children=["depth3"]))
    reject("branch replacement rejected",lambda:h.branch("leaf","q",roots=[alias]))
    # Underlying CryptoMethod binds encrypted root records to root identity.
    orig=h._observations[one];h._observations[one]=h._observations[alias]
    reject("cross-root encrypted record substitution",lambda:h.evaluate("leaf"))
    h._observations[one]=orig[:-1]+bytes([orig[-1]^1])
    reject("root ciphertext tamper",lambda:h.evaluate("leaf"));h._observations[one]=orig
    # Evaluating parent does not mutate an already existing local interpreter.
    local,_=h.evaluate("leaf");frozen=copy.deepcopy(full(local))
    h.evaluate("leaf")
    check("local native context preserved during synthesis",full(local)==frozen)
    h.close()
    # Non-associativity, time and authorization diagnostics, not new equations.
    normal=new();observe(normal,.3,.05,"a");observe(normal,.9,.05,"b")
    reversed_=new();observe(reversed_,.9,.05,"b");observe(reversed_,.3,.05,"a")
    check("native Bayes order agreement within tolerance",math.isclose(normal.state.μ,reversed_.state.μ,abs_tol=1e-12))
    check("native PMR trajectory depends on order",normal.state.Ω!=reversed_.state.Ω,dict(a_then_b=snapshot(normal),b_then_a=snapshot(reversed_)))
    lock=new();lock.execute('⌘("locked")');v=lock.execute('♻')
    check("native lock label does not gate PMR (negative finding)",lock.state.pmr=="locked" and isinstance(v,float),v)
    low=new()
    for _ in range(3):low.execute('☣')
    check("native trust under recursion threshold",low.state.τ<.5)
    x=low.execute("♻")
    check("native PMR still runs below recursion authority (negative finding)",isinstance(x,float),snapshot(low))
    # Equal uncertainty on both arguments of native Bayes makes sigma cancel in PMR.
    grammar=Grammar()
    outputs=[grammar.PMR(.7,.4,.3,.87,.5,sigma) for sigma in (1e-6,.001,.05,.5,1.,100.)]
    check("native PMR direct sigma invariance",max(outputs)-min(outputs)<1e-12,outputs)
    check("native PMR matches exact algebraic simplification",math.isclose(outputs[0],((.7*.7+.4*.3)*.88)+(.5+.7)/2,abs_tol=1e-12))
    # Explicit identity alone is not a verification of independence.
    h=NativePMR(root)
    k=h.admit("same-origin","one","q","declared-A",.3,.05)
    j=h.admit("same-origin","two","q","declared-B",.3,.05)
    h.branch("declared","q",roots=[k,j]);g,_=h.evaluate("declared")
    check("different declared dependency IDs are not independently verified",len(g.state.evidence_digest)==2,snapshot(g))
    h.close()
    crypto.close()
    return dict(checks=checks,authenticated_receipts=len(checks),diamond_comparisons=comparisons,notes="native PMR AST unchanged; hierarchy is provenance routing, not a canonical upstream fusion operator")
if __name__=="__main__":main()
