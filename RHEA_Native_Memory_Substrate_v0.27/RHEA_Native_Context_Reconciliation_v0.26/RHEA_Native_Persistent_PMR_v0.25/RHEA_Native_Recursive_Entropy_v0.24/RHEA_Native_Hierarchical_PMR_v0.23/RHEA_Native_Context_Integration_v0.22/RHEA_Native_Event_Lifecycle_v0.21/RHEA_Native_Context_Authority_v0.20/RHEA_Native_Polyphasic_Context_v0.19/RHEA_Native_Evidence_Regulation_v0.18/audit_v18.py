"""RHEA native evidence regulation: minimal candidate patch and paired audit."""
import contextlib, hashlib, io, json, math, os, pathlib, subprocess, sys, tempfile, zipfile, difflib
ROOT=pathlib.Path(__file__).resolve().parent
H17='de546aaf604883e189570738a579964006492a97e6db71bc825c8299e73dd395'
H16='aad09e244640dd28cf8c3309ff9dfd773209a2dba23e3b3d3c352e5e06da4ccf'
H14='0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91'
def replace(src,a,b):
    assert src.count(a)==1,a
    return src.replace(a,b)
def changes(root):
    lang=root/'rhea_ucm/language'
    p=lang/'grammar.py'; old=p.read_text(encoding='utf-8-sig')
    new=replace(old,'''        return _clamp(float(trust_t) + float(amount), self.state.trust_floor, 1.0)''','''        t, a = float(trust_t), float(amount)
        if not math.isfinite(t) or not 0 <= t <= 1 or not math.isfinite(a) or a < 0:
            raise ValueError("Invalid trust gain")
        return _clamp(t + a, 0.0, 1.0)''')
    new=replace(new,'''        return _clamp(float(trust_t) - float(amount), 0.0, 1.0)''','''        t, a = float(trust_t), float(amount)
        if not math.isfinite(t) or not 0 <= t <= 1 or not math.isfinite(a) or a < 0:
            raise ValueError("Invalid trust loss")
        return _clamp(t - a, 0.0, 1.0)''')
    yield p,old,new
    p=lang/'rum_grammar.py';old=p.read_text()
    new=replace(old,'    "⧊": (0, 2),','    "⧊": (2, 3),')
    yield p,old,new
    p=lang/'rhea_interpreter.py';old=p.read_text()
    new=replace(old,'import math\n','import math\nimport hashlib\n')
    new=replace(new,'    Ω: List[float] = field(default_factory=list)   # memory trace','''    Ω: List[float] = field(default_factory=list)   # memory trace
    evidence_digest: Dict[str, str] = field(default_factory=dict)  # declared identity → payload digest''')
    a='''            x_bar = float(resolved[0]) if resolved else self.state.Ψ
            sigma = float(resolved[1]) if len(resolved) > 1 else self.state.σ
            if not all(map(math.isfinite, (x_bar, sigma, self.state.σ))) or sigma <= 0 or self.state.σ <= 0:
                raise ValueError("Bayesian uncertainty must be finite and positive")
            prior_sigma = self.state.σ
            self.state.μ = self.grammar.Bayes(self.state.μ, prior_sigma, x_bar, sigma)
            self.state.σ = max(1e-6, 1.0 / math.hypot(1.0 / max(prior_sigma, 1e-6), 1.0 / max(sigma, 1e-6)))
            return self.state.μ'''
    b='''            if len(resolved) not in (2, 3):
                raise ValueError("Explicit observation uncertainty required")
            x_bar, sigma = float(resolved[0]), float(resolved[1])
            if not all(map(math.isfinite, (x_bar, sigma, self.state.σ, self.state.μ))) or sigma <= 0 or self.state.σ <= 0:
                raise ValueError("Bayesian uncertainty must be finite and positive")
            key = digest = None
            if len(resolved) == 3:
                identity = resolved[2]
                if not isinstance(identity, str) or not identity.strip():
                    raise ValueError("Nonempty evidence identity required")
                key = hashlib.sha256(identity.encode("utf-8")).hexdigest()
                # Canonical numeric representation; normalize signed zero.
                payload = json.dumps([x_bar if x_bar != 0 else 0.0, sigma], separators=(",", ":"))
                digest = hashlib.sha256(payload.encode("ascii")).hexdigest()
                previous = self.state.evidence_digest.get(key)
                if previous is not None:
                    if previous != digest:
                        raise ValueError("Conflicting payload for existing evidence identity")
                    return self.state.μ
            prior_sigma = self.state.σ
            mu = self.grammar.Bayes(self.state.μ, prior_sigma, x_bar, sigma)
            uncertainty = max(1e-6, 1.0 / math.hypot(1.0 / max(prior_sigma, 1e-6), 1.0 / max(sigma, 1e-6)))
            if not all(map(math.isfinite, (mu, uncertainty))):
                raise ValueError("Nonfinite Bayesian result")
            self.state.μ, self.state.σ = mu, uncertainty
            if key is not None:
                self.state.evidence_digest[key] = digest
            return self.state.μ'''
    new=replace(new,a,b)
    yield p,old,new
