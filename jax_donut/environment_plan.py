"""Run from jax_donut. Check the locked Vietnamese episode, not the tutorial."""
from pathlib import Path
import json
import locks3 as locks
# Additional edits in town3.scene and its helpers. These do not alter dialogue locks.
EDITS=[381,433,491,653,713,748,870,1511,1555,1585,1973,1998,2273,2304,2413,2448,2480,2947,3000,3027,3051,3242,3592,3830,3893,3927,4403,4574,4748,4947,5078,5124,5169,5199,5316]
def frames(a,b):
    if b-a<3: raise ValueError('Need three distinct frames')
    return [a,(a+b)//2,b-1]

def build():
    cuts=sorted(locks.START+locks.EXTRA)
    assert len(locks.V2)==52 and len(cuts)==61 and cuts[0]==0 and cuts[-1]==5370
    plan=[]
    for i,(a,b) in enumerate(zip(cuts,cuts[1:]),1):
        j=locks.segment(a)[0]
        assert locks.segment(b-1)[0]==j and 1<=len(locks.V2[j]['lines'])<=2
        plan.append(dict(id=i,scene=j+1,start=a,end=b,frames=frames(a,b)))
    return plan

def validate(plan):
    if plan!=build():raise ValueError('Cut, scene or frame differs from locks3')
    assert len(set(f for r in plan for f in r['frames']))==180
    assert sorted(set(EDITS))==EDITS and all(0<f<5370 for f in EDITS)
if __name__=='__main__':
    p=build()
    validate(p)
    for key in ('frames','scene','end'):
        bad=build()
        bad[2][key]=None
        try:validate(bad)
        except ValueError:continue
        raise RuntimeError(key)
    print('52 scenes / 60 locked ranges / 180 frames + extra edit pairs')
