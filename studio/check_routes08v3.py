"""Check the three silent tests before the morning reunion."""
from episodes.ep08v3 import *
from pathlib import Path
import json

landing=parcel(32)
assert np.isclose(landing[1]-.56,2.27,atol=.02)
assert -3.8 < landing[0] < -1.5 and .4 < landing[2] < 1.8
orange=np.array([roll(f) for f in range(254,360)])
clearance=np.linalg.norm((orange-B)[:,[0,2]],axis=1).min()-.55-.56
assert clearance>0 and np.argmax(orange[:,1])+254==319
assert np.allclose(save(599),B) and save(626)[1]>TOP+.7 and np.allclose(save(685),B)
assert screens(861)[0]<1000000==screens(862)[0]<screens(863)[0]
report=dict(parcel_landing=landing.tolist(),landing_frame=32,orange_clearance=float(clearance),
            orange_apex_frame=319,bite=406,impact=622,
            bell_positions={f:save(f).tolist() for f in [599,612,622,626,651,685]},
            first_million=862,ring=944,embrace=1049)
Path('../out/routes.json').write_text(json.dumps(report,indent=2))
