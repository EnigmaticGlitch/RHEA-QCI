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

def path_order(rows):
    """Return a component-wise traversal, or None for a branch or cycle."""
    if any(neighbors.bit_count() > 2 for neighbors in rows):
        return None
    visited = 0
    order = []
    for start, neighbors in enumerate(rows):
        if neighbors.bit_count() > 1 or visited & (1 << start):
            continue
        q = start
        while True:
            order.append(q)
            visited |= 1 << q
            onward = rows[q] & ~visited
            if not onward:
                break
            q = onward.bit_length() - 1
    return order if len(order) == len(rows) else None


def path_plus_edge(rows):
    """Return a path-forest order and the extra edge that certifies bond <= 4."""
    high = [q for q, neighbors in enumerate(rows) if neighbors.bit_count() > 2]
    if len(high) > 2 or any(rows[q].bit_count() > 3 for q in high):
        return None
    # Any removed edge must touch each vertex currently of degree three.
    sources = high[:1] if high else range(len(rows))
    for a in sources:
        candidates = rows[a]
        if len(high) == 2:
            candidates &= 1 << high[1]
        elif not high:
            candidates &= ~((1 << (a + 1)) - 1)
        while candidates:
            bit = candidates & -candidates
            candidates ^= bit
            b = bit.bit_length() - 1
            reduced = rows.copy()
            toggle(reduced, a, b)
            order = path_order(reduced)
            if order is not None:
                return order, [a, b]
    return None


def signature_certificate(rows, order, cap):
    """Bound cut rank by the number of distinct nonzero rows or columns."""
    left = 0
    right = (1 << len(rows)) - 1
    peak = 0
    for q in order[:-1]:
        bit = 1 << q
        left |= bit
        right ^= bit
        row_patterns = set()
        column_patterns = set()
        for j, neighbors in enumerate(rows):
            if left & (1 << j):
                pattern = neighbors & right
                if pattern:
                    row_patterns.add(pattern)
            else:
                pattern = neighbors & left
                if pattern:
                    column_patterns.add(pattern)
        upper = min(len(row_patterns), len(column_patterns))
        if (1 << upper) > cap:
            return None
        peak = max(peak, upper)
    return 1 << peak


def breadth_order(rows, previous, start):
    """Keep vertices at similar graph distances together, including other components."""
    seen = 0
    order = []
    for root in [start, *previous]:
        if seen & (1 << root):
            continue
        queue = [root]
        seen |= 1 << root
        for q in queue:
            order.append(q)
            neighbors = rows[q] & ~seen
            seen |= neighbors
            while neighbors:
                bit = neighbors & -neighbors
                queue.append(bit.bit_length() - 1)
                neighbors ^= bit
    return order


def plan_update(rows, previous, cap, limit):
    order = path_order(rows)
    if order is None:
        if cap >= 4:
            witness = path_plus_edge(rows)
            if witness is not None:
                order, edge = witness
                return dict(order=order, status="feasible", rank_evaluations=0,
                            method="path_plus_edge", certificate_edge=edge)
        upper = signature_certificate(rows, previous, cap)
        if upper is not None:
            return dict(order=previous.copy(), status="feasible", rank_evaluations=0,
                        method="cut_signatures", certified_bond_upper=upper)
        roots = dict.fromkeys([previous[0], previous[-1],
                               min(previous, key=lambda q: rows[q].bit_count()),
                               max(previous, key=lambda q: rows[q].bit_count())])
        for root in roots:
            candidate = breadth_order(rows, previous, root)
            upper = signature_certificate(rows, candidate, cap)
            if upper is not None:
                return dict(order=candidate, status="feasible", rank_evaluations=0,
                            method="breadth_signatures", certified_bond_upper=upper)
        return dict(plan(rows, previous, cap, limit), method="search")
    # A nonempty forest of paths has optimal peak bond exactly two.
    feasible = cap >= 2 or not any(rows)
    return dict(order=order if feasible else None,
                status="feasible" if feasible else "infeasible",
                rank_evaluations=0, method="path")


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
        result = plan_update(rows,order,cap,limit)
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
