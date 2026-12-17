"""Native polyphasic operators and explicitly routed RUM context audit."""
import ast, copy, hashlib, io, json, math, pathlib, sys, tempfile, zipfile
import numpy as np
from scipy.ndimage import label
ROOT=pathlib.Path(__file__).resolve().parent
HASH={
'RHEA_Native_Evidence_Regulation_v0.18.zip':'e19888908402f3cbd425fb9170a15f816eebca423bf1b42ee8a32cc425a44ed7',
'RHEA_Polyphasic_v0.9.zip':'3010e16a4c563f756f22bf7d98920a853be11a13b458d9947862251757befff5',
'RHEA_Hybrid_Phase_v0.10.zip':'d00bd0517855beb03517cfa7b4420b6466aadb6c42af7b9b5a05fa0d71155a91',
'polyphasic_ROM.py':'f7017e6d1a79a18226760baa04634629f5c067811cfce9d336c2807b02aa247d'}
def read_member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def native_namespace(src):
    ns={'np':np,'label':label}
    names={'laplacian','detect_clusters','apply_federation','classify_regime','step'}
    for n in ast.parse(src).body:
        if (isinstance(n,ast.Assign) and n.lineno<40) or (isinstance(n,ast.Assign) and any(isinstance(t,ast.Tuple) and any(isinstance(v,ast.Name) and v.id=='CHAOTIC' for v in t.elts) for t in n.targets)) or (isinstance(n,ast.FunctionDef) and n.name in names):
            exec(compile(ast.Module(body=[n],type_ignores=[]),'polyphasic_source','exec'),ns)
    return ns
def phase_audit(src,experiment):
    ns=native_namespace(src); original=ns['detect_clusters']; cls=ns['classify_regime']
    # Reuse prior v0.9 phase-aware diagnostic, not the original kernel.
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    ns.update(coo_matrix=coo_matrix,connected_components=connected_components,ns=ns)
    fn=next(n for n in ast.parse(experiment).body if isinstance(n,ast.FunctionDef) and n.name=='phase_clusters')
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'v09_existing_diagnostic','exec'),ns)
    phase_only=ns['phase_clusters']
    probes=[]
    for kind in ('opposite','wrap','bridge','separated'):
        phase=np.zeros((8,12)); trust=np.full_like(phase,.8)
        if kind=='opposite':phase[:,4:]=math.pi
        elif kind=='wrap':phase[:,:4]=math.pi-.1;phase[:,4:]=-math.pi+.1
        elif kind=='bridge':phase[:]=np.linspace(0,math.pi,12)
        else:phase[:,8:]=math.pi;trust[:,4:8]=.1
        row={'kind':kind}
        for name,fn in [('native',original),('v09_phase_diagnostic',phase_only)]:
            groups=fn(phase,trust); p=np.zeros_like(phase);ns['apply_federation'](p,groups)
            row[name]={'sizes':sorted(int(c['size']) for c in groups.values()),'left_push':float(p[:,:4].mean()),'right_push':float(p[:,8:].mean())}
        probes.append(row)
    z=np.zeros((8,12))
    overwrite=int((cls(z,z,z+1.2,z+.8)==ns['COHERENT']).sum())
    # Preserve historical dynamics, compare counterfactual shock to left side only.
    # Joined trust regions, or trust gap; still periodic native Laplacian.
    native=[]
    for seed in range(5):
        for topology in ('joined','trust_gap','phase_diagnostic'):
            rng=np.random.RandomState(seed);shape=(24,24)
            p=.3*rng.randn(*shape);f=np.zeros(shape);s=abs(.2*rng.randn(*shape));t=np.full(shape,.8)
            if topology=='trust_gap':t[:,10:14]=.1
            pair=[]
            for shock in (False,True):
                q=p.copy()
                if shock:q[12,3]+=.6
                ns.update(Psi=q,Phi=f.copy(),S=s.copy(),T=t.copy(),detect_clusters=phase_only if topology=='phase_diagnostic' else original)
                trace=[]
                for i in range(60):
                    ns['step']()
                    trace.append(ns['Psi'].copy())
                pair.append(np.array(trace))
            diff=abs(pair[1]-pair[0])
            row=dict(seed=seed,topology=topology,remote_first=float(diff[0,12,17]),remote_60=float(diff[-1,12,17]),right_first=float(diff[0,:,14:20].max()),right_60=float(diff[-1,:,14:20].max()))
            native.append(row)
    return dict(probes=probes,chaotic_overwritten_by_coherent=overwrite,spatial=native)
