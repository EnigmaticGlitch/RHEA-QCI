"""Fit an immutable native model. Never read prospective evaluation data."""
from pathlib import Path
import sys,json,os,contextlib,hashlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'v56'));sys.path.insert(0,str(P.parent/'v61'))
import audit_v56 as A

def main():
    from probe_v62 import configure
    from typed_structure_v62 import fit,verify_model,canonical
    from semantic_investigation import core
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    ctx=configure();examples=json.loads((P/'training_v62.json').read_text())
    negatives=json.loads((P/'negative_training_v62.json').read_text())
    model=fit(ctx[3],examples,core.gate,predecessor='215274477e996df910f24143abce4f9755708185319e986f6d77fb760e99eccf',negatives=negatives)
    verify_model(model,examples)
    name='model_v62.json';target=P/name
    if target.exists():raise FileExistsError('Model versions are immutable; choose a new working directory')
    target.write_text(json.dumps(model,indent=2,ensure_ascii=False))
    crypto=RHEACryptoMethod();key=P.parent/'RHEA_v62_Receipt_Key.bin'
    if key.exists():crypto._root=key.read_bytes()
    else:
        fd=os.open(key,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f:f.write(crypto._root)
    sealed=crypto.seal(canonical(model),context='v62/model/'+model['model_id'],purpose='semantic-model')
    assert crypto.open(sealed,context='v62/model/'+model['model_id'],purpose='semantic-model')==canonical(model)
    (P/'model_v62.sealed.bin').write_bytes(sealed);crypto.close()
    print(json.dumps(dict(model_id=model['model_id'],rules=len(model['payload']['rules']),training_examples=len(examples),rejected=model['payload']['rejected'])),file=sys.__stdout__,flush=True)
if __name__=='__main__':
    A.A.verify_receipts=main;sys.argv.append('--verify')
    with open(os.devnull,'w') as sink:
        with contextlib.redirect_stdout(sink):A.A.main()
