from tempfile import TemporaryDirectory
from rhea_ucm.language.rhea_interpreter import RHEAInterpreter

def run():
    collisions=[]
    for value in [-.2,.2]:
        with TemporaryDirectory() as d:
            vm=RHEAInterpreter(log_dir=d)
            collisions.append(vm.execute(f'Δ({value},0)'))
    assert collisions==[.2,.2]
    with TemporaryDirectory() as d:
        vm=RHEAInterpreter(log_dir=d)
        vm.execute('Δ(1,0)')
        vm.save_state()
        restarted=RHEAInterpreter(log_dir=d)
        live=vm.execute('Δ(0.2,0)')
        replay=restarted.execute('Δ(0.2,0)')
        return dict(delta_outputs=collisions,live_delta=live,restart_delta=replay,
                    live_trust=vm.state.τ,restart_trust=restarted.state.τ)
if __name__=='__main__':
    print(run())
