"""Native trust spine scope audit; candidate opt-in scope + authenticated ingress."""
import contextlib,difflib,hashlib,io,json,math,os,pathlib,subprocess,sys,tempfile,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
H19='0943efd57f872e5b9c76e9349e33392d991c385ab2a41169dd49eef9c8867c9f'
H14='0e59e6ddaa6c5b0fe27aeaa77a067c0d73d072aeeca38678b4c82c2b17055c91'
def member(data,name):
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(name)
def patch(root):
    def r(s,a,b):
        assert s.count(a)==1,a
        return s.replace(a,b)
    for name in ('memory_manager','adaptive_behavior_engine'):
        p=root/'rhea_ucm/utils'/ (name+'.py');old=p.read_text();s=old
        if name=='memory_manager':
            s=r(s,'class MemoryManager:\n    def __init__(self):','class MemoryManager:\n    def __init__(self, *, entity_id=None, coupled_entities=()):')
            s=r(s,'        self._bus_subscription_name = "memory_manager"','''        self.entity_id = entity_id
        self.coupled_entities = frozenset(coupled_entities)
        self._bus_subscription_name = "memory_manager" if entity_id is None else "memory_manager." + __import__("uuid").uuid4().hex''')
            s=r(s,'                entity_id="memory",','                entity_id=self.entity_id if self.entity_id is not None else "memory",')
            s=r(s,'            if frame.source.startswith("memory_manager"):\n                return','''            if frame.source.startswith("memory_manager"):
                return
            if self.entity_id is not None and frame.entity_id not in ({self.entity_id} | self.coupled_entities):
                return''')
        else:
            s=r(s,'def __init__(self, log_dir: str = "logs", shared_qmf: Optional[QuantumMemoryFabric] = None):','def __init__(self, log_dir: str = "logs", shared_qmf: Optional[QuantumMemoryFabric] = None, *, entity_id=None, coupled_entities=()):')
            s=r(s,'        self.last_entity = "global"','        self.last_entity = entity_id if entity_id is not None else "global"')
            s=r(s,'        self._bus_name = "adaptive_behavior_engine"','''        self.entity_id = entity_id
        self.coupled_entities = frozenset(coupled_entities)
        self._bus_name = "adaptive_behavior_engine" if entity_id is None else "adaptive_behavior_engine." + __import__("uuid").uuid4().hex''')
            s=r(s,'            if frame.source.startswith("adaptive_behavior_engine"):\n                return','''            if frame.source.startswith("adaptive_behavior_engine"):
                return
            if self.entity_id is not None and frame.entity_id not in ({self.entity_id} | self.coupled_entities):
                return''')
            s=r(s,'        Canonical trust-processing entry point for unified callers.\n        """\n        with self._lock:\n            psi = self._sanitize_scalar(psi, 0.0)','''        Canonical trust-processing entry point for unified callers.
        """
        if self.entity_id is not None and entity_id != self.entity_id:
            raise ValueError("Scoped behavior engine cannot process another entity")
        with self._lock:
            psi = self._sanitize_scalar(psi, 0.0)''')
        p.write_text(s)
        yield ''.join(difflib.unified_diff(old.splitlines(True),s.splitlines(True),fromfile='a/'+str(p.relative_to(root)),tofile='b/'+str(p.relative_to(root))))
