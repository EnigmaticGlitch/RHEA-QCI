import json
import random
import statistics as stats
from pathlib import Path

policies = ['full', 'fixed', 'error', 'attention', 'rhea', 'rhea_attention']
data = {p: json.loads(Path(p + '.json').read_text())['rows'] for p in policies}
def identity(row):
    return row['doc'], row['name'], row['answer'], row['doc_tokens']
for policy, rows in data.items():
    assert len(rows) == 72 and len(set(map(identity, rows))) == 72
    assert list(map(identity, rows)) == list(map(identity, data['full']))
    if policy != 'full':
        assert [r['bytes'] for r in rows] == [r['bytes'] for r in data['fixed']]

def comparison(candidate, control):
    deltas = [a['nll'] - b['nll'] for a,b in zip(data[candidate],data[control])]
    docs = [stats.mean(deltas[i:i+3]) for i in range(0,72,3)]
    rng = random.Random(315099)
    draws = sorted(stats.mean(rng.choices(docs,k=24)) for _ in range(10000))
    return dict(delta=stats.mean(docs), interval=[draws[249],draws[9749]])

summary = {}
for p,rows in data.items():
    summary[p] = dict(correct=sum(r['correct'] for r in rows), mean_nll=stats.mean(r['nll'] for r in rows),
                      bytes=stats.mean(r['bytes'] for r in rows), pack_ms=stats.median(r['packing_ms'] for r in rows),
                      read_ms=stats.median(r['read_ms'] for r in rows))
for candidate, control in [('rhea','error'),('rhea','fixed'),('rhea_attention','attention')]:
    summary[candidate + '_vs_' + control] = comparison(candidate, control)
print(json.dumps(summary, indent=2))
