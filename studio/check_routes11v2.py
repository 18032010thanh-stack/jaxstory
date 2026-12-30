from episodes.ep11v2 import *
from prevention import measure_tap
from pathlib import Path
import json
j,m,q=fall(0)
contact=float(np.linalg.norm(pt(q,0,-1,0)-pt(j,2,.58,0)))
assert contact<.01
hips=[float(fall(f)[0][1,3]) for f in (0,10,23,26,31)]
assert hips[2]<hips[3] and hips[0]-hips[2]>1.48
assert all(low(k)>.01 for f in range(32) for k in legs(fall(f)[0],f))
tap=measure_tap(phone_tap(279))
assert min(phone_tap(i)['tip'][2] for i in (274,284))>.05
Path('../out/routes.json').write_text(json.dumps(dict(shoulder=contact,hips=hips,tap=tap,million=next(f for f in range(REVEAL,351) if clock.screens(f)[0]>1e6)),indent=2))
