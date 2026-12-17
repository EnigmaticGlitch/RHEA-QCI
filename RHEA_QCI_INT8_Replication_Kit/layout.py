"""Question-blind, independently branched retrieval from one stored document."""
import argparse
import json
import random
import resource
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, PreTrainedTokenizerFast
from transformers.cache_utils import DynamicCache
from pilot import COLORS, size, unpack, clock
from experiment import compress, SETTINGS

POLICIES = ['full', 'fixed', 'error', 'entropy', 'trust', 'attention', 'rhea', 'rhea_attention'] + list(SETTINGS) + ["balanced","uniform8","radial8","least_squares8","channel","planned","time"]
NAMES = ['Alice', 'Bob', 'Emma']
NOTES = ['The train arrived at noon.', 'The garden has a stone path.', 'The book is on the desk.']

def make_document(index, seed):
    rng = random.Random(seed + index)
    colors = rng.sample(COLORS, 3)
    lines = [rng.choice(NOTES) for _ in range(32 if index%2==0 else 64)]
    for name, color, slot in zip(NAMES, colors, rng.sample(range(32 if index%2==0 else 64), 3)):
        lines[slot] = name + "'s favorite color is" + color + '.'
    return '<|im_start|>user\nRead these notes.\n' + '\n'.join(lines), colors

LAYOUTS = ('time', 'channel', 'planned')

def encode_layout(x, use_channel, groups):
    # Pack groups of the same cardinality, with the same number of scales.
    order = (0, 1, 3, 2) if use_channel else (0, 2, 1, 3)
    matrix = x.permute(*order).contiguous().reshape(groups, -1)
    scales = matrix.abs().amax(dim=1).clamp_min(1e-12) / 127
    codes = (matrix / scales[:,None]).round().clamp(-127,127).to(torch.int8)
    error = (matrix-codes.float()*scales[:,None]).square().sum().item()
    if use_channel:
        scales[0] = -scales[0]  # Sign stores the reversible layout bit.
    return (codes, scales), error

def encode_layer(kv, policy):
    groups = kv[0].shape[2] // 8
    end = groups * 8
    packed = []
    for h, x in enumerate(kv):
        prefix = x[:,:,:end]
        channel = policy == 'channel' and h == 0
        candidate, err = encode_layout(prefix, channel, groups)
        if policy == 'planned':
            alternate, alt_err = encode_layout(prefix, True, groups)
            if alt_err < err:
                candidate = alternate
        packed.append(candidate)
    tails = [x[:,:,end:].half() for x in kv]
    byte_count = sum(size(t) for pair in packed for t in pair) + sum(map(size,tails))
    return (packed, tuple(kv[0][:,:,:end].shape), tails), byte_count

def decode_layer(layer):
    packed, shape, tails = layer
    batch, heads, length, width = shape
    restored = []
    for (codes, scales), tail in zip(packed,tails):
        matrix = codes.float()*scales.abs()[:,None]
        if scales[0] < 0:
            x = matrix.reshape(batch,heads,width,length).permute(0,1,3,2)
        else:
            x = matrix.reshape(batch,length,heads,width).permute(0,2,1,3)
        restored.append(torch.cat([x,tail.float()],dim=2))
    return tuple(restored)

