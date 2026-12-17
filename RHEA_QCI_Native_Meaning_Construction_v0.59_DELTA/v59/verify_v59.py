"""Read-only authenticated decision receipt verification for v58 and v59.

Do not copy the 32-byte keys into an archive; retain their separate paths.
An AES-GCM InvalidTag must be raised for altered bytes and wrong contexts.
"""
from __future__ import annotations
import hashlib,json,pathlib,sys,collections
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'v56'))
import audit_v56 as A
BATCHES={
  'v58':[('regression',0,1000),('regression',1000,2200),('regression',2200,3400),('regression',3400,4518),('development',0,76),('natural',0,38),('exhausted',0,40)],
  'v59':[('regression',0,1000),('regression',1000,2200),('regression',2200,2800),('regression',2800,3400),('regression',3400,4518),('controlled',0,24),('dev_old_natural',0,38),('new_holdout',0,25),('exhausted',0,40)]
}

def verify():
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from segmented_substrate import canonical
    from cryptography.exceptions import InvalidTag
    source_hash={
      'v58':hashlib.sha256((P.parent/'v58/native_meaning_graph_v58.py').read_bytes()).hexdigest(),
      'v59':hashlib.sha256((P/'compositional_span_v59.py').read_bytes()).hexdigest()
    }
    manifest={}
    for version,batches in BATCHES.items():
        key=P.parent/f'RHEA_{version}_Receipt_Key.bin'
        assert key.stat().st_size==32
        c=RHEACryptoMethod();c._root=key.read_bytes()
        seen=set();packets_count=0;good=0;gained=0;lost=0;newbad=[];file_hashes={}
        first_packet=None;first_context=None
        for mode,lo,hi in batches:
            stem=f'{mode}_{lo:04d}_{hi:04d}';dd=P.parent/version/('runs_'+version)
            rowpath=dd/(stem+'.json');packetpath=dd/(stem+'.sealed.json');summarypath=dd/(stem+'.summary.json')
            rows=json.loads(rowpath.read_text());packets=json.loads(packetpath.read_text());summ=json.loads(summarypath.read_text())
            assert len(rows)==len(packets)==summ['receipt_count']==hi-lo,(version,stem,'counts')
            assert summ['code_sha256']==source_hash[version],(version,stem,'version hash mismatch')
            assert summ['start']==lo and summ['stop']==hi
            assert summ.get('lost')==sum(r['correct_before'] and not r['correct_after'] for r in rows)
            assert summ.get('gained')==sum(not r['correct_before'] and r['correct_after'] for r in rows)
            for row,packet in zip(rows,packets):
                i=row['index']; assert lo<=i<hi and row['code_sha256' if version=='v59' else 'compiler_sha256']==source_hash[version]
                context=f'{version}/{mode}/{i}'
                raw=bytes.fromhex(packet)
                assert c.open(raw,context=context,purpose='semantic-audit')==canonical(row),(version,stem,i)
                if first_packet is None:first_packet=raw;first_context=context
                if row['answer'] is not None:assert row['native_authority']
                if row['changed'] and row['answer'] is not None and not row['correct_after']:newbad.append((stem,i))
                packets_count+=1;good+=bool(row['correct_after']);lost+=bool(row['correct_before'] and not row['correct_after']);gained+=bool(not row['correct_before'] and row['correct_after'])
            for path in (rowpath,packetpath,summarypath):file_hashes[str(path.relative_to(P.parent))]=hashlib.sha256(path.read_bytes()).hexdigest()
            if mode=='regression':
                for r in rows: assert r['index'] not in seen;seen.add(r['index'])
        assert len(seen)==4518,(version,len(seen))
        checks=0
        bad=bytearray(first_packet);bad[-1]^=1
        for ciphertext,ctx in ((bytes(bad),first_context),(first_packet,first_context+'-wrong')):
            try:c.open(ciphertext,context=ctx,purpose='semantic-audit')
            except InvalidTag:checks+=1
            else:raise AssertionError((version,'forged packet accepted'))
        assert checks==2 and not newbad
        c.close()
        manifest[version]=dict(code_sha256=source_hash[version],receipts=packets_count,correct=good,gained=gained,lost=lost,authentication_negatives=checks,files_sha256=file_hashes)
        print('VERIFIED',version,packets_count,'receipts','correct',good,'gains',gained,'lost',lost,'tamper_checks',checks,flush=True)
    return manifest

if __name__=='__main__':
    def run():
        d=verify();(P/'authentication_v59.json').write_text(json.dumps(d,indent=2));print('SUCCESS')
    A.A.verify_receipts=run
    sys.argv.append('--verify')
    A.A.main()
