from episodes.ep10v3 import *
from pathlib import Path
import json
path=[host(f) for f in range(51)]
assert path[-1][0][2,3]-path[0][0][2,3]>2
soles=[float(min(map(low,feet))) for m,feet,leg in path]
kicks=[dancer(f,0) for f in range(330)]
for m,feet,*_ in kicks:
    assert abs(low(feet[1])-.025)<.002
    assert low(feet[0])>=.024
assert all(brow(f)>.98 and q[2]==62 for f,q in enumerate(kicks) if 65<=f<=83)
assert kicks[137][2]==kicks[231][2]==83 and kicks[295][2]<31
# Mimi follows four frames behind Ziggy. Check the windup and full extension.
assert 80<dancer(312,1)[2]<94 and dancer(316,1)[2]==94
Path('../out/routes.json').write_text(json.dumps(dict(host_sole=[min(soles),max(soles)],
      supporting_foot=.025,angles=[(f,round(k[2],2)) for f,k in enumerate(kicks) if f%5==0]),indent=2))
