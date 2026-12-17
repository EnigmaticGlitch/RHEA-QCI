"""Independent numerical check of every published cut using dense Schmidt ranks."""
if not __debug__:
    raise SystemExit("Verification requires assertions. Run Python without -O or -OO.")

import json
import numpy as np
from qci import analyze
from pathlib import Path

base = Path(__file__).resolve().parent
graph = json.loads((base/'example.json').read_text())
answer = analyze(graph,16,100000)
assert answer == json.loads((base/'result.json').read_text())
n = graph['qubits']
ids = np.arange(1<<n)
v = np.ones(len(ids))/np.sqrt(len(ids))
peak = count = 0
assert len(answer['steps']) == len(graph['edges'])
for edge, record in zip(graph['edges'],answer['steps']):
    a,b = edge
    v *= 1-2*((ids>>a)&(ids>>b)&1)
    order = record['order']
    assert sorted(order) == list(range(n))
    ordered = v.reshape((2,)*n).transpose([n-1-q for q in order])
    for j in range(1,n):
        rank = int(np.linalg.matrix_rank(ordered.reshape(1<<j,-1)))
        assert rank <= 16
        peak = max(peak,rank)
        count += 1
assert analyze(graph,8,100000)['status']=='infeasible'
assert analyze(graph,16,1)['status']=='budget_exhausted'
print(f'{count} dense cut checks; peak bond {peak}; negative controls passed')
