from context import Event
import random
def cases():
    rng=random.Random(84309)
    for i in range(16):
        key=f'Panel {chr(65+i)}';field='status';a,b,c=rng.sample(['ready','held','open','closed','pending'],3)
        def e(id,t,k='assert',v=a,refs=(),entity=key,f=field):return Event(id,entity,f,t,k,v,tuple(refs))
        A=e('A',1);B=e('B',2,'correct',b,['A']);C=e('C',3,'correct',c,['B'])
        rival=e('D',2,v=b);fork=e('F',3,'correct',c,['A'])
        other=e('Z',4,v=c,entity='Panel ZZ')
        examples=[
            ('initial',[A],9,a,['A']),('correction',[A,B],9,b,['B']),
            ('prior snapshot',[A,B,C],1,a,['A']),('chain',[A,B,C],9,c,['C']),
            ('shuffled delivery',[C,A,B],9,c,['C']),('withdrawal',[A,e('B',2,'withdraw',None,['A'])],9,None,[]),
            ('duplicate retransmit',[A,B,B],9,b,['B']),('duplicate id conflict',[A,e('A',1,v=b)],9,None,[]),
            ('different entity',[A,other],9,a,['A']),('different field',[A,e('Q',2,v=c,f='owner')],9,a,['A']),
            ('tentative reversal',[A,e('Q',2,'tentative',b)],9,a,['A']),('only tentative',[e('Q',2,'tentative',b)],9,None,[]),
            ('independent disagreement',[A,rival],9,None,[]),('article order reversed',[rival,A],9,None,[]),
            ('corroboration',[A,e('D',2,v=a)],9,a,['A','D']),('fork',[A,B,fork],9,None,[]),
            ('explicit reconciliation',[A,B,fork,e('G',4,'correct',a,['B','F'])],9,a,['G']),
            ('dangling correction',[B],9,None,[]),('future only',[A,B],0,None,[]),
            ('cross-entity reference',[A,other,e('M',5,'correct',b,['Z'])],9,None,[]),
            ('one source withdrawn',[A,rival,e('E',3,'withdraw',None,['A'])],9,b,['D']),
            ('long distractor gap',[A]+[e(f'Z{n}',2+n,v=c,entity='Other') for n in range(35)]+[e('B',40,'correct',b,['A'])],50,b,['B']),
            ('independent new observation after withdrawal',[A,e('B',2,'withdraw',None,['A']),e('C',3,v=b)],9,b,['C']),
            ('same time incompatible',[A,e('D',1,v=b)],9,None,[])]
        for family,rows,t,gold,support in examples:
            yield dict(id=f'{i:02}-{family}',family=family,entity=key,field=field,asof=t,options=[a,b,c],
                       events=rows,gold=gold,support=support)
