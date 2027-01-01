from locomotion import validate

def walk(kind):
    for i in range(12):
        x=0 if kind=='still' else i*.16
        left=x
        right=x
        if kind=='locked':left=right=0
        if kind=='walk':
            left=(i//4)*.64
            right=((i+2)//4)*.64-.32
        if kind=='teleport' and i>5:x+=9
        yield 2*i,(x,0,3),[(left,.5,0)],[(right,-.5,0)]
assert validate('child',walk('walk'))==11
assert validate('child',walk('still'))==0
for mode in ('flight','teleport','knockback'):
    validate('child',walk('slide'),[('child',0,22,mode)])
for bad in ['slide','locked','teleport']:
    try:validate('child',walk(bad),[('other',0,22,'flight')])
    except ValueError as err:assert err.args[0][0] in ('ROOT_SLIDE','UNDECLARED_TELEPORT','FROZEN_LEGS')
    else:raise AssertionError(bad)

from locomotion import CUTS, strides
jump=list(walk('still'))
jump=[(1676+f,(x+28 if f>=12 else x,y,z),l,r) for f,(x,y,z),l,r in jump]
assert validate('player',jump,cuts=CUTS['S06_FIELD_G'])==0
for cut in [(),(1686,),(1690,)]:
    try:validate('player',jump,cuts=cut)
    except ValueError as err:assert err.args[0][0]=='UNDECLARED_TELEPORT'
    else:raise AssertionError(cut)
track=[]
for i,side,plant,a,b,t in strides([(i*.16,0) for i in range(72)]):
    feet=[[(plant*.16,0,0)],[((a+(b-a)*t*t*(3-2*t))*.16,0,.145*16*t*t*(1-t)**2)]]
    if side:feet.reverse()
    track.append((2*i,(i*.16,0,3),*feet))
assert validate('entrant',track)==71
print('Locomotion regression tests passed')
