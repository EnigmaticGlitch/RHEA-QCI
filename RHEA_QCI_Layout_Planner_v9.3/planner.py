"""Exact fixed-layout minimax over the supplied graph prefixes."""
from functools import lru_cache

@lru_cache(maxsize=1)
def subsets(n):
    return [[q for q in range(n) if m>>q&1] for m in range(1<<n)]

def cut_table(rows):
    n=len(rows)
    full=(1<<n)-1
    ranks=bytearray(full+1)
    # Opposite sides of a cut have the same GF(2) matrix rank.
    for mask,sites in enumerate(subsets(n)[:1<<(n-1)]):
        piv={}
        for q in sites:
            v=rows[q] & (full^mask)
            while v:
                k=v.bit_length()
                if k not in piv:
                    piv[k]=v
                    break
                v^=piv[k]
        ranks[mask]=ranks[full^mask]=len(piv)
    return ranks

def layout(ranks,n):
    best=bytearray(len(ranks))
    last=bytearray(len(ranks))
    for mask,sites in enumerate(subsets(n)):
        if mask:
            q=min(sites,key=lambda i:best[mask^(1<<i)])
            last[mask]=q
            best[mask]=max(ranks[mask],best[mask^(1<<q)])
    mask=len(ranks)-1
    result=[]
    while mask:
        q=last[mask]
        result.append(q)
        mask^=1<<q
    return list(reversed(result)),2**best[-1]

def toggle(rows,c,t):
    rows[c]^=1<<t
    rows[t]^=1<<c

def local_layout(rows,order):
    """One best insertion move per incoming edge, using only current cuts."""
    cache={}
    full=(1<<len(order))-1
    def score(candidate):
        mask=0
        peak=total=0
        for q in candidate[:-1]:
            mask|=1<<q
            if mask not in cache:
                pivots={}
                for i in candidate:
                    if mask>>i&1:
                        v=rows[i]&(full^mask)
                        while v:
                            p=v.bit_length()
                            if p not in pivots:
                                pivots[p]=v
                                break
                            v^=pivots[p]
                cache[mask]=len(pivots)
            bond=1<<cache[mask]
            peak=max(peak,bond)
            total+=bond
        return peak,total
    best=order
    cost=score(order)
    for i in range(len(order)):
        base=order[:i]+order[i+1:]
        for j in range(len(order)):
            trial=base[:j]+[order[i]]+base[j:]
            alt=score(trial)
            if alt<cost:
                best,cost=trial,alt
    return best,len(cache)
