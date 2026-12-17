"""Read-only causal diagnostic of the frozen v0.48 research benchmark.
Production inference sees only source text and question. Gold labels enter
post-scoring and the explicitly separated PMR injection experiment.
"""
import argparse,collections,copy,hashlib,importlib.util,inspect,json,os,pathlib,re,sys
from dataclasses import asdict,is_dataclass

HERE=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text())
def dump(p,x):pathlib.Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False))
def as_json(x):
    if is_dataclass(x):return asdict(x)
    if isinstance(x,(list,tuple)):return [as_json(z) for z in x]
    return x
class Finished(Exception):pass

def raw_cloze(H,plan,view):
    t,ms=H.prior.tokens(view)
    left,right=plan.prefix,plan.suffix
    if len(t)<=len(left)+len(right):return None
    for i,z in enumerate(left):
        if i==plan.verb_index:
            if t[i] not in plan.verb_forms:return None
        elif t[i]!=z:return None
    if right:
        tail=t[-len(right):]
        if plan.verb_index==-2:
            if tail[0] not in plan.verb_forms or tail[1:]!=right[1:]:return None
        elif tail!=right:return None
    j=len(t)-len(right)
    return view.strip()[ms[len(left)].start():ms[j-1].end()]

def main(kit,out,verify=False):
    kit=kit.resolve();out=out.resolve();out.mkdir(parents=True,exist_ok=True)
    if verify:
        # Bootstrap the authentic inherited crypto provider via the same loader.
        pass
    m=read(kit/'external_manifest_v48.json')
    assert sha(kit/'external_holdout_v48.json')==m['cases_sha256']
    assert sha(kit/'semantic_generalization.py')==m['engine_sha256']
    archived={r['id']:r for r in read(kit/'results_v48.json')['results'] if r['family']=='external-v48-frozen-prose'}
    old_diag={r['id']:r for r in read(kit/'candidate_diagnostics_v48.json') if r['version']==48}
    cases=read(kit/'external_holdout_v48.json')
    sys.path.insert(0,str(kit))
    spec=importlib.util.spec_from_file_location('archived_audit48',kit/'audit_v48.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
    def run(root):
        import semantic_generalization as G
        import semantic_hypotheses as H
        import semantic_investigation as I
        import semantic_transformation as T
        import semantic_induction as L
        import semantic_abstraction as A
        import semantic_discovery as D
        import semantic_dependency as dep
        import semantic_context as core
        from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
        from segmented_substrate import canonical
        from cryptography.exceptions import InvalidTag
        if verify:
            crypto=RHEACryptoMethod();crypto._root=(out/'RHEA_v48_Diagnostic_Key.bin').read_bytes()
            rows=read(out/'diagnostic_ledger_v48.json');packets=read(out/'diagnostic_receipts_v48.json')
            assert len(rows)==len(packets)==len(cases)
            for i,(row,packet) in enumerate(zip(rows,packets)):
                assert crypto.open(bytes.fromhex(packet),context=f'v48/causal-review/{i}',purpose='diagnostic')==canonical(row)
            bad=bytearray(bytes.fromhex(packets[0]));bad[-1]^=1
            for packet,ctx in [(bytes(bad),'v48/causal-review/0'),(bytes.fromhex(packets[0]),'v48/causal-review/1')]:
                try:crypto.open(packet,context=ctx,purpose='diagnostic')
                except InvalidTag:pass
                else:raise AssertionError('invalid packet admitted')
            crypto.close()
            print('Verified',len(rows),'diagnostic receipts; tamper and wrong context rejected',flush=True)
            raise Finished
        assert sha(kit/'training_v44.json')==read(kit/'external_manifest_v44.json')['training_sha256']
        examples=read(kit/'training_v44.json')+read(kit/'synthetic_training_v44.json')
        book,learning,quarantine=L.fit(root,examples);L.BOOK=book
        oldmodel=read(kit/'induced_rules_v48.json')
        assert canonical([asdict(x) for x in book])==canonical(oldmodel['rules'])
        assert canonical(quarantine)==canonical(oldmodel['quarantine'])
        print('Rulebook exactly reproduced',len(book),flush=True)
        genuine_gate=core.gate
        calls=[]
        def observe(root,timeline,reason,sentences,question):
            caller=inspect.currentframe().f_back.f_globals.get('__name__')
            r=genuine_gate(root,timeline,reason,sentences,question)
            calls.append(dict(caller=caller,reason=reason,nonempty_steps=sum(bool(a) for a in timeline),final=timeline[-1] if timeline else [],answer=r['answer'],citation=r['citation'],native=r.get('native'),trace=r.get('trace',[])))
            return r
        core.gate=observe
        rows=[]
        cap=H.CAP
        try:
            for idx,z in enumerate(cases):
                ss,q=z['sentences'],z['question']
                calls.clear();r=G.answer(root,ss,q);actual_calls=copy.deepcopy(calls)
                original=archived[z['id']]
                assert (r['answer'],r['citation'],r['reason'])==(original['answer'],original['citation'],original['reason']),z['id']
                view=H.bounds(ss,q)
                assert view is not None
                scope,q2,h,parts=view
                pool,total=H.generate(parts,ss,scope,q2,cap=None)
                capped=pool[:cap]
                assert L.digest([asdict(x) for x in capped])==old_diag[z['id']]['pool_digest']
                pp=H.plans(q2);cp=G.compile_query(q2)
                request=I.plan(q2);tr=T.request(q2)
                dp=D.plan(q2);ap=A.plan(q2);depplan=dep.plan(q2)
                rule_binds=[x.id for x in book if L.bind_query(L.seq(q2),x.q)]
                visible=[];cloze=[];compiler=[]
                for p in parts:
                    b=G.seg.selected_body(p,ss,scope)
                    if not b:continue
                    visible.append(dict(source=p.source,start=p.start,end=p.end,body=b,offset_found=p.text.find(b)>=0))
                    for plan in pp:
                        for proj in H.views(b):
                            val=raw_cloze(H,plan,proj)
                            if val is None:continue
                            cloze.append(dict(source=p.source,value=val,plan=asdict(plan),projection=proj,block=bool(re.search(H.BLOCK,b,re.I) or re.search(G.grammar.MODAL,b,re.I)),passes_typed_match=H.match(plan,proj)==val))
                    for plan in cp:
                        for proj,op in G.projections(b):
                            match=re.fullmatch(plan.pattern,proj,re.I)
                            if match is None:continue
                            v=match['answer']
                            compiler.append(dict(source=p.source,value=v,family=plan.family,projection=op,blocked=bool(G.STOP.search(b) or re.search(r'["“”]|\b(?:although|but(?! also (?:in|at|on|among) )|except|despite|either|neither|or)\b',b,re.I)),typed=G.typed(v,plan.kind),unique_body=b.count(proj)==1 and b.count(v)==1))
                hv,ht,hr=H.investigate(parts,ss,scope,q2,capped,pp)
                hu,hut,hur=H.investigate(parts,ss,scope,q2,pool,pp)
                ctime,ct=G.find(ss,q,view,cp) if cp else ([],dict(plans=0,witnesses=[],trace=[]))
                # Candidate-cap intervention only; no label used. The old cap is
                # restored before all subsequent operations.
                H.CAP=max(cap,len(pool))
                try:
                    calls.clear();uncapped=G.answer(root,ss,q)
                finally:H.CAP=cap
                # Begin annotation scoring here.
                gold=z['accepted'];pairs={(a,i) for a,i in gold}
                hits=[i+1 for i,x in enumerate(pool) if (x.value,x.source) in pairs]
                rank=min(hits) if hits else None
                assert (rank if rank is not None and rank<=cap else None)==old_diag[z['id']]['rank']
                coverage=[]
                for val,i in gold:
                    exact_ok=any(v['source']==i and val in v['body'] for v in visible)
                    matches=[x for x in pool if x.source==i and x.value==val]
                    diag=[]
                    for v in visible:
                        if v['source']!=i or val not in v['body']:continue
                        b=v['body'];tokens=list(H.TOKEN.finditer(b));loc=b.find(val)
                        ranges=[(k,t) for k,t in enumerate(tokens) if t.start()<loc+len(val) and t.end()>loc]
                        if not v['offset_found']:diag.append('selected body offset missing')
                        if ranges:
                            first,last=ranges[0][1],ranges[-1][1]
                            if first.start()!=loc or last.end()!=loc+len(val):diag.append('annotation cuts token boundary')
                            if not H.word(first.group().casefold()):diag.append('nonword leading token')
                            if not H.word(last.group().casefold()) and last.group() not in ('.','%',')'):diag.append('excluded final punctuation')
                            if len(ranges)>H.MAX_SPAN:diag.append('span token limit')
                        if len(tokens)>220:diag.append('body token limit')
                        if len(val)>240:diag.append('span character limit')
                    if not exact_ok:diag.append('annotation not inside a selected scoped segment')
                    coverage.append(dict(value=val,source=i,visible=exact_ok,generated=bool(matches),diagnostic=sorted(set(diag))))
                # Independent mechanism-only counterfactual. This is not
                # inference and never counts as benchmark correctness.
                if gold:
                    val,source=gold[0];kind='annotated oracle'
                elif pool:
                    val,source=pool[0].value,pool[0].source;kind='unsupported top candidate'
                else:val=source=None;kind='no candidate'
                injection=None
                if val is not None:
                    assert val in ss[source]
                    supplied=dict(value=val,citation=source,anchors=[],key=core.digest(['DIAGNOSTIC ONLY',z['id'],val,source]))
                    o=genuine_gate(root,[[supplied]],'diagnostic supplied support',ss,q)
                    injection=dict(kind=kind,value=val,source=source,admitted=o['answer']==val and o['citation']==source,native=o.get('native'))
                row=dict(index=idx,id=z['id'],title=z['title'],question=q,sentences=ss,accepted=gold,production=dict(answer=r['answer'],citation=r['citation'],reason=r['reason'],native=r.get('native'),gate_calls=actual_calls,compiler_entered='compiler_trace' in r),unlimited=dict(answer=uncapped['answer'],citation=uncapped['citation'],reason=uncapped['reason']),candidate_rank=rank,pool_size=total,coverage=coverage,scope=scope,visible=visible,question_routes=dict(cloze=[asdict(x) for x in pp],compiler=[asdict(x) for x in cp],investigation=request,transformation=tr,discovery=as_json(dp),abstraction=as_json(ap),dependency=as_json(depplan),induced_rule_bindings=rule_binds),cloze_raw=cloze,compiler_raw=compiler,cloze_shadow=dict(capped=as_json(hv),uncapped=as_json(hu),reason=hr,unlimited_reason=hur,matches=ht),compiler_shadow=dict(witnesses=ct['witnesses'],timeline=ctime),injection=injection)
                rows.append(row)
            print('Replayed',len(rows),'queries and all candidate pool digests',flush=True)
        finally:core.gate=genuine_gate
        crypto=RHEACryptoMethod()
        packets=[crypto.seal(canonical(r),context=f'v48/causal-review/{i}',purpose='diagnostic').hex() for i,r in enumerate(rows)]
        for i,(r,p) in enumerate(zip(rows,packets)):
            assert crypto.open(bytes.fromhex(p),context=f'v48/causal-review/{i}',purpose='diagnostic')==canonical(r)
        dump(out/'diagnostic_ledger_v48.json',rows);dump(out/'diagnostic_receipts_v48.json',packets)
        fd=os.open(out/'RHEA_v48_Diagnostic_Key.bin',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f:f.write(crypto._root)
        crypto.close()
        dump(out/'diagnostic_provenance_v48.json',dict(archive_sha256=sha(kit/'RHEA_Native_Compositional_Clause_Compilation_v0.48.zip') if (kit/'RHEA_Native_Compositional_Clause_Compilation_v0.48.zip').is_file() else None,engine_sha256=m['engine_sha256'],cases_sha256=m['cases_sha256'],training_sha256=read(kit/'external_manifest_v44.json')['training_sha256'],refit=learning,production_replayed=len(rows),pool_digests=len(rows),diagnostic_sha256=sha(__file__)))
        raise Finished
    audit.run=run
    cwd=pathlib.Path.cwd();argv=sys.argv
    # Keep this diagnostic CLI separate from the archived audit CLI.
    sys.argv=[str(kit/"audit_v48.py")]
    try:audit.main()
    except Finished:pass
    finally:os.chdir(cwd);sys.argv=argv
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--kit',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,default=HERE);p.add_argument('--verify',action='store_true');a=p.parse_args()
    main(a.kit,a.out,a.verify)
