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
print('Locomotion regression tests passed')
