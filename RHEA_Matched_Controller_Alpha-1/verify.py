"""Release-specific exhaustive gate checks. Exit nonzero on any discrepancy."""
from itertools import product
from math import isclose
import reversible_v11 as release

def require(condition, message):
    if not condition:
        raise ValueError(message)

def verify(mode, dimensions, target_entropy):
    states=set(product(*(range(n) for n in dimensions)))
    forward=getattr(release,mode+'_forward')
    inverse=getattr(release,mode+'_inverse')
    interpreter=release.RUMInterpreter()
    glyph=interpreter.glyph_lambda
    image=set()
    for state in sorted(states):
        result=forward(*state)
        require(result in states,(mode,'range',state))
        require(glyph(mode,*state)==result,(mode,'dispatch',state))
        require(inverse(*result)==state,(mode,'left inverse',state))
        require(glyph(mode,*result,inverse=True)==state,(mode,'glyph inverse',state))
        require(forward(*inverse(*state))==state,(mode,'right inverse',state))
        image.add(result)
    require(image==states,(mode,'image'))
    require(isclose(interpreter.current_entropy,target_entropy),(mode,'entropy'))
    require(isclose(interpreter.trust,.8),(mode,'trust'))
    print(mode,len(image),'states verified')

if __name__=='__main__':
    for mode,dims,target in [('binary',(2,2,2),.58),('ternary',(3,3,5),1.),('pentary',(5,5,5),1.)]:
        verify(mode,dims,target)
