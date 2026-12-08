"""Frozen-model delayed retrieval; run with a local SmolLM2-135M-Instruct directory."""
import argparse, json, math, random, time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, PreTrainedTokenizerFast
from transformers.cache_utils import DynamicCache

BLOCK=8
LAYER=15
COLORS=[' red',' blue',' green',' yellow',' black',' white']
POLICIES=['full','fixed','error_only','rhea']
def pack(x):
    scale=x.abs().amax().clamp_min(1e-12)/7
    q=(x/scale).round().clamp(-7,7).to(torch.int16)+7
    return ((q[...,::2]|(q[...,1::2]<<4)).byte(),scale)
def unpack(pair):
    q,s=pair
    return (torch.stack((q&15,q>>4),-1).flatten(-2).float()-7)*s
def size(x):
    return x.numel()*x.element_size()
def build(kv,policy):
    if policy=='full':
        return None, sum(size(x) for x in kv)
    count=kv[0].shape[-2]//BLOCK
    blocks=[[x[:,:,j*BLOCK:(j+1)*BLOCK,:] for x in kv] for j in range(count)]
    candidates=[[pack(x) for x in block] for block in blocks]
    keep=count//4
    if policy=='fixed':
        selected={j*count//keep for j in range(keep)}
    else:
        scores=[]
        anchor=0.0
        for block,pairs in zip(blocks,candidates):
            err=sum(float((x-unpack(p)).square().mean()/(x.square().mean()+1e-12)) for x,p in zip(block,pairs))
            if policy=='rhea':
                # Energy entropy and trust are proposed proxy signals, computed on keys.
                energy=block[0].square().sum(dim=(0,1,3)).clamp_min(1e-12)
                prob=energy/energy.sum()
                entropy=float(-(prob*prob.log()).sum())/math.log(BLOCK)
                trust=1/(1+abs(err-anchor)/(anchor+err+1e-12))
                scores.append(err*(2-entropy)/trust)
                # Scalar affine RHEA contraction toward the current observed error.
                anchor=err+0.2*(anchor-err)
            else:
                scores.append(err)
        selected=set(sorted(range(count),key=scores.__getitem__,reverse=True)[:keep])
    stored=[([x.clone() for x in b] if j in selected else p) for j,(b,p) in enumerate(zip(blocks,candidates))]
    tail=[x[:,:,count*BLOCK:,:].clone() for x in kv]
    # Logical serialized payload: 1 tag per block; no full source views retained.
    total=count+sum(size(x) for x in tail)
    for j,b in enumerate(stored):
        total+=sum(size(x) for x in b) if j in selected else sum(size(q)+size(s) for q,s in b)
    return (stored,selected,tail),total
def restore(data):
    blocks,keep,tail=data
    return tuple(torch.cat([b[i] if j in keep else unpack(b[i]) for j,b in enumerate(blocks)]+[tail[i]],dim=2) for i in (0,1))
def sync():
    if torch.cuda.is_available():torch.cuda.synchronize()
def clock():
    sync()
    return time.perf_counter()
def main(path):
    torch.set_num_threads(2)
    device='cuda' if torch.cuda.is_available() else 'cpu'
    model=AutoModelForCausalLM.from_pretrained(path,attn_implementation='sdpa',torch_dtype=torch.float32).to(device).eval()
    tok=PreTrainedTokenizerFast(tokenizer_file=str(path/'tokenizer.json'))
    def ids(s):return tok.encode(s,add_special_tokens=False)
    targets=[ids(c)[0] for c in COLORS]
    assert all(len(ids(c))==1 for c in COLORS)
    rows=[]
    for trial in range(24):
        rng=random.Random(29100+trial)
        answer=trial%6
        lines=['<|im_start|>user\nRead the directory. What color is assigned to Cedar? Answer with one color.',
               'Cedar is assigned'+COLORS[answer]+'.']
        for i in range(16 if trial<12 else 64):
            lines.append(f'Room {i+1} is assigned'+rng.choice(COLORS)+'.')
        prefix=torch.tensor([ids('\n'.join(lines))],device=device)
        suffix=ids('\nWhat color is assigned to Cedar?<|im_end|>\n<|im_start|>assistant\nThe color is')
        prefix_cache=model(prefix,use_cache=True).past_key_values
        base=tuple(tuple(x for x in pair) for pair in prefix_cache)
        payload=sum(size(x) for pair in base for x in pair)
        order=POLICIES.copy();rng.shuffle(order)
        for policy in order:
            start=clock()
            packed,nb=build(base[LAYER],policy)
            setup=clock()-start
            hist=None
            elapsed=0
            # Advance the question in one chunk, then time four one-token decode steps.
            chunks=[suffix[:-4]]+[[x] for x in suffix[-4:]]
            for idx,chunk in enumerate(chunks):
                t=clock()
                old=base[LAYER] if packed is None else restore(packed)
                pairs=list(base if hist is None else hist)
                pairs[LAYER]=old if hist is None else tuple(torch.cat((a,b[:,:,prefix.shape[1]:,:]),dim=2) for a,b in zip(old,hist[LAYER]))
                cache=DynamicCache.from_legacy_cache(tuple(pairs))
                out=model(torch.tensor([chunk],device=device),past_key_values=cache,use_cache=True)
                hist=out.past_key_values.to_legacy_cache()
                if idx:elapsed+=clock()-t
            logits=out.logits[0,-1].float()
            rows.append(dict(trial=trial,policy=policy,tokens=prefix.shape[1],answer=COLORS[answer].strip(),
                candidate_correct=int(logits[targets].argmax())==answer,
                greedy_correct=int(logits.argmax())==targets[answer],nll=float(-logits.log_softmax(0)[targets[answer]]),
                layer_bytes=nb,all_bytes=payload-sum(size(x) for x in base[LAYER])+nb,
                ms_per_token=elapsed*250,setup_ms=setup*1000))
        if trial%6==5:print('completed',trial+1,flush=True)
    return dict(device=device,torch=torch.__version__,rows=rows)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('weights',type=Path)
    with torch.inference_mode():
        results=main(parser.parse_args().weights)
    Path('results.json').write_text(json.dumps(results,indent=2))
