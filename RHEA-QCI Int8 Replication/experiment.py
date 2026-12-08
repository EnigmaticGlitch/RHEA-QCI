import argparse,json,time,random,resource,sys
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM,PreTrainedTokenizerFast
from transformers.cache_utils import DynamicCache
from pilot import BLOCK,LAYER,COLORS,pack,unpack,size,clock

NAMES="Alice Bob Carol Daniel Emma Frank Grace Henry Iris Jack Kate Liam Maya Noah Olive Paul Rose Sam Tara Victor Wendy Zoe".split()
def case(trial,seed,count,template):
    rng=random.Random(seed+trial)
    names=(list(range(count)) if template=="passkey" and count>len(NAMES) else rng.sample(NAMES,count))
    pos=rng.randrange(count)
    color=trial%6
    pairs=[(n,COLORS[color] if j==pos else rng.choice(COLORS)) for j,n in enumerate(names)]
    key=names[pos]
    if template=='passkey':
        notes=['The garden has a stone path.','A meeting began at noon.','The train arrived on time.','A book lay on the desk.']
        lines=[rng.choice(notes) for _ in names]
        lines[pos]='The secret color is'+COLORS[color]+'.'
        return '<|im_start|>user\nRemember the secret color.\n'+'\n'.join(lines)+'\nWhat is the secret color?<|im_end|>\n<|im_start|>assistant\nThe secret color',' is',color,pos
    if template=='sentence':
        text='\n'.join(n+"'s favorite color is"+c+"." for n,c in pairs)
        return text+"\nQuestion: What is "+key+"'s favorite color?\nAnswer: "+key+"'s favorite color", ' is',color,pos
    text='\n'.join(n+':'+c for n,c in pairs)
    return 'Color directory:\n'+text+'\n\nLook up the color for '+key+'.\n'+key,':',color,pos

