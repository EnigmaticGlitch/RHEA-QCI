"""Read-only causal intervention: compound delimiter ownership.
Temporarily tests a new separator rule on already-scored development prose;
frozen v55 engine/rules/data not overwritten. Not an independent holdout.
"""
import audit_v55 as A
import pathlib,json,re,sys,copy,hashlib
from dataclasses import asdict

def run():
    import clause_event_ownership as M,temporal_alignment as T,semantic_normalization as N,operator_induction as O,clause_anchoring as C,relational_induction as R,semantic_induction as I
    from segmented_substrate import canonical
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    p=A.ROOT;root=pathlib.Path.cwd();rd=lambda n:json.loads((p/n).read_text());model=rd('induced_rules_v55.json')
    I.BOOK=tuple(I.Rule(**dict(r,q=tuple(r['q']),s=tuple(r['s']),evidence=tuple(r['evidence']))) for r in model['rules']);R.BOOK=tuple(R.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model['relational_rules']);C.BOOK=tuple(C.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model['clause_rules']);O.BOOK=tuple(O.Learned(**dict(r,supports=tuple(r['supports']))) for r in model['operator_rules']);N.BOOK=tuple(N.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model['normalization_rules']);T.BOOK=tuple(T.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model['temporal_alignment_rules']);M.BOOK=tuple(M.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in model['clause_event_ownership_rules'])
    original=M.SEP;modified=re.compile(r'(?:,\s*(?:and|but)\s+|;\s*(?:(?:and|but)\s+)?|\s+(?:and|but)\s+)',re.I)
    cases=rd('natural_challenge_v55.json'); positives=[r for r in cases if r['source_rank']==10];cases=positives[:]
    # Additional controlled contrastive punctuation cases. Explicitly contrast
    # standalone compound markers, dates, actors, negated sibling and global guard.
    s='In 1931, the Aster Society built the gallery; but in 1942, the Kiva Trust repaired the archive.'
    for i,(text,q,a) in enumerate([(s,'When did the Aster Society build the gallery?','1931'),(s,'When did the Kiva Trust repair the archive?','1942'),(s,'When did the Aster Society repair the archive?',None),(s,'When did the Kiva Trust build the gallery?',None),(s.replace('repaired','did not repair'),'When did the Kiva Trust repair the archive?',None),('If '+s,'When did the Kiva Trust repair the archive?',None),(s.replace('; but','; and'),'When did the Kiva Trust repair the archive?','1942'),(s.replace('; but',';'),'When did the Kiva Trust repair the archive?','1942'),(s.replace('; but in 1942, the Kiva Trust repaired the archive',' and the archive'),'When did the Aster Society repair the archive?',None)]):
        cases.append(dict(id=f'punctuation-{i}',sentences=[text],question=q,accepted=[[a,0]] if a else [],origin='controlled'))
    groups=[('natural_development',0,len(positives)),('controlled_delimiter',len(positives),len(cases))]
    a=len(cases)
    for f,ss,q,v,g in rd('ownership_cases_v55.json'):
        cases.append(dict(id=f'v55-control-{f}',sentences=ss,question=q,accepted=[[v,i] for i in g] if v is not None else [],origin='v55-controlled-replay'))
    groups.append(('v55_control_replay',a,len(cases)))
    a=len(cases);cases.extend(rd('external_holdout_v55.json'));groups.append(('v55_exhausted_human_positives',a,len(cases)))
    a=len(cases);cases.extend(rd('recovered_negative_holdout_v55.json'));groups.append(('v55_recovered_negatives',a,len(cases)))
    a=len(cases);cases.extend(x for x in rd('natural_challenge_v55.json') if x['source_rank']!=10);groups.append(('other_natural_challenge',a,len(cases)))
    def detail(e,rx):
        M.SEP=rx;ss,q=e['sentences'],e['question'];ps,ws,_,work=M.proposals(ss,q,{r.key for r in M.BOOK});r=M.answer(root,ss,q);a=e['accepted'];return dict(answer=r['answer'],citation=r['citation'],correct=[r['answer'],r['citation']] in a if a else r['answer'] is None,reason=r['reason'],compounds=work['compounds'],raw_matches=sum(w['compound'] for w in ws),partitions=work['partitions'])
    rows=[]
    for e in cases:
        before=detail(e,original);after=detail(e,modified);rows.append(dict(case=e,before=before,after=after))
    M.SEP=original
    out=dict(original_separator=original.pattern,experimental_separator=modified.pattern,rows=rows,summary={})
    for label,lo,hi in groups:
        group=rows[lo:hi]
        pos=[r for r in group if r['case']['accepted']];neg=[r for r in group if not r['case']['accepted']];out['summary'][label]=dict(total=len(group),positive=len(pos),negative=len(neg),before_correct=sum(r['before']['correct'] for r in group),after_correct=sum(r['after']['correct'] for r in group),before_cited=sum(r['before']['correct'] for r in pos),after_cited=sum(r['after']['correct'] for r in pos),before_unsupported=sum(r['before']['answer'] is not None for r in neg),after_unsupported=sum(r['after']['answer'] is not None for r in neg),lost=sum(r['before']['correct'] and not r['after']['correct'] for r in group))
    raw=canonical(out);crypto=RHEACryptoMethod();crypto._root=(p/'RHEA_v55_Receipt_Key.bin').read_bytes();args=dict(context='v55/v56-delimiter-pilot',purpose='semantic-diagnostics');j=p/'atomic_delimiter_pilot_v56.json';b=p/'atomic_delimiter_pilot_v56.bin'
    if '--seal' in sys.argv:j.write_text(json.dumps(out,indent=2));b.write_bytes(crypto.seal(raw,**args))
    assert crypto.open(b.read_bytes(),**args)==raw==canonical(rd(j.name));crypto.close();print(json.dumps(out['summary'],indent=2))
A.verify_receipts=run
if '--verify' not in sys.argv:sys.argv.append('--verify')
A.main()