def rom_audit(src):
    import pandas as pd
    ns={'np':np,'pd':pd,'EPS':1e-9}
    names={'build_cluster_agent_rom','simulate_cluster_agent_rom'}
    for node in ast.parse(src).body:
        if isinstance(node,ast.FunctionDef) and node.name in names:
            exec(compile(ast.Module(body=[node],type_ignores=[]),'native_ROM','exec'),ns)
    # Two distinct spatial assignments with equal global regime fractions and E/T means.
    a=np.array([[0,0,1,1],[0,0,1,1],[2,2,2,2],[2,2,2,2]])
    b=a[:,::-1].copy()
    assert not np.array_equal(a,b)
    outs=[]
    for x in (a,b):
        counts=np.bincount(x.ravel(),minlength=3)/x.size
        df=pd.DataFrame({'coherent_frac':[counts[0]]*10,'integrator_frac':[0.]*10,
                         'resonator_frac':[counts[1]]*10,'bistable_frac':[0.]*10,
                         'chaotic_frac':[counts[2]]*10,'mean_entropy':[.3]*10,'mean_trust':[.6]*10})
        config=ns['build_cluster_agent_rom'](df)
        result=ns['simulate_cluster_agent_rom'](*config,steps=10)
        outs.append(result)
    assert all(np.array_equal(a,b) for a,b in zip(*outs))
    return dict(distinct_spatial_assignments=True,identical_rom_trajectories=True,initial_entropy=outs[0][0][0].tolist(),final_entropy=outs[0][0][-1].tolist(),initial_trust=outs[0][1][0].tolist(),final_trust=outs[0][1][-1].tolist())