# (prior anchor weight, entropy weight, trust sensitivity)
SETTINGS = {
    'slow_anchor': (0.65, 1.0, 1.0),
    'weak_entropy': (0.2, 0.25, 1.0),
    'strong_trust': (0.2, 1.0, 2.0),
    'rarity_half': (0.2, 1.0, 2.0),
    'rarity_full': (0.2, 1.0, 2.0),
    'joint': (0.65, 0.25, 2.0),
}
def compress(kv,mass,policy):
    count=kv[0].shape[2]//BLOCK
    budget=count//4
    blocks=[[x[:,:,j*BLOCK:(j+1)*BLOCK] for x in kv] for j in range(count)]
    packets=[[pack(x) for x in b] for b in blocks]
    prior, entropy_weight, sensitivity = SETTINGS.get(policy, (0.2, 1.0, 1.0))
    if policy=='fixed':
        keep={j*count//budget for j in range(budget)}
    else:
        anchor=0.;scores=[]
        for j,(block,pair) in enumerate(zip(blocks,packets)):
            m=float(mass[j*BLOCK:(j+1)*BLOCK].sum()) if mass is not None else 1.0
            if policy=='attention':
                scores.append(m);continue
            err=sum(float((x-unpack(p)).square().mean()/(x.square().mean()+1e-12)) for x,p in zip(block,pair))
            if policy=='error':
                scores.append(err);continue
            energy=block[0].square().sum((0,1,3)).clamp_min(1e-12)
            prob=energy/energy.sum()
            entropy=float(-(prob*prob.log2()).sum())/3
            trust=1/(1+abs(err-anchor)/(err+anchor+1e-12))
            score=err
            if policy in ('entropy','rhea','rhea_attention'):
                score *= 2-entropy
            if policy in ('trust','rhea','rhea_attention'):
                score /= trust
            if policy in SETTINGS:
                deviation = abs(err-anchor)/(err+anchor+1e-12)
                score = err*(1+entropy_weight*(1-entropy))*(1+sensitivity*deviation)
            if policy.startswith('rarity_'):
                rarity = m / BLOCK
                exponent = 0.5 if policy == 'rarity_half' else 1.0
                score *= rarity ** exponent
            scores.append(score*m if policy=='rhea_attention' else score)
            anchor=err+prior*(anchor-err)
        keep=set(sorted(range(count),key=scores.__getitem__,reverse=True)[:budget])
    return ([([x.clone() for x in blocks[j]] if j in keep else packets[j]) for j in range(count)],keep,
            [x[:,:,count*BLOCK:].clone() for x in kv])
def run(args):
    torch.set_num_threads(2)
    dev='cuda' if torch.cuda.is_available() else 'cpu'
    model=AutoModelForCausalLM.from_pretrained(args.weights,attn_implementation='eager',torch_dtype=torch.float32).to(dev).eval()
    tok=PreTrainedTokenizerFast(tokenizer_file=str(args.weights/'tokenizer.json'))
    enc=lambda s:tok.encode(s,add_special_tokens=False)
    targets=[enc(c)[0] for c in COLORS]
    assert all(len(enc(c))==1 for c in COLORS)
    rows=[]
    for i in range(args.trials):
        prefix,tail,answer,pos=case(i,args.seed,args.count or (16 if i%12<6 else 64),args.template)
        # Prefill the document, then read six query-cue tokens before cache review.
        ids=torch.tensor([enc(prefix)],device=dev)
        last=torch.tensor([enc(tail)],device=dev)
        assert last.shape[1]==1
        t=clock()
        pre=model(ids[:,:-6],use_cache=True)
        cache=DynamicCache.from_legacy_cache(pre.past_key_values)
        del pre
        interested=args.policy in ('attention','rhea_attention')
        cue=model(ids[:,-6:],past_key_values=cache,use_cache=True,output_attentions=interested)
        kv=tuple(cache[LAYER])
        other=sum(size(x) for j in range(len(cache)) if j!=LAYER for x in cache[j])
        if interested:
            mass=cue.attentions[LAYER][0].mean((0,1))
        else:mass=None
        del cue
        used=sum(size(x) for x in kv)
        review=clock()
        if args.policy!='full':
            blocks,keep,tail_data=compress(kv,mass,args.policy)
            used=len(blocks)+sum(size(x) for x in tail_data)+sum(
                sum(size(x) for x in b) if j in keep else sum(size(q)+size(s) for q,s in b)
                for j,b in enumerate(blocks))
            ks,vs=[torch.cat([b[h] if j in keep else unpack(b[h]) for j,b in enumerate(blocks)]+[tail_data[h]],dim=2) for h in (0,1)]
            cache.key_cache[LAYER],cache.value_cache[LAYER]=ks,vs
            del blocks,keep,tail_data,ks,vs
        del kv,mass
        reviewed=clock()
        logits=model(last,past_key_values=cache,use_cache=True).logits[0,-1]
        end=clock()
        rows.append(dict(i=i,pos=pos,length=ids.shape[1],greedy=int(logits.argmax())==targets[answer],
            choice=int(logits[targets].argmax())==answer,nll=float(-logits.log_softmax(0)[targets[answer]]),
            payload=other+used,layer_bytes=used,review_ms=(reviewed-review)*1000,read_ms=(end-reviewed)*1000,
            total_ms=(end-t)*1000))
        del cache,logits
    return dict(policy=args.policy,device=dev,peak_process_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                peak_cuda_bytes=torch.cuda.max_memory_allocated() if dev=='cuda' else None,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('weights',type=Path);p.add_argument('policy',choices=['full','fixed','attention','rhea','rhea_attention'])
    p.add_argument('template',choices=['sentence','table','passkey']);p.add_argument('count',type=int)
    p.add_argument('seed',type=int);p.add_argument('trials',type=int);args=p.parse_args()
    with torch.inference_mode(): print(json.dumps(run(args)))
