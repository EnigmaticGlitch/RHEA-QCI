"""Post-holdout failure mapping; no engine/rule/fixture alteration.
Atom-only projection is diagnostic, never proof admission. Exact source
boundaries are restricted to the enumerated connector cuts.
"""
import sys,json,collections,re
import audit_v55 as A

def diagnose():
    import clause_event_ownership as M
    from segmented_substrate import canonical
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    p=A.ROOT;stats=collections.Counter();rows=[];training=collections.Counter()
    model=json.loads((p/'induced_rules_v55.json').read_text());keys={tuple(r['key']) for r in model['clause_event_ownership_rules']}
    cases=json.loads((p/'external_holdout_v55.json').read_text());results=json.loads((p/'results_v55.json').read_text())['results'];actual={r['id']:r for r in results if r['family']=='external-v55-frozen-prose'}
    for e in json.loads((p/'training_v44.json').read_text()):
        q=e['question'].strip()
        if not re.match(r'(?i)^(?:when|in (?:what|which) year|(?:what|which) year)\b',q):continue
        ps,ws,_,work=M.proposals(e['sentences'],q,None);ws=[w for w in ws if w['compound']];training.update(total=1,answerable=int(bool(e['accepted'])),query_plan=int(bool(ps)),partition=int(bool(work['compounds'])),raw_aligned=int(bool(ws)),gold_aligned=int(any([w['value'],w['source']] in e['accepted'] for w in ws)))
    for e in cases:
        if not e['accepted']:continue
        ss,q=e['sentences'],e['question'];gold=e['accepted'];positive=actual[e['id']];ps,ws,st,work=M.proposals(ss,q,None);idx=sorted({j for _,j in gold});golds=[];part=atom_count=0;global_guard=False;any_adj=False;owned=False
        for i in idx:
            s=ss[i];gg=M.E.graph(s,i)
            for c in gg['claims']:
                if c['kind']!='plain' or c['owner']:continue
                owned=True;lo,hi=c['start'],c['end'];x=s[lo:hi];nodes,diag=M.decompose(s,c);part+=bool(nodes);global_guard|=bool(M.ENVELOPE.search(x));any_adj|=bool(M.T.ADJ.search(x))
                cuts=[(lo+m.start(),lo+m.end()) for m in M.SEP.finditer(x)][:M.MAX_CUTS]
                starts=[lo]+[b for a,b in cuts];ends=[a for a,b in cuts]+[hi];atoms=[]
                for a in starts:
                    for b in ends:
                        if a>=b:continue
                        cand=M.atom(s,a,b,None)
                        if len(cand)==1 and cand[0].frame:
                            f=cand[0].frame;atoms.append(dict(span=(a,b),date=f.date.text,predicate=f.predicate.text,actor=f.actor.text if f.actor else None,patient=f.patient.text if f.patient else None))
                atom_count+=len(atoms);golds.append(dict(source=i,claim=(lo,hi),partition=bool(nodes),diagnostic=diag,global_envelope=bool(M.ENVELOPE.search(x)),envelope_terms=sorted({m[0].lower() for m in M.ENVELOPE.finditer(x)}),date_adjunct=bool(M.T.ADJ.search(x)),isolated_dated_atoms=atoms))
        raw=[w for w in ws if w['compound'] and w['source'] in idx];gold_raw=any([w['value'],w['source']] in gold for w in raw);bound=any([w['value'],w['source']] in gold and tuple(w['key']) in keys for w in raw)
        if not ps:stage='no query plan'
        elif not owned:stage='no plain owned annotated claim'
        elif not any_adj:stage='no explicit date adjunct'
        elif not part:stage='global envelope retained' if global_guard else 'isolated atom but incomplete partition' if atom_count else 'no dated atomic frame'
        elif not raw:stage='partition but no aligned event'
        elif not gold_raw:stage='date projection differs from annotation'
        elif not bound:stage='unadmitted structural rule'
        else:stage='admitted gold witness; final authority route'
        stats.update(total=1,query_plan=int(bool(ps)),plain_owned=int(owned),explicit_date=int(any_adj),annotated_partition=int(bool(part)),isolated_atom=int(bool(atom_count)),raw_gold=int(gold_raw),admitted_gold=int(bound),correct=int(positive['correct']));stats[stage]+=1
        rows.append(dict(id=e['id'],question=q,accepted=gold,annotated_sources=[ss[i] for i in idx],stage=stage,plans=len(ps),annotated_partition_count=part,isolated_dated_atoms=atom_count,raw_aligned=len(raw),raw_gold=gold_raw,admitted_gold=bound,actual=positive['answer'],answer_reason=positive['reason'],correct=positive['correct'],source_diagnostics=golds))
    out=dict(stats=dict(stats),training_stratum=dict(training),rows=rows);raw=canonical(out);crypto=RHEACryptoMethod();crypto._root=(p/'RHEA_v55_Receipt_Key.bin').read_bytes();context=dict(context='v55/post-holdout-localization',purpose='semantic-diagnostics');js=p/'failure_localization_v55.json';enc=p/'failure_localization_v55.bin'
    if '--seal' in sys.argv:js.write_text(json.dumps(out,indent=2));enc.write_bytes(crypto.seal(raw,**context))
    assert canonical(json.loads(js.read_text()))==raw==crypto.open(enc.read_bytes(),**context);crypto.close();print(json.dumps(dict(stats=dict(stats),training_stratum=dict(training)),indent=2))
A.verify_receipts=diagnose
if '--verify' not in sys.argv:sys.argv.append('--verify')
A.main()
