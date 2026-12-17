"""Authenticate the post-holdout read-only diagnostic artifact using the native kit."""
import json,sys
import audit_v53 as audit

def check():
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from segmented_substrate import canonical
    crypto=RHEACryptoMethod()
    crypto._root=(audit.ROOT/'RHEA_v53_Receipt_Key.bin').read_bytes()
    raw=canonical(json.loads((audit.ROOT/'failure_localization_v53.json').read_text()))
    packet=audit.ROOT/'failure_localization_v53.bin'
    args=dict(context='v53/post-holdout-localization',purpose='semantic-diagnostics')
    if '--seal' in sys.argv:
        packet.write_bytes(crypto.seal(raw,**args))
    assert crypto.open(packet.read_bytes(),**args)==raw
    print('Authenticated post-holdout diagnostic')

audit.verify_receipts=check
if '--verify' not in sys.argv:sys.argv.append('--verify')
audit.main()
