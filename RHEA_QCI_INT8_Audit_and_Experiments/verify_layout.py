import torch
from layout import store_layer,restore
torch.manual_seed(824)
for length in [8,16,33,65]:
    kv=tuple(torch.randn(1,3,length,12) for _ in range(2))
    reference,_=store_layer(kv,None,'uniform8')
    reference=restore(reference,'uniform8')
    decoded={}
    sizes=[]
    for policy in ['time','channel','planned']:
        packet,used=store_layer(kv,None,policy)
        decoded[policy]=restore(packet,policy)
        sizes.append(used)
    assert len(set(sizes))==1
    for i,x in enumerate(kv):
        assert torch.equal(decoded['time'][i],reference[i])
        errors={k:float((pair[i]-x).square().sum()) for k,pair in decoded.items()}
        assert errors['planned']<=min(errors['time'],errors['channel'])+1e-6
print('Four lengths passed: identity with v7 time-major INT8, inverse-layout decoding/error bound, payload equality.')