def child(mode,root):
    root=pathlib.Path(root);sys.path.insert(0,str(root));os.chdir(root)
    from rhea_ucm.language.rhea_interpreter import RHEAInterpreter
    from rhea_ucm.language.rum_grammar import RUMSyntaxError
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from cryptography.exceptions import InvalidTag
    c=RHEACryptoMethod(); results={}; auth=0; rejects=0
    def seal(row):
        nonlocal auth,rejects
        raw=json.dumps(row,sort_keys=True,allow_nan=False).encode(); record=c.seal(raw,context='v18',purpose=mode)
        assert c.open(record,context='v18',purpose=mode)==raw;auth+=1
        try:c.open(record,context='v18-other',purpose=mode)
        except InvalidTag:rejects+=1
        else:raise AssertionError('domain confusion')
    def new():return RHEAInterpreter(log_dir=tempfile.mkdtemp(dir=root))
    def status(g):return [g.state.μ,g.state.σ]
    def call(g,expr):
        try:g.execute(expr);return True
        except (ValueError,PermissionError,RUMSyntaxError,OverflowError):return False
    gain=[]
    for t in (0.,.12,.27,.49,.50,.87,.99,1.):
        g=new();g.state.τ=t;g.execute('⚖');first=g.state.τ
        g.state.τ=t;n=0
        while g.state.τ<.5 and n<100:g.execute('⚖');n+=1
        row=dict(initial=t,first=first,steps_to_authority=n,final=g.state.τ);seal(row);gain.append(row)
    results['gain']=gain
    edge=[]
    for expr in ('⚖(-0.1)','⸸(-0.1)','⚖(1e309)','⸸(1e309)','♇(-0.1)','⚖(1)','⧊(0.9)','⧊(0.9,0)','⧊(0.9,-0.05)','⧊(0.9,1e309)'):
        g=new();before=[g.state.τ,*status(g)];ok=call(g,expr);after=[g.state.τ,*status(g)]
        row=dict(expr=expr,allowed=ok,before=before,after=after);seal(row);edge.append(row)
    results['edge']=edge
    # Identical measurement values may have either shared or distinct source identity.
    runs=[]
    for policy in ('legacy_explicit','omitted','same_id','unique_ids'):
        g=new();accepted=0; checkpoints=[]
        for k in range(100):
            expr={'legacy_explicit':'⧊(0.3,0.05)','omitted':'⧊(0.3)','same_id':'⧊(0.3,0.05,"source-0")','unique_ids':f'⧊(0.3,0.05,"source-{k}")'}[policy]
            accepted+=call(g,expr)
            if k in (0,9,31,99):checkpoints.append([k+1,*status(g)])
        before=status(g);g.execute('☣');after=status(g)
        expr='⧊(0.9,0.05,"contradiction")' if mode=='candidate' and policy in ('same_id','unique_ids') else '⧊(0.9,0.05)'
        call(g,expr)
        row=dict(policy=policy,accepted=accepted,checkpoints=checkpoints,before=before,after=after,contradiction=status(g),ledger_count=len(getattr(g.state,'evidence_digest',{})));seal(row);runs.append(row)
    results['evidence']=runs
    # Regime diagnostic: same amount of established evidence, then transient versus sustained independent contradictory evidence.
    regime=[]
    for old_count in (1,10,100):
        for new_count in (1,3,10,100,300):
            g=new()
            for i in range(old_count):
                g.execute(f'⧊(0.3,0.05,"old-{i}")' if mode=='candidate' else '⧊(0.3,0.05)')
            old=status(g)
            for i in range(new_count):
                g.execute(f'⧊(0.9,0.05,"new-{i}")' if mode=='candidate' else '⧊(0.9,0.05)')
            row=dict(old_count=old_count,new_count=new_count,prior=old,updated=status(g))
            assert math.isclose(g.state.μ,(.3*(old_count+1)+.9*new_count)/(old_count+1+new_count),abs_tol=1e-12)
            seal(row);regime.append(row)
    results['regime']=regime
    # Native nested prompt expressions and persistence, with declared provenance (candidate syntax only).
    if mode=='candidate':
        g=new();g.execute('⧊(0.3,0.05,"doc-A/sentence-1")');first=status(g)
        g.execute('Ψ(⧊(0.3,0.05,"doc-A/sentence-1"))');assert status(g)==first
        g.execute('Loop(20){⧊(0.3,0.05,"doc-A/sentence-1")}');assert status(g)==first
        g.execute('if τ > 0.5: ⧊(0.3,0.05,"doc-A/sentence-1")');assert status(g)==first
        assert not call(g,'⧊(0.9,0.05,"doc-A/sentence-1")') and status(g)==first
        g.execute('☣');assert status(g)==first
        g.save_state();h=RHEAInterpreter(log_dir=g.log_dir);assert status(h)==first
        h.execute('⧊(0.3,0.05,"doc-A/sentence-1")');assert status(h)==first
        h.execute('⧊(0.3,0.05,"doc-B/sentence-1")');assert h.state.σ<first[1]
        row=dict(nested_replay=True,loop_replay=True,conditional_replay=True,conflict_rejected=True,reseal_retained=True,restart_retained=True,independent_update=True,distinct_count=len(h.state.evidence_digest),first=first,final=status(h));seal(row);results['context']=row
    # Passive ordinary path: no gain/Bayesian change, preserve all trajectories.
    passive=[]
    for shock in (0.,.9,1.2,-.9,3.):
        g=new();rows=[]
        for k in range(90):
            x=shock if any(j<=k<j+3 for j in (15,40,65)) else .3
            p=g.execute(f'Ψ({x})');d=g.execute('Δ');f=g.execute('Φ');m=g.execute('♻')
            rows.append([p,d,f,m,g.state.τ])
        row=dict(shock=shock,rows=rows);seal(row);passive.append(row)
    results['passive']=passive
    # Explicit gain + native reseal on same schedule, known nonsurprise flag; no autonomous policy.
    recover=[]
    for shock in (1.2,-.9,3.):
        g=new();rows=[]
        for k in range(90):
            surprise=any(j<=k<j+3 for j in (15,40,65));x=shock if surprise else .3
            g.execute(f'Ψ({x})');g.execute('Δ');g.execute('Φ')
            if not surprise:g.execute('⚖')
            g.execute('♻')
            rows.append(g.state.τ)
        row=dict(shock=shock,final=rows[-1],minimum=min(rows),rows=rows);seal(row);recover.append(row)
    results['recovery']=recover
    c.close();results.update(authenticated=auth,wrong_domain_rejected=rejects)
    return results