def child(mode,root):
    root=pathlib.Path(root);os.chdir(root);sys.path.insert(0,str(root));sys.path.insert(1,str(ROOT))
    from rhea_ucm.utils.core.trust_propagation import TrustPropagationBus,TrustStateFrame,trust_bus
    from rhea_ucm.utils.memory_manager import MemoryManager
    from rhea_ucm.utils.adaptive_behavior_engine import AdaptiveBehaviorEngine
    from rhea_ucm.utils.core.recursive_memory import RecursiveMemory
    from rhea_ucm.utils.core.rhea_crypto_method import RHEACryptoMethod
    from cryptography.exceptions import InvalidTag
    from context_ingress import ContextIngress
    result={};auth=0
    c=RHEACryptoMethod()
    def receipt(row):
        nonlocal auth
        raw=json.dumps(row,allow_nan=False,sort_keys=True).encode();r=c.seal(raw,context=mode,purpose='v20')
        assert c.open(r,context=mode,purpose='v20')==raw;auth+=1
    def make(e,parent=()):
        kw=dict(entity_id=e,coupled_entities=parent) if mode=='candidate' else {}
        m=MemoryManager(**kw);a=AdaptiveBehaviorEngine(log_dir=str(root/'logs'),shared_qmf=m.enclave,**kw)
        r=RecursiveMemory(entity_id=e,coupled_entities=parent)
        return m,a,r
    def clean(items):
        for m,a,r in items:a.close();m.close();r.close();m.enclave.clear_memory()
    def snap(o):
        m,a,r=o
        return dict(learning=a.get_learning_rate(),external=a._external_trust,keys=m.enclave.get_key_version_count(),trust_history=len(m.trust_history),corrections=len(r.corrective_trace),memory=list(r.memory))
    cases=[]
    for source_entity in ('A','B','parent','other'):
        trust_bus.reset_all(); A=make('A',('parent',)); B=make('B')
        try:
            A[2].store(.3);B[2].store(.9)
            # Fresh baseline observations have already propagated; isolate tested event.
            for m,a,r in (A,B):
                m._last_external_reseal_ts=0.;a._last_external_reseal_ts=0.
            before=[snap(A),snap(B)]
            count=len(trust_bus.list_subscribers())
            ingress=ContextIngress(trust_bus)
            key=ingress.register('test-producer',source_entity,'external-test')
            frame=TrustStateFrame(source='external-test',entity_id=source_entity,trust=.1,entropy=.2,delta=.2,glyph='☣')
            ingress.accept('test-producer',ingress.encode(key,'test-producer',0,0,frame));ingress.close()
            after=[snap(A),snap(B)]
            row=dict(entity=source_entity,subscribers=count,before=before,after=after);cases.append(row);receipt(row)
        finally:clean((A,B))
    result['scope']=cases
    trust_bus.reset_all();A=make('A');B=make('B')
    try:
        try:A[1].process_signal('B',.3,.1,.3);wrong=True
        except ValueError:wrong=False
        A[1].close();A[0].close();A[2].close()
        row=dict(wrong_entity_process_allowed=wrong,remaining_subscribers=len(trust_bus.list_subscribers()),expected_B_subscribers=3)
        result['lifecycle']=row;receipt(row)
    finally:clean((A,B))
    # A single instance shows unrelated collapse in original even without name collision.
    trust_bus.reset_all();A=make('A',('parent',))
    try:
        A[2].store(.3);A[0]._last_external_reseal_ts=0;A[1]._last_external_reseal_ts=0
        before=snap(A);trust_bus.publish(TrustStateFrame(source='external-test',entity_id='other',trust=.1,glyph='☣'));after=snap(A)
        result['single_unrelated']=dict(before=before,after=after);receipt(result['single_unrelated'])
    finally:clean((A,))
    # Source spoof, mutable frame and metadata suppression remain native bus defects.
    bus=TrustPropagationBus(duplicate_window_s=100)
    bus.publish(TrustStateFrame(source='claimed-authority',entity_id='A',trust=.9,metadata={'evidence':'one'}))
    bus.publish(TrustStateFrame(source='claimed-authority',entity_id='A',trust=.9,metadata={'evidence':'two'}))
    bus.publish(TrustStateFrame(source='other',entity_id='B',trust=.2))
    bus.publish(TrustStateFrame(source='claimed-authority',entity_id='A',trust=.9,metadata={'evidence':'one'}))
    f=bus.get_latest_entity('A');f.trust=.123
    result['native_bus']=dict(count=bus.get_diagnostics()['publish_count'],duplicate_drops=bus.get_diagnostics()['dropped_duplicates'],mutable_history=bus.get_latest_entity('A').trust,metadata=bus.get_recent_for_entity('A')[-1].metadata);receipt(result['native_bus'])
    bus=TrustPropagationBus()
    bus.publish(TrustStateFrame(source='clock-A',entity_id='A',trust=.8,entropy=.2))
    bus.publish(TrustStateFrame(source='clock-B',entity_id='B',trust=.2,entropy=.8))
    def ratio(r):return 1+math.log1p(-r['trust'])/math.log1p(r['entropy'])
    row={k:dict(trust=r['trust'],entropy=r['entropy'],ratio=ratio(r)) for k,r in [('A',bus.aggregate_for_entity('A')),('B',bus.aggregate_for_entity('B')),('global',bus.aggregate())]}
    assert row['A']['ratio']<0<row['B']['ratio'] and row['global']['ratio']<0
    result['temporal']=row;receipt(row)
    # Authentication adapter uses native cryptography; strict producer/epoch/sequence.
    bus=TrustPropagationBus(duplicate_window_s=0);ing=ContextIngress(bus)
    a=ing.register('producer-A','A','source-A');b=ing.register('producer-B','B','source-B')
    fa=TrustStateFrame(source='source-A',entity_id='A',trust=.8)
    fb=TrustStateFrame(source='source-B',entity_id='B',trust=.2)
    def enc(c,p,e,s,f):return ing.encode(c,p,e,s,f)
    ra=enc(a,'producer-A',0,0,fa);rb=enc(b,'producer-B',0,0,fb)
    attacks=[]
    def attempt(name,p,rec,expect):
        before=bus.get_diagnostics()['publish_count']
        try:ing.accept(p,rec);ok=True
        except (ValueError,InvalidTag,KeyError,TypeError):ok=False
        after=bus.get_diagnostics()['publish_count']
        assert ok==expect and after-before==int(expect),(name,ok,after-before)
        row=dict(case=name,accepted=ok);attacks.append(row);receipt(row)
    attempt('valid A','producer-A',ra,True)
    attempt('same record replay','producer-A',ra,False)
    attempt('wrong producer','producer-B',ra,False)
    attempt('valid B','producer-B',rb,True)
    attempt('forged entity','producer-A',enc(a,'producer-A',0,1,fb),False)
    attempt('forged source','producer-A',enc(a,'producer-A',0,1,TrustStateFrame(source='source-B',entity_id='A')),False)
    attempt('future sequence','producer-A',enc(a,'producer-A',0,2,fa),False)
    r1=enc(a,'producer-A',0,1,fa)
    attempt('tamper','producer-A',r1[:-1]+bytes([r1[-1]^1]),False)
    attempt('valid next','producer-A',r1,True)
    ing.reseal('producer-A')
    attempt('old epoch','producer-A',enc(a,'producer-A',0,2,fa),False)
    attempt('new epoch','producer-A',enc(a,'producer-A',1,0,fa),True)
    attempt('B unaffected by A reseal','producer-B',enc(b,'producer-B',0,1,fb),True)
    result['ingress']=attacks;ing.close();c.close();result['receipts']=auth
    return result
