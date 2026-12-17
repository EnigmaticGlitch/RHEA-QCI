"""Read-only stage-localization on the already-scored frozen temporal cases.
No rulebook, model, engine or cases are changed; output authenticates with
separate purpose/context. Run only after full scoring."""
import sys,json,collections,re
import audit_v54 as A

def diagnose():
    import temporal_alignment as T
    from segmented_substrate import canonical
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    p=A.ROOT;stats=collections.Counter();rows=[]
    cases=json.loads((p/'external_holdout_v54.json').read_text());results=json.loads((p/'results_v54.json').read_text())['results'];m=json.loads((p/'induced_rules_v54.json').read_text());keys={tuple(r['key']) for r in m['temporal_alignment_rules']}
    actual={r['id']:r for r in results if r['family']=='external-v54-frozen-prose'}
    for e in cases:
        if not e['accepted']:continue
        ss,q=e['sentences'],e['question'];gold=e['accepted'];ps,ws,gs,work=T.proposals(ss,q,None);r=actual[e['id']];idx=sorted({i for _,i in gold})
        annotated=[ss[i] for i in idx];fs=[(i,f) for i in idx for c in T.E.graph(ss[i],i)['claims'] if c['kind']=='plain' for f in T.frames(ss[i],c)]
        any_date=any(T.ADJ.search(s) for s in annotated);guard=any(T.BARRIER.search(s) or T.N.BLOCK.search(s) or T.N.EXTRA.search(s) for s in annotated)
        source_obstructions=[]
        for i in idx:
            gg=T.E.graph(ss[i],i)
            for c in gg['claims']:
                if c['kind']!='plain':continue
                x=ss[i][c['start']:c['end']];date=list(T.ADJ.finditer(x));flags=[]
                if gg['malformed']:flags.append('malformed ownership')
                if len(date)!=1:flags.append('not exactly one explicit date adjunct')
                if len(T.BARE_YEAR.findall(x))!=1:flags.append('not exactly one bare year')
                if T.N.BLOCK.search(x) or T.N.EXTRA.search(x):flags.append('negation/modality or other inherited guard')
                if T.BARRIER.search(x):flags.append('coordination/embedding/temporal or assertion barrier')
                if not flags and not T.frames(ss[i],c):flags.append('no unique-supported role segmentation')
                source_obstructions.append(dict(source=i,flags=flags,barrier_terms=sorted({m[0].lower() for m in T.BARRIER.finditer(x)})))
            if not gg['claims']:source_obstructions.append(dict(source=i,flags=['no plain owned claim'],barrier_terms=[]))
        matched=[w for w in ws if w['source'] in idx];rawgold=any([w['value'],w['source']] in gold for w in ws);bound=any([w['value'],w['source']] in gold and tuple(w['key']) in keys for w in ws)
        stage='no query plan' if not ps else 'no explicit date adjunct in annotated record' if not any_date else 'no decomposed frame in annotated record' if not fs else 'no aligned frame in annotated record' if not matched else 'date projection differs from annotation' if not rawgold else 'rule not admitted' if not bound else 'final gate / inherited route / correct'
        
        for flag in {flag for item in source_obstructions for flag in item['flags']}:stats['obstruction: '+flag]+=1
        stats[stage]+=1;stats['total']+=1;stats['correct']+=r['correct'];stats['query_plan']+=bool(ps);stats['explicit_date']+=any_date;stats['annotated_frame']+=bool(fs);stats['annotated_alignment']+=bool(matched);stats['gold_raw']+=rawgold;stats['gold_rule']+=bound
        rows.append(dict(id=e['id'],question=q,accepted=gold,annotated_sources=annotated,stage=stage,plans=len(ps),explicit_date=any_date,source_guard_detected=guard,source_obstructions=source_obstructions,annotated_frames=len(fs),annotated_alignments=len(matched),raw_gold=rawgold,admitted_gold=bound,actual=r['answer'],correct=r['correct']))
    out=dict(stats=dict(stats),rows=rows);raw=canonical(out);crypto=RHEACryptoMethod();crypto._root=(p/'RHEA_v54_Receipt_Key.bin').read_bytes();context=dict(context='v54/post-holdout-localization',purpose='semantic-diagnostics')
    js=p/'failure_localization_v54.json';enc=p/'failure_localization_v54.bin'
    if '--seal' in sys.argv:js.write_text(json.dumps(out,indent=2));enc.write_bytes(crypto.seal(raw,**context))
    assert canonical(json.loads(js.read_text()))==raw==crypto.open(enc.read_bytes(),**context);crypto.close();print(json.dumps(dict(stats),indent=2))
A.verify_receipts=diagnose
if '--verify' not in sys.argv:sys.argv.append('--verify')
A.main()
