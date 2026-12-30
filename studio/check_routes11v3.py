from episodes.ep11v3 import *
import json
from pathlib import Path
poses=[school_pose(f) for f in range(103)]
clearance=[float(min(low(q) for q in feet)) for m,feet,leg in poses]
assert min(clearance)>.018 and max(clearance)<.025
assert poses[-1][0][2,3]-poses[78][0][2,3]>2.8
path=[m[:3,3].tolist() for m,feet,leg in poses]
assert all(abs(x)<1 for x,y,z in path)
Path('../out/routes.json').write_text(json.dumps(dict(sole_min=min(clearance),sole_max=max(clearance),path=path[::5],bell=278),indent=2))
