"""Persistent native interpreter and v0.22 transport integration audit."""
import hashlib,io,json,pathlib,sys,tempfile,zipfile,os,math,copy
ROOT=pathlib.Path(__file__).resolve().parent
PARENT="73a2752b5c0e4b150f99cf06a1e6184f6924f7b7b08804b9f68f276958c6dc3d"
BASE="0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91"
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def main():
    v25=(ROOT/"RHEA_Native_Persistent_PMR_v0.25.zip").read_bytes()
    assert hashlib.sha256(v25).hexdigest()==PARENT
    data=member(v25,"RHEA_Native_Recursive_Entropy_v0.24.zip")
    v23=member(data,"RHEA_Native_Hierarchical_PMR_v0.23.zip")
    v22=member(v23,"RHEA_Native_Context_Integration_v0.22.zip")
    v21=member(v22,"RHEA_Native_Event_Lifecycle_v0.21.zip")
    v20=member(v21,"RHEA_Native_Context_Authority_v0.20.zip")
    v19=member(v20,"RHEA_Native_Polyphasic_Context_v0.19.zip")
    v18=member(v19,"RHEA_Native_Evidence_Regulation_v0.18.zip")
    v17=member(v18,"RHEA_Native_Trust_Continuity_v0.17.zip")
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
        for name in ("memory_manager","adaptive_behavior_engine"):
            p=root/"rhea_ucm/utils"/(name+".py");p.write_text(p.read_text())
        import subprocess
        subprocess.run(["patch","-p1"],input=member(v20,"scope_v20.patch"),cwd=root,check=True,capture_output=True)
        ns={}
        exec(compile(member(v22,"migrate.py"),"migrate.py","exec"),ns);ns["inject"](root)
        for archive,name in ((v21,"event_lifecycle.py"),(v22,"native_context.py"),(v23,"native_pmr.py"),(v25,"persistent_pmr.py")):
            (root/name).write_bytes(member(archive,name))
        sys.path.insert(0,tmp);os.chdir(tmp)
        out=run(root)
    (ROOT/'results_v26.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print(json.dumps(out,indent=2,allow_nan=False))
def run(root):
    from reconcile_pmr import ReconciledPMR
    from native_pmr import snapshot,observe
    from rhea_ucm.language.rhea_interpreter import RHEAInterpreter
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from dataclasses import asdict
    from cryptography.exceptions import InvalidTag
    audit=RHEACryptoMethod();checks=[]
    def check(name,condition,detail=None):
        assert condition,(name,detail)
        row=dict(name=name,passed=True,detail=detail);raw=json.dumps(row,allow_nan=False,sort_keys=True).encode()
        assert audit.open(audit.seal(raw,context="v26",purpose="audit"),context="v26",purpose="audit")==raw
        checks.append(row)
    def reject(name,fn):
        try:fn()
        except (ValueError,PermissionError,KeyError,OverflowError,RuntimeError,InvalidTag):check(name,True)
        else:raise AssertionError(name)
    p=ReconciledPMR(root,max_producers=128,max_total_producers=256,max_history=4096)
    for n in ("A","B","P","G","U"):p.create(n,"q")
    for a,b in (("A","P"),("B","P"),("P","G")):p.link(a,b)
    def admit(i,x,dep=None,source="source",q="q",sigma=.05):
        return p.registry.admit(source,str(i),q,dep or str(i),x,sigma)
    first=admit(0,.3);late=admit(1,.4);shock=admit(2,-.9);last=admit(3,.3);extra=admit(4,.5)
    u=admit(5,.7)
    p.accept_roots("A",[first,shock,last]);p.accept_roots("B",[first,shock,last,extra]);p.accept_roots("U",[u])
    p.propagate("A","P");p.propagate("B","P");p.propagate("P","G")
    # Native recursive memory, distinct from RUM memory, must survive reconciliation.
    for n,c in p.runtime.contexts.items():c[2].store(.33)
    def rawmem():
        return {n:(list(c[2].memory),list(c[2].corrective_trace),c[1].get_learning_rate(),c[0].enclave.get_key_version_count()) for n,c in p.runtime.contexts.items()}
    memory=rawmem()
    def full(n):
        z=p.nodes[n];g=z.interpreter
        return copy.deepcopy((snapshot(g),g.state.Ω,g.state.evidence_digest,g.grammar.state,z.roots,z.revision,p.journal[n],p.generations[n]))
    def parity(n):
        g=RHEAInterpreter(log_dir=tempfile.mkdtemp(dir=root))
        for typ,v in p.journal[n]:
            if typ=="root":
                o=p.registry._read(v);observe(g,o.value,o.sigma,o.identity)
            else:g.execute(v)
        z=p.nodes[n].interpreter
        return snapshot(g)==snapshot(z) and g.state.Ω==z.state.Ω and g.state.evidence_digest==z.state.evidence_digest and g.grammar.state==z.grammar.state
    def state_record(n):
        g=p.nodes[n].interpreter
        # Convert tuples as JSON does for archived comparison.
        return json.loads(json.dumps(dict(state=asdict(g.state),grammar=asdict(g.grammar.state)),ensure_ascii=False))
    unfrozen=full("U");before={n:state_record(n) for n in ("A","B","P","G")}
    old_trust={n:p.nodes[n].interpreter.state.τ for n in before}
    replacement=admit("corrected-2",.3,dep="2")
    changed=p.correct(shock,replacement)
    check("correction propagates through delivered support ancestry",changed==("A","B","G","P"),list(changed))
    check("corrected root retains original temporal slot",all(p.nodes[n].roots[:3]==[first,replacement,last] for n in before))
    for n in before:
        h=p.historical(n,0)
        check(n+" old generation exact encrypted state and grammar",h["state"]==before[n]["state"] and h["grammar"]==before[n]["grammar"])
        check(n+" corrected generation native replay parity",parity(n))
        check(n+" correction cannot grant trust",p.nodes[n].interpreter.state.τ<=old_trust[n]+1e-12)
    check("unrelated context exact state and generation unchanged",full("U")==unfrozen)
    check("native recursive memories and component authority unchanged",rawmem()==memory)
    reject("corrected context held from propagating",lambda:p.propagate("A","P"))
    p.release("A");p.release("P")
    reject("release without native calculation remains stale",lambda:p.propagate("A","P"))
    p.calculate("A")
    guard=[]
    def reenter(frame):
        if frame.source==p.SOURCE:
            try:p.native_control("P",'⌘("locked")')
            except RuntimeError:guard.append(True)
    p.runtime.life.bus.subscribe("reentry-test",reenter)
    check("recalculated released context propagates without duplicate roots",p.propagate("A","P")[1]==0)
    p.runtime.life.bus.unsubscribe("reentry-test")
    check("reentrant native control denied during authenticated delivery",guard==[True])
    # Other support path still exists after removal.
    frozenP=full("P");frozenG=full("G")
    check("unlink one overlapping support does not rewrite parent",p.unlink("A","P")==() and full("P")==frozenP and full("G")==frozenG)
    # Withdrawal invalidates every dependent generation.
    changed=p.withdraw(first)
    check("withdrawal removes root from all four affected contexts",changed==("A","B","G","P") and all(first not in p.nodes[n].roots for n in before))
    check("withdrawal preserves unrelated context",full("U")==unfrozen)
    check("withdrawal native replay parity",all(parity(n) for n in before))
    reject("withdrawn root cannot be readmitted",lambda:p.accept_roots("A",[first]))
    # Late evidence admitted before shock: local explicit reconciliation.
    p.native_control("A",'⌘("locked")')
    p.native_control("A",'⌘("open")')
    check("late evidence creates only local new generation",p.late("A",[late])==("A",))
    check("late evidence inserted by original slot",p.nodes["A"].roots==[late,replacement,last] and parity("A"))
    check("late local root not yet delivered to parent",late not in p.nodes["P"].roots)
    # Re-link requires new authorized delivery, and late delivery requires explicit reconciliation.
    p.link("A","P");p.release("A");p.release("P");p.calculate("A")
    p0=full("P")
    reject("late hierarchical delivery requires explicit reconciliation",lambda:p.propagate("A","P"))
    check("late refusal leaves parent exact",full("P")==p0)
    receipt,affected=p.propagate("A","P",reconcile=True)
    check("authenticated late delivery creates parent generation",receipt.committed and affected==("P",) and late in p.nodes["P"].roots and parity("P"))
    check("late evidence not auto-forwarded to grandparent",late not in p.nodes["G"].roots)
    # Unlink B removes its exclusive root in parent and grandparent, but shared roots remain.
    changed=p.unlink("B","P")
    check("exclusive support removal propagates invalidation",changed==("G","P") and extra not in p.nodes["P"].roots and extra not in p.nodes["G"].roots and replacement in p.nodes["P"].roots)
    check("removed child local trajectory unchanged by unlink",extra in p.nodes["B"].roots)
    check("all reconciled contexts replay exact",all(parity(n) for n in before))
    check("unrelated recursive memory still intact",rawmem()==memory and full("U")==unfrozen)
    # Invalid replacement or native overflow cannot partially mutate any context.
    mismatched=admit("bad",.8,dep="2",q="other")
    reject("cross-quantity correction denied",lambda:p.correct(replacement,mismatched))
    huge=admit("huge",.3,dep="2",sigma=1e308)
    frozen={n:full(n) for n in p.nodes};archives=len(p.archive)
    reject("invalid native correction fails whole transaction",lambda:p.correct(replacement,huge))
    check("failed correction leaves all states and archives unchanged",all(full(n)==x for n,x in frozen.items()) and len(p.archive)==archives and p._resolve(replacement)==replacement)
    # Ciphertext substitution and tampering are detected.
    key="A:0";record=p.archive[key]
    p.archive[key]=record[:-1]+bytes([record[-1]^1])
    reject("historical ciphertext tampering rejected",lambda:p.historical("A",0));p.archive[key]=record
    check("historical source trajectory still available",p.historical("A",0)["state"]==before["A"]["state"])
    # Re-correction follows the original lineage slot through a chain.
    newer=admit("corrected-again",.35,dep="2")
    changed=p.correct(replacement,newer)
    check("chained correction retains original root slot",changed==("A","B","G","P") and p._resolve(shock)==newer and p._order(newer)==p._order(shock))
    check("chained correction native replay parity",all(parity(n) for n in before))
    reject("old correction cannot be reactivated",lambda:p.accept_roots("A",[replacement]))
    # Add an explicit direct support for a previously inherited root.
    p.accept_roots("P",[extra])
    p.link("B","P")
    p.release("B");p.release("P");p.calculate("B")
    check("alternate edge repeats already directly held roots",p.propagate("B","P")[1]==0)
    savedP=full("P")
    changed=p.unlink("B","P");check("independent direct support survives unlink",changed==() and full("P")==savedP and extra in p.nodes["P"].roots)
    check("retired delivery does not resurrect without new authorization",extra not in p.nodes["G"].roots)
    p.release("G")
    receipt,affected=p.propagate("P","G",reconcile=True)
    check("new authorized delivery restores reacquired support",receipt.committed and affected==("G",) and extra in p.nodes["G"].roots and parity("G"))
    p.max_archive_generations=len(p.archive)
    blocked={n:full(n) for n in p.nodes}
    reject("archive capacity refuses reconciliation instead of dropping history",lambda:p.withdraw(newer))
    check("archive quota failure leaves all context states intact",all(full(n)==x for n,x in blocked.items()) and p._resolve(newer)==newer)
    counts=dict(generations=p.generations.copy(),archives=len(p.archive),bus_commits=p.runtime.life.bus.get_diagnostics()["publish_count"])
    result=dict(checks=checks,authenticated_receipts=len(checks),counts=counts,final={n:snapshot(z.interpreter) for n,z in p.nodes.items()})
    p.close();audit.close();return result
if __name__=="__main__":main()
