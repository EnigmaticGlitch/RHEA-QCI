"""Verify v60 receipts and results without scoring a holdout again."""
from __future__ import annotations
import hashlib,json,pathlib,sys,collections
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
BATCHES=[('regression',0,1200),('regression',1200,2400),('regression',2400,3500),('regression',3500,4518),('controlled',0,166),('exposed_natural',0,25),('frozen_holdout',0,37)]

def main():
    from segmented_substrate import canonical
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from cryptography.exceptions import InvalidTag
    code_sha=hashlib.sha256((P/'referent_proposition_v60.py').read_bytes()).hexdigest()
    adapter_sha=hashlib.sha256((P/'probe_v60.py').read_bytes()).hexdigest()
    key=P.parent/'RHEA_v60_Receipt_Key.bin';assert key.exists() and key.stat().st_size==32
    c=RHEACryptoMethod();c._root=key.read_bytes()
    stats=collections.defaultdict(lambda:dict(total=0,correct_before=0,correct_after=0,gained=0,lost=0,changed=0,wrong_new=[]))
    seen=set();all_packets=0;checks=0;files={};first=None
    for mode,lo,hi in BATCHES:
        stem=f'{mode}_{lo:04d}_{hi:04d}'
        paths=[P/'runs_v60'/f'{stem}.{suffix}' for suffix in ('json','sealed.json','summary.json')]
        assert all(x.exists() for x in paths),paths
        rows=json.loads(paths[0].read_text());packets=json.loads(paths[1].read_text());summ=json.loads(paths[2].read_text())
        assert len(rows)==len(packets)==summ['receipts']==hi-lo
        assert summ['code_sha256']==code_sha and summ['adapter_sha256']==adapter_sha
        for row,packet in zip(rows,packets):
            i=row['index'];assert lo<=i<hi
            assert row['code_sha256']==code_sha and row['adapter_sha256']==adapter_sha
            content=canonical(row);raw=bytes.fromhex(packet);ctx=f'v60/{mode}/{i}'
            assert c.open(raw,context=ctx,purpose='semantic-audit')==content
            if first is None:first=(raw,ctx)
            if mode=='regression':assert i not in seen;seen.add(i)
            if row['answer'] is not None:assert row['native_authority'] is True
            s=stats[mode]
            s['total']+=1;s['correct_before']+=bool(row['correct_before']);s['correct_after']+=bool(row['correct_after']);s['gained']+=bool(not row['correct_before'] and row['correct_after']);s['lost']+=bool(row['correct_before'] and not row['correct_after']);s['changed']+=bool(row['changed'])
            if row['changed'] and row['answer'] is not None and not row['correct_after']:s['wrong_new'].append(i)
            all_packets+=1
        s=stats[mode]
        assert summ['lost']==sum(r['correct_before'] and not r['correct_after'] for r in rows)
        assert not summ['new_unsupported'] and not summ['new_wrong_outputs']
        for path in paths:files[str(path.relative_to(P))]=hashlib.sha256(path.read_bytes()).hexdigest()
    assert len(seen)==4518
    assert all(s['lost']==0 and not s['wrong_new'] for s in stats.values())
    raw,ctx=first
    bad=bytearray(raw);bad[-1]^=1
    for packet,context,purpose in ((bytes(bad),ctx,'semantic-audit'),(raw,ctx+'/wrong','semantic-audit'),(raw,ctx,'different-purpose')):
        try:c.open(packet,context=context,purpose=purpose)
        except InvalidTag:checks+=1
        else:raise AssertionError('forged packet accepted')
    assert checks==3
    c.close()
    freeze=json.loads((P/'holdout_freeze_v60.json').read_text())
    assert hashlib.sha256((P/'holdout_v60.json').read_bytes()).hexdigest()==freeze['sha256']
    from time import strftime,gmtime
    report=dict(status='authenticated',verified_at_utc=strftime('%Y-%m-%dT%H:%M:%SZ',gmtime()),source_sha256=code_sha,adapter_sha256=adapter_sha,verified_receipts=all_packets,source_regression_unique=len(seen),authentication_negative_tests=checks,holdout_sha256=freeze['sha256'],stats=dict(stats),file_hashes=files)
    (P/'verification_v60.json').write_text(json.dumps(report,indent=2))
    print('VERIFIED',all_packets,'receipts',dict(stats),'tamper/wrong context/wrong purpose',checks,flush=True)
if __name__=='__main__':
    A.A.verify_receipts=main;sys.argv.append('--verify');A.A.main()
