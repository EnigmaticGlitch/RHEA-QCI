import json
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from controller import run,RHEAInterpreter
from alpha_language import AlphaInterpreter
import verify
import reversible_v11 as source

result=run()
assert result['live_delta']==result['restart_delta']==1.2
assert result['live_trust']==result['restart_trust']
with TemporaryDirectory() as d:
    vm=RHEAInterpreter(log_dir=d)
    vm.execute('Ψ(1)')
    vm.save_state()
    path=Path(vm.state_file)
    saved=json.loads(path.read_text())
    del saved['_grammar_state']
    path.write_text(json.dumps(saved))
    restored=RHEAInterpreter(log_dir=d)
    assert restored.state.Ψ==vm.state.Ψ and restored.execute('Δ')==0
print('Non-bijective controller',result,'legacy checkpoint passed')
for mode,dims,entropy in [('binary',(2,2,2),.58),('ternary',(3,3,5),1.),('pentary',(5,5,5),1.)]:
    verify.verify(mode,dims,entropy)
    vm=AlphaInterpreter()
    for state in product(*(range(n) for n in dims)):
        def command(reverse,coordinates):
            return f"lambda:{mode}:{reverse}:"+','.join(map(str,coordinates))
        output=vm.execute(command('false',state))
        assert output==getattr(source,mode+'_forward')(*state)
        assert vm.execute(command('true',output))==state
    before=vm.status()
    for bad in ['lambda:binary:false:0,0,2','lambda:unknown:false:0,0,0','lambda:ternary:false:0,1','lambda:binary:maybe:0,0,0']:
        try:
            vm.execute(bad)
        except ValueError:
            assert before==vm.status()
        else:
            raise AssertionError(bad)
    print('Text round trips passed',mode,vm.status())