def main():
    p=ROOT/'RHEA_Native_Trust_Continuity_v0.17.zip';assert hashlib.sha256(p.read_bytes()).hexdigest()==H17
    with zipfile.ZipFile(p) as z:
        v16=z.read('RHEA_Native_Recursive_Temporal_v0.16.zip');s17=z.read('audit_v17.py')
    assert hashlib.sha256(v16).hexdigest()==H16
    with zipfile.ZipFile(io.BytesIO(v16)) as z: v14=z.read('RHEA_Native_Closure_v0.14.zip')
    assert hashlib.sha256(v14).hexdigest()==H14
    # v17 helper is trusted local research source, pinned by the parent archive hash.
    namespace={'__file__':str(ROOT/'parent_audit.py'),'__name__':'parent_audit'};exec(compile(s17,'parent_audit.py','exec'),namespace)
    all_results=[];patch=[]
    with tempfile.TemporaryDirectory(dir='/dev/shm') as tmp:
        for mode in ('baseline','candidate'):
            root=pathlib.Path(tmp)/mode;root.mkdir()
            with zipfile.ZipFile(io.BytesIO(v14)) as z:z.extractall(root)
            p=root/'rhea_ucm/language/rhea_interpreter.py';p.write_text(namespace['patch_source'](p.read_text()))
            if mode=='candidate':
                for p,old,new in changes(root):
                    rel=p.relative_to(root);patch.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+str(rel),tofile='b/'+str(rel)));p.write_text(new)
            r=subprocess.run([sys.executable,__file__,'--child',mode,str(root)],text=True,capture_output=True)
            if r.returncode:raise RuntimeError(r.stderr+'\n'+r.stdout[-2000:])
            all_results.append(json.loads(r.stdout.splitlines()[-1]))
    a,b=all_results
    assert a['passive']==b['passive']
    assert a['regime']==b['regime']
    assert b['gain'][0]['steps_to_authority']==50 and a['gain'][0]['steps_to_authority']==1
    assert b['evidence'][2]['ledger_count']==2 and b['evidence'][3]['ledger_count']==101
    assert b['evidence'][1]['accepted']==0
    (ROOT/'candidate_v18.patch').write_text(''.join(patch))
    (ROOT/'results_v18.json').write_text(json.dumps(all_results,indent=2,allow_nan=False))
    for mode,r in zip(('baseline','candidate'),all_results):
        print(mode,'gain',r['gain']);print('evidence',r['evidence']);print('edges',r['edge'])
        print('recovery',[(x['shock'],x['final'],x['minimum']) for x in r['recovery']]);print('receipts',r['authenticated'],r['wrong_domain_rejected'])
    print('context',b['context']);print('regime',[(x['old_count'],x['new_count'],x['updated']) for x in b['regime']])
if __name__=='__main__':
    if len(sys.argv)>1:print(json.dumps(child(sys.argv[2],sys.argv[3]),allow_nan=False))
    else:main()
