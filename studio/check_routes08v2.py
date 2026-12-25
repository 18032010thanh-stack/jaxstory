from episodes.ep08v2 import *
from prevention import measure_tap
from pathlib import Path
import json
def verify():
    j,b,hand=impact(0)
    err=float(np.linalg.norm(pt(hand,0,-1,0)-pt(j,2,.58,0)))
    assert err<.02,err
    y=[float(impact(f)[0][1,3]) for f in range(52)]
    assert min(y)<1.56 and y[22]<y[25] and y[0]-y[22]>1.45
    assert abs(y[49]-y[22])<.02 and impact(95)[0][1,3]>2.99
    legs=[floor_y(l) for f in range(52) for l in slip(f,impact(f)[0])]
    assert min(legs)>-.02,min(legs)
    taps={f:measure_tap(phone_tap(f)) for f in TAPS}
    for f in TAPS:assert phone_tap(f-5)['tip'][2]>.05 and phone_tap(f+5)['tip'][2]>.05
    assert skidding(45)[1,3]<.11
    story=dict(contact_error=err,seat_y=y[22],settle_y=y[49],min_foot=float(min(legs)),taps=taps,
               overtakes_million=next(f for f in range(REVEAL,1080) if screens(f)[0]>1000000))
    Path('../out/routes.json').write_text(json.dumps(story,indent=2))
if __name__=='__main__':verify()
