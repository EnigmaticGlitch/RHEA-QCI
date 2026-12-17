"""Find an MPS ordering within a bond budget after every graph-edge update."""
import argparse
import json
from pathlib import Path
from planner import toggle

def plan(rows, previous, cap, limit):
    n = len(rows)
    full = (1 << n) - 1
    ranks = {}
    dead = set()
    def fits(mask):
        key = min(mask, full ^ mask)
        if key not in ranks:
            if len(ranks) >= limit:
                raise TimeoutError
            pivots = {}
            for q in previous:
                if key & (1 << q):
                    v = rows[q] & (full ^ key)
                    while v:
                        p = v.bit_length()
                        if p not in pivots:
                            pivots[p] = v
                            break
                        v ^= pivots[p]
            ranks[key] = 1 << len(pivots)
        return ranks[key] <= cap

    def search(mask):
        if mask == full:
            return []
        if mask in dead:
            return None
        for q in previous:
            bit = 1 << q
            if not mask & bit and fits(mask | bit):
                tail = search(mask | bit)
                if tail is not None:
                    return [q] + tail
        dead.add(mask)
        return None

    try:
        order = search(0)
        status = "feasible" if order is not None else "infeasible"
    except TimeoutError:
        order, status = None, "budget_exhausted"
    return dict(order=order, status=status, rank_evaluations=len(ranks))

def analyze(data, cap, limit):
    if any(type(x) is not int or x < 1 for x in (cap, limit)):
        raise ValueError("bond and evaluation budgets must be positive integers")
    if not isinstance(data, dict) or not {"qubits", "edges"} <= data.keys():
        raise ValueError("expected a JSON object with qubits and edges")
    n, edges = data["qubits"], data["edges"]
    if type(n) is not int or not 1 <= n <= 256 or not isinstance(edges,list):
        raise ValueError("expected 1..256 qubits and an edge list")
    for index, edge in enumerate(edges, start=1):
        if not isinstance(edge,list) or len(edge)!=2 or any(type(q) is not int or not 0<=q<n for q in edge) or edge[0]==edge[1]:
            raise ValueError(f"edge {index} needs two distinct in-range integer wires")
    rows = [0]*n
    order = list(range(n))
    steps = []
    for a,b in edges:
        toggle(rows,a,b)
        result = plan(rows,order,cap,limit)
        steps.append(result)
        if result["order"] is None:
            break
        order = result["order"]
    return dict(cap=cap,limit_per_update=limit,status=steps[-1]["status"] if steps else "feasible",
                rank_evaluations=sum(s["rank_evaluations"] for s in steps),steps=steps)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("graph",type=Path,help="path to the circuit JSON file")
    p.add_argument("--bond",type=int,default=16,help="maximum allowed bond dimension (default: 16)")
    p.add_argument("--limit",type=int,default=100000,help="maximum unique cut evaluations per edge (default: 100000)")
    args=p.parse_args()
    try:
        result=analyze(json.loads(args.graph.read_text(encoding="utf-8-sig")),args.bond,args.limit)
    except (ValueError,KeyError,TypeError,OSError) as exc:
        p.error(str(exc))
    print(json.dumps(result,indent=2))
