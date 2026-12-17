"""Offline bounded RHEA-QCI Level 0 CLI with encrypted epistemic workspace.

JSONL only. Goals are assigned by caller; no external actions are executed.
No model, interpreter or inherited authority file is rewritten.
"""
from __future__ import annotations
from pathlib import Path
import argparse, contextlib, json, os, secrets, stat, sys, tempfile
ROOT=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(ROOT/'v64'),str(ROOT/'v65')]


def new_key(path):
    p=Path(path)
    p.parent.mkdir(parents=True,exist_ok=True)
    flags=os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os,'O_NOFOLLOW'):flags|=os.O_NOFOLLOW
    fd=os.open(p,flags,stat.S_IRUSR|stat.S_IWUSR)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(secrets.token_bytes(32))
            f.flush();os.fsync(f.fileno())
    except BaseException:
        p.unlink(missing_ok=True)
        raise
    print(json.dumps({'status':'KEY_CREATED','path':str(p),'bytes':32,
                      'note':'Keep secret and offline; loss means workspace cannot be decrypted.'}),flush=True)


def validate(req):
    if not isinstance(req,dict) or set(req)-{'sentences','question','budget','goal'}:
        raise ValueError('unknown request fields')
    if req.get('goal','grounded_question')!='grounded_question':
        raise ValueError('only grounded_question goal supported')
    ss=req['sentences'];q=req['question'];budget=req.get('budget',4)
    if not isinstance(ss,list) or not all(type(s)==str for s in ss):raise ValueError('invalid sentences')
    if not isinstance(q,str) or not 0<len(q)<=2048:raise ValueError('invalid question')
    if len(ss)>256 or sum(map(len,ss))>24000:raise ValueError('context bounds')
    if type(budget)!=int or not 0<=budget<=4:raise ValueError('budget bounds')
    return ss,q,budget


def execute(args,stream):
    import evaluate_v64 as E
    from epistemic_workspace_v65 import EpistemicWorkspace,IntegrityError
    from probe_v64 import answer as parent_answer
    from probe_v65 import answer as lexical_answer
    from level_zero_controller_v61 import LevelZeroController
    from cli_v64 import adapt
    ctx,old,model,crypto=E.setup()
    control=LevelZeroController()
    with EpistemicWorkspace(args.db,Path(args.key_file).read_bytes(),args.scope) as workspace:
        for turn,line in enumerate(stream):
            if turn>=128:break
            try:
                if len(line.encode('utf-8'))>60000:raise ValueError('input byte bound')
                ss,q,budget=validate(json.loads(line))
                with open(os.devnull,'w') as sink,contextlib.redirect_stdout(sink):
                    prior,_,_=parent_answer(ss,q,ctx,old,model,budget=budget)
                    result,diagnostics=lexical_answer(ss,q,ctx,old,model,workspace,budget=budget)
                raw_state={'state':diagnostics.get('parent_state') or 'UNKNOWN',
                           'ambiguities':[],'hypotheses':[]}
                decision=control.step(ss,q,prior,result,adapt(raw_state))
                assert control.verify()
                output={'turn':decision.turn,'action':decision.action,
                        'answer':decision.answer,'citation':decision.citation,
                        'authority':decision.authority,'reason':decision.reason,
                        'lexical_action':diagnostics.get('action'),
                        'learned':diagnostics.get('learned'),
                        'epistemic_head':workspace.verify()['head'],
                        'session_state_hash':decision.digest}
            except (ValueError,KeyError,TypeError,json.JSONDecodeError,IntegrityError) as e:
                output={'turn':turn,'action':'REJECT_INPUT','error':type(e).__name__,
                        'message':str(e)[:128]}
            print(json.dumps(output,ensure_ascii=False),file=sys.__stdout__,flush=True)
    crypto.close()


def bootstrap(args,stream):
    # Restore the inherited interpreter and native PMR runtime before imports
    # or work; this is the original v0.56 research bootstrapping pathway.
    import evaluate_v64 as E
    E.A.A.verify_receipts=lambda:execute(args,stream)
    sys.argv.append('--verify')
    with open(os.devnull,'w') as sink,contextlib.redirect_stdout(sink):
        E.A.A.main()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db',help='Persistent encrypted SQLite file')
    p.add_argument('--key-file',required=False,help='32-byte offline secret file')
    p.add_argument('--scope',help='Exact document/scope identity for binding')
    p.add_argument('--init-key',action='store_true',help='Create a new key file and exit')
    p.add_argument('--demo',action='store_true',help='Demonstrate a locally sealed temporary workspace')
    args=p.parse_args()
    if args.init_key:
        if not args.key_file:raise SystemExit('--init-key requires --key-file')
        new_key(args.key_file);return
    if args.demo:
        with tempfile.TemporaryDirectory(prefix='rhea_v65_demo_') as d:
            args.db=str(Path(d)/'workspace.sqlite');args.key_file=str(Path(d)/'key.bin');args.scope='synthetic-demo'
            new_key(args.key_file)
            fact='The amber bridge was inspected February 4, 1962.'
            defn='For this record, "checked" means "inspected".'
            withdrawal='For this record, the definition of "checked" is withdrawn.'
            requests=[dict(sentences=[fact,defn],question='When was the amber bridge checked?'),
                      dict(sentences=[fact],question='When was the amber bridge checked?'),
                      dict(sentences=[fact,withdrawal],question='When was the amber bridge checked?'),
                      dict(sentences=[fact,defn],question='When was the amber bridge checked?')]
            bootstrap(args,map(json.dumps,requests))
        return
    if not all((args.db,args.key_file,args.scope)):
        raise SystemExit('--db, --key-file, and --scope required (or use --demo)')
    bootstrap(args,sys.stdin)

if __name__=='__main__':main()