def store_layer(kv, mass, policy):
    if policy in LAYOUTS:
        return encode_layer(kv,policy)
    if policy == 'full':
        return kv, sum(map(size, kv))
    if policy in ('balanced', 'uniform8','radial8','least_squares8'):
        # Preserve the v6 ranking, using the original INT4 risk estimate.
        keep = set()
        if policy == 'balanced':
            _, keep, _tail = compress(kv, None, 'strong_trust')
        count = kv[0].shape[2] // 8
        blocks = []
        stored = count
        for j in range(count):
            block = [x[:, :, 8*j:8*(j+1)] for x in kv]
            if j in keep:
                encoded = [x.half() for x in block]
                stored += sum(map(size, encoded))
            else:
                encoded = []
                for x in block:
                    scale = x.abs().amax().clamp_min(1e-12)/127
                    q = (x/scale).round().clamp(-127,127).to(torch.int8)
                    if policy in ('radial8', 'least_squares8'):
                        codes = q.float()
                        norm_sq = codes.square().sum().clamp_min(1e-30)
                        if policy == 'radial8':
                            scale = (x.square().sum() / norm_sq).sqrt()
                        else:
                            scale = (x * codes).sum() / norm_sq
                    encoded.append((q, scale))
                    stored += size(q) + size(scale)
            blocks.append(encoded)
        tail = [x[:, :, count*8:].half() for x in kv]
        return (blocks, keep, tail), stored + sum(map(size, tail))
    blocks, keep, tail = compress(kv, mass, policy)
    stored = len(blocks) + sum(map(size, tail))
    for index, block in enumerate(blocks):
        if index in keep:
            stored += sum(map(size, block))
        else:
            stored += sum(size(q) + size(scale) for q, scale in block)
    return (blocks, keep, tail), stored

def restore(layer, policy):
    if policy in LAYOUTS:
        return decode_layer(layer)
    if policy == 'full':
        return layer
    blocks, keep, tail = layer
    if policy in ('balanced', 'uniform8','radial8','least_squares8'):
        def decode(j, block, head):
            if j in keep:
                return block[head].float()
            q, scale = block[head]
            return q.float()*scale
        return tuple(torch.cat([decode(j, block, h) for j, block in enumerate(blocks)]
                               + [tail[h].float()], dim=2) for h in (0, 1))
    return tuple(torch.cat([b[h] if j in keep else unpack(b[h]) for j,b in enumerate(blocks)]
                           + [tail[h]], dim=2) for h in (0,1))

@torch.inference_mode()
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('model', type=Path)
    parser.add_argument('policy', choices=POLICIES)
    parser.add_argument('--documents', type=int, default=32)
    parser.add_argument('--seed', type=int, required=True)
    args = parser.parse_args()
    torch.set_num_threads(2)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = AutoModelForCausalLM.from_pretrained(args.model, attn_implementation='eager').eval().float().to(device)
    tokenizer = PreTrainedTokenizerFast(tokenizer_file=str(args.model/'tokenizer.json'))
    def ids(text):
        return tokenizer(text, add_special_tokens=False, return_tensors='pt').input_ids.to(device)
    results = []
    for index in range(args.documents):
        doc, colors = make_document(index,args.seed)
        tokens = ids(doc)
        mass_needed = args.policy in ('attention','rhea_attention')
        rarity = None
        if args.policy.startswith('rarity_'):
            _, inverse, counts = torch.unique(tokens[0], return_inverse=True, return_counts=True)
            rarity = counts[inverse].float().rsqrt()
        output = model(tokens, use_cache=True, output_attentions=mass_needed)
        start = clock()
        store = []
        stored = 0
        for layer, kv in enumerate(output.past_key_values):
            mass = output.attentions[layer][0,:,-6:].mean((0,1)) if mass_needed else rarity
            item, count = store_layer(kv, mass, args.policy)
            store.append(item)
            stored += count
        del output, kv, item, mass
        packing_ms = (clock()-start)*1000
        for name, color in zip(NAMES, colors):
            question = ids("\nWhat is " + name + "'s favorite color?<|im_end|>\n<|im_start|>assistant\n" + name + "'s favorite color is")
            target = ids(color).item()
            start = clock()
            cache = DynamicCache.from_legacy_cache(tuple(restore(v,args.policy) for v in store))
            logits = model(question, past_key_values=cache).logits[0,-1]
            read_ms = (clock()-start)*1000
            results.append(dict(doc=index, name=name, answer=color.strip(), predicted=tokenizer.decode([int(logits.argmax())]),
                                correct=int(logits.argmax())==target, nll=float(-logits.log_softmax(-1)[target]),
                                bytes=stored, doc_tokens=tokens.numel(), packing_ms=packing_ms, read_ms=read_ms))
            del cache, logits
        del store
    print(json.dumps(dict(policy=args.policy, device=device, peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, rows=results)))

if __name__ == '__main__':
    main()
