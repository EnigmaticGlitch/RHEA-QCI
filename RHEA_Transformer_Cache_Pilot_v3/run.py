"""Question-blind, independently branched retrieval from one stored document."""
import argparse
import json
import random
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, PreTrainedTokenizerFast
from transformers.cache_utils import DynamicCache
from pilot import COLORS, size, unpack, clock
from experiment import compress

POLICIES = ['full', 'fixed', 'error', 'attention', 'rhea', 'rhea_attention']
NAMES = ['Alice', 'Bob', 'Emma']
NOTES = ['The train arrived at noon.', 'The garden has a stone path.', 'The book is on the desk.']

def make_document(index):
    rng = random.Random(315000 + index)
    colors = rng.sample(COLORS, 3)
    lines = [rng.choice(NOTES) for _ in range(12)]
    for name, color, slot in zip(NAMES, colors, rng.sample(range(12), 3)):
        lines[slot] = name + "'s favorite color is" + color + '.'
    return '<|im_start|>user\nRead these notes.\n' + '\n'.join(lines), colors

def store_layer(kv, mass, policy):
    if policy == 'full':
        return kv, sum(map(size, kv))
    blocks, keep, tail = compress(kv, mass, policy)
    stored = len(blocks) + sum(map(size, tail))
    for index, block in enumerate(blocks):
        if index in keep:
            stored += sum(map(size, block))
        else:
            stored += sum(size(q) + size(scale) for q, scale in block)
    return (blocks, keep, tail), stored

def restore(layer, policy):
    if policy == 'full':
        return layer
    blocks, keep, tail = layer
    return tuple(torch.cat([b[h] if j in keep else unpack(b[h]) for j,b in enumerate(blocks)]
                           + [tail[h]], dim=2) for h in (0,1))

@torch.inference_mode()
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('model', type=Path)
    parser.add_argument('policy', choices=POLICIES)
    parser.add_argument('--documents', type=int, default=24)
    args = parser.parse_args()
    torch.set_num_threads(2)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = AutoModelForCausalLM.from_pretrained(args.model, attn_implementation='eager').eval().float().to(device)
    tokenizer = PreTrainedTokenizerFast(tokenizer_file=str(args.model/'tokenizer.json'))
    def ids(text):
        return tokenizer(text, add_special_tokens=False, return_tensors='pt').input_ids.to(device)
    results = []
    for index in range(args.documents):
        doc, colors = make_document(index)
        tokens = ids(doc)
        mass_needed = args.policy in ('attention','rhea_attention')
        output = model(tokens, use_cache=True, output_attentions=mass_needed)
        start = clock()
        store = []
        stored = 0
        for layer, kv in enumerate(output.past_key_values):
            mass = output.attentions[layer][0,:,-6:].mean((0,1)) if mass_needed else None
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
    print(json.dumps(dict(policy=args.policy, device=device, rows=results)))

if __name__ == '__main__':
    main()
