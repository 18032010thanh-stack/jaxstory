"""Measure real rig poses and screen taps in the verified frame clock."""
from episodes.ep09v3 import *
from prevention import measure_tap
from pathlib import Path
import json

def verify():
    j,b,p=fall(0)
    contact=float(np.linalg.norm(pt(p,0,-1,0)-pt(j,2,.58,0)))
    assert contact<.01,contact
    ys=[float(fall(f)[0][1,3]) for f in range(53)]
    assert ys[0]-ys[23]>1.48 and ys[23]<ys[26] and abs(ys[23]-ys[47])<.02
    feet=[float(low(q)) for f in range(53) for q in legs(fall(f)[0],f)]
    assert min(feet)>.015,min(feet)
    hits=[i for i in range(1,77) if flying(i-1)[1,3]>flying(i)[1,3]<=flying(i+1)[1,3]]
    assert hits==[40,62,76],hits
    palms={f:round(float(low(brace_arm(fall(f)[0],f))),5) for f in (17,21,23,26,40)}
    assert all(.08 < palms[i] < .12 for i in (21,23,26)),palms
    def gap(f):
        j,b=pair(f)
        a=elbow_points(j,1,t(f,784,795))[1]
        c=elbow_points(b,-1,pulse(f,714,729,798,807))[1]
        return round(float(c[0]-a[0]-.74),5)
    gaps={f:gap(f) for f in (735,782,789,795,798,805)}
    assert gaps[735]>.4 and abs(gaps[795])<.02 and gaps[805]>.1,gaps
    taps={i:measure_tap(phone_tap(i)) for i in TAPS}
    for i in TAPS:
        assert all(phone_tap(i+d)['tip'][2]>.05 for d in (-5,5))
    out=dict(brace=palms,shoulder_error=contact,hips=[ys[i] for i in (0,11,23,26,47)],min_foot=min(feet),
             foam_impacts=hits,elbow_gap=gaps,taps=taps,million_frame=next(i for i in range(REVEAL,1069) if screens(i)[0]>1000000))
    Path('../out/routes.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':verify()
