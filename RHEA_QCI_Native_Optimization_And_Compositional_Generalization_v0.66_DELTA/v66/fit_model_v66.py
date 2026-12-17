"""Reproduce the frozen v0.66 supervised native PMR model in a new output folder.

This is intentionally create-only: never overwrites the delivered model,
parent model, receipt keys, or authenticated historical research artifacts.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import secrets
import sys
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = Path(os.environ.get('RHEA_RESTORED_ROOT', str(P.parent))).resolve()
sys.path[:0] = [str(P), str(ROOT/'v65_1'), str(ROOT/'v65'), str(ROOT/'v64')]
import evaluate_v64 as E


def reproduce(output_dir: Path, keyfile: Path):
    ctx, old, parent_model, parent_crypto = E.setup()
    from compositional_induction_v66 import fit, verify_model
    from typed_structure_v62 import canonical
    from semantic_investigation import core
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    try:
        for kind in ('training', 'negatives', 'unseen'):
            f = P / f'{kind}_v66.json'
            frozen = json.loads((P / f'{kind}_v66.freeze.json').read_text())
            if (hashlib.sha256(f.read_bytes()).hexdigest() != frozen['sha256'] or
                len(json.loads(f.read_text())) != frozen['count']):
                raise ValueError('Frozen training/contrast evidence differs: '+kind)
        examples = json.loads((P/'training_v66.json').read_text())
        negatives = json.loads((P/'negatives_v66.json').read_text())
        negatives.extend(json.loads((P/'unseen_v66.json').read_text()))
        model = fit(ctx[3], examples, negatives, core.gate)
        if not verify_model(model):
            raise ValueError('Native model evidence verification failed')
        original = json.loads((P/'model_v66.json').read_text())
        if model['model_id'] != original['model_id']:
            raise ValueError('Refitted model identity differs from frozen original')
        output_dir = output_dir.resolve()
        keyfile = keyfile.resolve()
        if output_dir == P or P in output_dir.parents or keyfile == P or P in keyfile.parents:
            raise ValueError('Do not write refit output inside immutable release directory')
        targets = [output_dir/'model_v66.json', output_dir/'model_v66.sealed.bin', keyfile]
        if any(path.exists() for path in targets):
            raise FileExistsError('Create-only refit requires unused output and private key paths')
        output_dir.mkdir(parents=True, exist_ok=True)
        keyfile.parent.mkdir(parents=True, exist_ok=True)
        key = secrets.token_bytes(32)
        fd = os.open(keyfile, os.O_CREAT|os.O_EXCL|os.O_WRONLY, 0o600)
        with os.fdopen(fd,'wb') as stream:
            stream.write(key)
            stream.flush()
            os.fsync(stream.fileno())
        crypto = RHEACryptoMethod()
        crypto._root = key
        try:
            raw = canonical(model)
            packet = crypto.seal(raw, context='v66/model/'+model['model_id'], purpose='semantic-model')
            if crypto.open(packet, context='v66/model/'+model['model_id'], purpose='semantic-model') != raw:
                raise AssertionError('Refit model authentication check failed')
            for path, content in ((targets[0], raw), (targets[1],packet)):
                fd = os.open(path, os.O_CREAT|os.O_EXCL|os.O_WRONLY, 0o600)
                with os.fdopen(fd, 'wb') as stream:
                    stream.write(content)
                    stream.flush()
                    os.fsync(stream.fileno())
        finally:
            crypto.close()
        print(json.dumps({'model_id':model['model_id'], 'native_rules':len(model['payload']['rules']),
                          'output_dir':str(output_dir), 'private_key_path':str(keyfile)}, indent=2))
    finally:
        parent_crypto.close()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out-dir', type=Path, required=True)
    ap.add_argument('--model-key-file', type=Path, required=True)
    args=ap.parse_args()
    import contextlib
    E.A.A.verify_receipts=lambda: reproduce(args.out_dir,args.model_key_file)
    sys.argv.append('--verify')
    with open(os.devnull,'w') as sink:
        with contextlib.redirect_stdout(sink):
            E.A.A.main()


if __name__=='__main__':
    main()