def main():
    for n,h in HASH.items():assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==h,n
    a=(ROOT/'RHEA_Native_Evidence_Regulation_v0.18.zip').read_bytes()
    v17=read_member(a,'RHEA_Native_Trust_Continuity_v0.17.zip')
    v16=read_member(v17,'RHEA_Native_Recursive_Temporal_v0.16.zip')
    v14=read_member(v16,'RHEA_Native_Closure_v0.14.zip')
    assert hashlib.sha256(v14).hexdigest()=='0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91'
    n17={'__file__':str(ROOT/'parent17.py'),'__name__':'parent17'}
    n18={'__file__':str(ROOT/'parent18.py'),'__name__':'parent18'}
    exec(compile(read_member(v17,'audit_v17.py'),'parent17','exec'),n17)
    exec(compile(read_member(a,'audit_v18.py'),'parent18','exec'),n18)
    lattice=(ROOT/'RHEA_Polyphasic_v0.9.zip').read_bytes()
    phase=phase_audit(read_member(lattice,'polyphasic_cellular_federation.py').decode(),read_member(lattice,'experiment.py').decode())
    rom=rom_audit((ROOT/'polyphasic_ROM.py').read_text())
    with tempfile.TemporaryDirectory(dir='/dev/shm') as tmp:
        root=pathlib.Path(tmp)
        with zipfile.ZipFile(io.BytesIO(v14)) as z:z.extractall(root)
        p=root/'rhea_ucm/language/rhea_interpreter.py';p.write_text(n17['patch_source'](p.read_text()))
        for p,old,new in n18['changes'](root):p.write_text(new)
        sys.path.insert(0,tmp)
        from rhea_ucm.language.rhea_interpreter import RHEAInterpreter
        from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
        from cryptography.exceptions import InvalidTag
        crypto=RHEACryptoMethod(); receipts=rejected=0
        def seal(name,row):
            nonlocal receipts,rejected
            raw=json.dumps(row,sort_keys=True,allow_nan=False).encode()
            rec=crypto.seal(raw,context=name,purpose='v19')
            assert crypto.open(rec,context=name,purpose='v19')==raw;receipts+=1
            try:crypto.open(rec,context=name+'-other',purpose='v19')
            except InvalidTag:rejected+=1
            else:raise AssertionError('cross-context ciphertext accepted')
        def new():return RHEAInterpreter(log_dir=tempfile.mkdtemp(dir=tmp))
        def snapshot(g):return [g.state.Ψ,g.state.Φ,g.state.Δ,g.state.τ,g.state.μ,g.state.σ,len(g.state.Ω),len(g.state.evidence_digest)]
        def observe(g,x,eid):
            p=g.execute(f'Ψ({x})');d=g.execute('Δ');f=g.execute('Φ');g.execute(f'⧊({x},0.05,"{eid}")');pmr=g.execute('♻')
            return snapshot(g)
        # Context labels externally specified, not inferred from amplitude or phase.
        comparisons=[]
        for n in (10,50,100):
            for m in (10,50,100):
                for phase_b in (.9,-.9,3.):
                    A,B,pooled,control=(new() for _ in range(4))
                    for i in range(n):
                        for g in (A,pooled,control):observe(g,.3,f'A-{i}')
                    frozen=snapshot(A); full_frozen=copy.deepcopy((A.state,A.grammar.state)); before_pool=snapshot(pooled)
                    for j in range(m):
                        observe(B,phase_b,f'B-{j}');observe(pooled,phase_b,f'B-{j}')
                    assert snapshot(A)==frozen and (A.state,A.grammar.state)==full_frozen
                    preserved=snapshot(A); pool_return=snapshot(pooled); b=snapshot(B)
                    # Existing native QCI interpreter retains full local PMR, sigma, trust and pulse state on return.
                    ra=observe(A,.3,'A-return');rc=observe(control,.3,'A-return');rp=observe(pooled,.3,'A-return')
                    assert ra==rc and A.state.Ω==control.state.Ω and A.state.evidence_digest==control.state.evidence_digest and A.grammar.state==control.grammar.state
                    # Same evidence id can contribute to different local posteriors;
                    # replay within same context must not reduce sigma again.
                    before=A.state.σ
                    A.execute('⧊(0.3,0.05,"A-return")');assert A.state.σ==before
                    B.execute('⧊(0.3,0.05,"A-return")') # distinct local hypothesis, not independent global evidence
                    row=dict(n=n,m=m,phase_b=phase_b,A_before=frozen,A_return=preserved,B=b,pooled_before=before_pool,pooled_return=pool_return,A_next=ra,control_next=rc,pooled_next=rp)
                    comparisons.append(row);seal('context-pair',row)
        # Actual reseal scope and dormant context clock (not a scheduler).
        A,B=new(),new()
        for i in range(10):observe(A,.3,f'a{i}');observe(B,.9,f'b{i}')
        sa=snapshot(A); full_a=copy.deepcopy((A.state,A.grammar.state)); B.execute('☣'); assert snapshot(A)==sa and (A.state,A.grammar.state)==full_a
        preserved=dict(A=sa,B=snapshot(B))
        # Eq21 uses own local returned/stored delta and interpreter trust; unsupported at S=0 or T endpoints.
        def clock(g):
            s,t=g.state.Δ,g.state.τ
            return 1+math.log1p(-t)/math.log1p(s) if s>0 and 0<t<1 else None
        preserved.update(A_clock=clock(A),B_clock=clock(B))
        assert preserved['B_clock'] is None
        seal('reseal-context',preserved)
        for row in phase['probes']+phase['spatial']:seal('polyphasic',row)
        seal('rom',rom)
        crypto.close()
        out=dict(phase=phase,rom=rom,context=comparisons,reseal=preserved,receipts=receipts,wrong_context_rejected=rejected)
    (ROOT/'results_v19.json').write_text(json.dumps(out,indent=2,allow_nan=False))
    print('probes',phase['probes']);print('classification overwritten',phase['chaotic_overwritten_by_coherent'])
    for topology in ('joined','trust_gap','phase_diagnostic'):
        rr=[r for r in phase['spatial'] if r['topology']==topology]
        print(topology,{k:float(np.mean([r[k] for r in rr])) for k in ('remote_first','remote_60','right_first','right_60')})
    print('context pairs',len(comparisons),'maximum isolated error',max(abs(r['A_next'][4]-.3) for r in comparisons),'max pooled error',max(abs(r['pooled_next'][4]-.3) for r in comparisons))
    print('100/100',[(r['phase_b'],r['A_return'],r['pooled_return'],r['pooled_next']) for r in comparisons if r['n']==r['m']==100])
    print('reseal',preserved,'receipts',receipts,rejected);print('rom',rom)
if __name__=='__main__':main()
