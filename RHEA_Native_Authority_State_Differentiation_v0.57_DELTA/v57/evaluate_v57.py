"""Reproducible, read-only v0.57 test; v0.55/v0.56 evidence is immutable."""
import sys,json,pathlib,time,hashlib,collections,os,statistics
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
from authority_state_v57 import classify,OutputLedger,State,Cause

def dump(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False))

def run():
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from segmented_substrate import canonical
    import contextual_evidence as E,temporal_alignment as T,relational_induction as R
    N,M,modes,root=A.setup();m=modes['qualified']
    m.BOOK=tuple(m.Rule(**dict(r,key=tuple(r['key']),supports=tuple(r['supports']))) for r in A.read('variant_rulebooks_v56.json')['qualified']['rules'])
    def eng(ss,q,prompt=None):
        base=M.answer_prompt(root,prompt) if prompt else M.answer(root,ss,q)
        if prompt:
            try:ss,q=N.core.split_prompt(prompt)
            except ValueError:return base,base,ss,q
        selected=N.apply(root,m,ss,q,base)
        return base,selected,ss,q
    def cls(ss,q,base,selected,strict=True):
        return classify(ss,q,base,selected,bounds=E.bounds,graph=E.graph,frames=T.frames,morph=R.morph,plans=T.qplans,align=T.align,strict_veto=strict)
    curated=[]
    for x in json.loads((P/'controls_v57.json').read_text()):
        base,selected,ss,q=eng(x['sentences'],x['question'])
        state=cls(ss,q,base,selected)
        # Deliberately overbroad lexical-veto control (should be rejected).
        broad=selected['answer']
        if selected['citation'] is not None and any(('did not' in s.lower() or 'that date was wrong' in s.lower()) for s in ss[selected['citation']+1:]):broad=None
        expected=x['expected']
        curated.append(dict(id=x['id'],expected=expected,base=selected['answer'],strict=state.answer,broad=broad,
            native_citation=selected['citation'],strict_citation=state.citation,
            state=state.state.value,cause=state.cause.value,roots=list(state.native_roots),hazards=list(state.hazards),
            correct_base=(selected['answer']==expected and selected['citation']==x['citation']),
            correct_strict=(state.answer==expected and state.citation==x['citation']),
            correct_broad=(broad==expected)))
    # Stateful correction/re-evaluation: previous authority cannot resurrect.
    ledger=OutputLedger()
    sentences=['The Aster Society built the gallery in 1931.']
    question='When did the Aster Society build the gallery?'
    transactions=[]
    for addition in (None,'That date was wrong.','The correct date was 1942.'):
        if addition:sentences.append(addition)
        base,selected,ss,q=eng(sentences,question)
        stat=cls(ss,q,base,selected);decision=ledger.append(stat)
        transactions.append(dict(addition=addition,selected=selected['answer'],state=decision.state.value,answer=decision.answer,citation=decision.citation,ledger_hash=decision.ledger_hash,parents_match=decision.parents_match))
    assert ledger.verify()==3
    assert [r['state'] for r in transactions]==['PROOF_READY','AUTHORITY_REVOKED','AUTHORITY_REVOKED'],transactions
    assert [r['answer'] for r in transactions]==['1931',None,None],transactions
    if '--curated-only' in sys.argv:
        dump(P/'curated_v57.json',curated)
        dump(P/'session_v57.json',transactions)
        print('CURATED',json.dumps({'base':sum(z['correct_base'] for z in curated),'strict':sum(z['correct_strict'] for z in curated),'broad':sum(z['correct_broad'] for z in curated),'records':len(curated),'session':transactions},indent=2),flush=True)
        return
    # Full frozen replay: re-execute inference, compare exact answer/citation,
    # then evaluate the typed safeguard. Do not use expected labels for fitting.
    ref=A.read('replay_v56.json');rows=[];crypto=RHEACryptoMethod();packets=[]
    indices=json.loads((P/'screen_v57.json').read_text())['live_replay_indices'] if '--bounded' in sys.argv else list(range(len(ref)))
    key_path=P.parent/'RHEA_v57_Receipt_Key.bin';key_path.write_bytes(crypto._root);os.chmod(key_path,0o600)
    for i in indices:
        x=ref[i]
        c=x['case'];base,selected,ss,q=eng(c['sentences'],c['question'],c.get('prompt'))
        assert (selected['answer'],selected['citation'])==(x['selected']['answer'],x['selected']['citation']),(i,c['id'])
        a=cls(ss,q,base,selected)
        changed=(a.answer,a.citation)!=(selected['answer'],selected['citation'])
        gold=c.get('accepted')
        if gold is not None:correct=([a.answer,a.citation] in gold if gold else a.answer is None)
        else:correct=(a.answer==c['expected'] and (c.get('gold') is None or a.citation in c['gold']))
        row=dict(index=i,family=c['family'],id=c['id'],state=a.state.value,cause=a.cause.value,answer=a.answer,citation=a.citation,
                 native_roots=list(a.native_roots),parents_match=a.parents_match,source_sha256=a.source_sha256,
                 changed=changed,correct=correct,previous_correct=x['selected']['correct'],
                 expected=c['expected'] if c['expected'] is None else '<redacted-in-result>',hazards=list(a.hazards))
        rows.append(row)
        packet=crypto.seal(canonical(row),context=f'v57/{i}',purpose='semantic-audit')
        assert crypto.open(packet,context=f'v57/{i}',purpose='semantic-audit')==canonical(row)
        packets.append(packet.hex())
        if (i+1)%1000==0:print('v57 audited',i+1,flush=True)
    crypto.close()
    counts=collections.Counter(r['state'] for r in rows)
    deltas=[r for r in rows if r['changed']]
    lost=[r for r in rows if r['previous_correct'] and not r['correct']]
    unsupported=[r for r in rows if r['expected'] is None and r['answer'] is not None]
    summary=dict(cached_authenticated_total=len(ref),live_replay_requested=len(indices),parent_sha256=A.read('selected_manifest_v56.json')['parent_sha256'],
       v56_archive_sha256=hashlib.sha256((P.parent.parent/'RHEA_Native_Atomic_Event_Formation_v0.56.zip').read_bytes()).hexdigest() if (P.parent.parent/'RHEA_Native_Atomic_Event_Formation_v0.56.zip').exists() else None,
       live_replay_tested=len(rows),v56_exact_reproduced=len(rows),typed_states=dict(counts),
       changed=len(deltas),lost=len(lost),unsupported=len(unsupported),
       changed_records=deltas[:25],lost_records=lost[:25],unsupported_records=unsupported[:25],
       curated_total=len(curated),curated_v56_correct=sum(z['correct_base'] for z in curated),
       curated_strict_correct=sum(z['correct_strict'] for z in curated),
       curated_broad_correct=sum(z['correct_broad'] for z in curated),
       session_three_steps=transactions,receipts=len(packets),
       crypto_context='v57/<index>',crypto_purpose='semantic-audit',
       fresh_correct=sum(z['correct'] for z in rows if z['family']=='fresh-human'),
       full_generalization_claim=False)
    dump(P/'summary_v57.json',summary)
    dump(P/'curated_v57.json',curated)
    dump(P/'replay_v57.json',rows)
    dump(P/'receipts_v57.json',packets)
    print('SUMMARY',json.dumps({k:v for k,v in summary.items() if k not in ('changed_records','lost_records','unsupported_records')},indent=2),flush=True)

if __name__=='__main__':
    A.A.verify_receipts=run
    sys.argv.append('--verify')
    A.A.main()