def main():
    data=(ROOT/'RHEA_Native_Polyphasic_Context_v0.19.zip').read_bytes();assert hashlib.sha256(data).hexdigest()==H19
    for name in ('RHEA_Native_Evidence_Regulation_v0.18.zip','RHEA_Native_Trust_Continuity_v0.17.zip','RHEA_Native_Recursive_Temporal_v0.16.zip','RHEA_Native_Closure_v0.14.zip'):data=member(data,name)
    assert hashlib.sha256(data).hexdigest()==H14
    results=[]
    with tempfile.TemporaryDirectory(dir='/dev/shm') as tmp:
        for mode in ('baseline','candidate'):
            root=pathlib.Path(tmp)/mode;root.mkdir()
            with zipfile.ZipFile(io.BytesIO(data)) as z:z.extractall(root)
            if mode=='candidate':(ROOT/'scope_v20.patch').write_text(''.join(patch(root)))
            r=subprocess.run([sys.executable,__file__,'--child',mode,str(root)],capture_output=True,text=True)
            if r.returncode:raise RuntimeError(r.stderr+'\n'+r.stdout[-3000:])
            results.append(json.loads(r.stdout.splitlines()[-1]))
    a,b=results
    for row in b['scope']:
        for i,e in enumerate(('A','B')):
            should=row['entity']==e or (e=='A' and row['entity']=='parent')
            before,after=row['before'][i],row['after'][i]
            assert (after['learning']<before['learning'])==should
            assert (after['keys']>before['keys'])==should
            assert (after['corrections']>before['corrections'])==should
    assert b['single_unrelated']['before']==b['single_unrelated']['after']
    assert b['lifecycle']['wrong_entity_process_allowed']==False and b['lifecycle']['remaining_subscribers']==3
    (ROOT/'results_v20.json').write_text(json.dumps(results,indent=2))
    for mode,r in zip(('baseline','candidate'),results):
        print(mode,'scope',[(x['entity'],x['subscribers'],[[round(a['learning']-b['learning'],7),a['keys']-b['keys'],a['corrections']-b['corrections']] for a,b in zip(x['after'],x['before'])]) for x in r['scope']])
        print('lifecycle',r['lifecycle']);print('single',r['single_unrelated']);print('bus',r['native_bus']);print('temporal',r['temporal']);print('ingress',r['ingress'],'receipts',r['receipts'])
if __name__=='__main__':
    if len(sys.argv)>1:print(json.dumps(child(sys.argv[2],sys.argv[3]),allow_nan=False))
    else:main()
