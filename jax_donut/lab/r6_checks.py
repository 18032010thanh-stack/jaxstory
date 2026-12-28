"""Read-only geometry checks outside frame timing."""
import numpy as np
from itertools import product
corners=np.array([(*p,1) for p in product((-.5,.5),(-1,1),(-.5,.5))]).T
def audit(f,state):
    j,d=state['matrices']
    mats=np.array([m for character in (j,d) for m in character.values()])
    rot=mats[:,:3,:3]
    error=float(np.max(np.abs(rot.transpose(0,2,1)@rot-np.eye(3))))
    assert np.isfinite(mats).all() and error<1e-5
    result={'rigid_error':error}
    if state['plant'] is not None:
        leg,z=state['plant']
        m=j[f'leg{leg}']
        result['ankle_z_error']=abs(float((m@[0,-1,0,1])[2]-z))
        result['sole_error']=abs(float(min((m@corners)[1])))
    if 98<=f<=129:
        result['brace_error']=max(abs(float(min((j['arm'+str(i)]@corners)[1]))) for i in range(2))
    if 162<=f<=205:
        result['grip_error']=max(float(np.linalg.norm(j[f'arm{i}']@[0,-1,.5,1]-d[f'arm{1-i}']@[0,-1,.49,1])) for i in range(2))
    result['leg_min_y']=float(min(min((c['leg'+str(i)]@corners)[1]) for c in (j,d) for i in (0,1)))
    return result
