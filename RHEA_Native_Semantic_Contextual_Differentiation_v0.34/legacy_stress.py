"""Synthetic single-event cases. Same query, year, entities and action in each pair."""
import random
def challenge():
    r=random.Random(19401);out=[]
    names='Maya Owen Iris Luca Nina Theo Rosa Amir Sara Leon Kira Evan'.split()
    for i in range(96):
        a,b=r.sample(names,2);verb,past=r.choice([('thank','thanked'),('visit','visited'),('hire','hired'),('invite','invited'),('reward','rewarded'),('assist','assisted')])
        year=str(1980+i%40);voice='passive' if i%2 else 'active'
        q=f'When did {a} {verb} {b}?'
        v=dict(question=q,options=[year,str(int(year)+2),str(int(year)+4)])
        pair=[]
        for flip in (False,True):
            x,y=(b,a) if flip else (a,b)
            evidence=f'{x} {past} {y} in {year}.' if voice=='active' else f'{y} was {past} by {x} in {year}.'
            pair.append(dict(id=f'swap{i}-{int(flip)}',v=dict(v,sentences=[evidence,'The hall was open for two hours.']),answer=None if flip else year,gold=None if flip else 0))
        out.append((voice,pair))
    return out
