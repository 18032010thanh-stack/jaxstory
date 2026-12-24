"""Check the saving hand, mouth and last broken star at the actual cut times."""
from episodes.ep08 import *

def distance(a,b):
    return float(np.linalg.norm(a-b))

# After contact the plate follows Mom's rotating wrist as she lifts it.
fall=[plate_pos(f)[0] for f in range(551,573)]
assert all(v[0]>=u[0]-1.e-5 for u,v in zip(fall,fall[1:]))
assert all(plate_pos(i)[0][1]>plate_pos(i+1)[0][1] for i in range(557,572))
assert plate_pos(557)[0][0]>TABLE
assert plate_pos(572)[0][0]-1.02>TABLE
assert plate_pos(572)[0][1]>.5 and plate_pos(572)[0][1]<TOP-.32
assert all(plate_pos(f)[0][1]>=plate_pos(f-1)[0][1]-1.e-5 for f in range(573,610))
for f in range(572,624):
    assert distance(plate_pos(f)[0],catcher(f)[2]+[0,.06,0])<1e-5
assert plate_pos(612)[0][1]>TOP+.6
bites=[]
for i,f in enumerate((329,438,512)):
    m,h,right,p,t,r,hit,jitter=eating_pose(f,i)
    assert hit==f and t==1
    mouth=point(m,0,1.32,.926)
    if i<2:assert distance(p+[0,.64*r,0],mouth)<.06
    else:assert abs(p[0])<.01 and abs(p[1]-mouth[1])<.5
    bites.append([hit,r,*p.round(3).tolist()])
def seam(f):
    hs,gs=final_arms(T(0,3.06,-.11),f)
    return distance(point(gs[0]),point(gs[1]))
assert seam(998)<.06 and seam(1014)>1.2
assert screens(REVEAL)[0]>100000
Path('../out/routes.json').write_text(json.dumps(dict(bites=bites,plate={f:plate_pos(f)[0].round(3).tolist() for f in [551,557,564,571,572,580,612]},
             split=[seam(998),seam(1014)],first_million=next(i for i in range(REVEAL,END) if screens(i)[0]>=1000000)),indent=2))
