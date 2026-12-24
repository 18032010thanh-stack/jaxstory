"""Contact geometry, cut cadence and ownership of the only bridging piece."""
from episodes.ep07v2 import *
assert abs(H*sin(radians(angle(5)))+W-STEP)<1e-6
assert H+W<2*STEP and angle(15,last=True)==90
assert angle(33-28)==GAP and angle(951-946)==GAP
assert np.allclose(steal(20)[2],pivot(0,0,0,0),atol=.00001)
assert point(steal(35)[2])[1]>DESK+H
m,h=push(946)
p=point(h,.49,-1,.48)
assert abs(p[0])<W/2 and DESK<p[1]<DESK+H and abs(p[2])<=D/2+.005,p
distances=[math.dist(bend(i),bend(i+1)) for i in range(-9,46)]
assert np.allclose(distances,STEP) and abs(bend(32)[1])<1e-5
assert all(bend(i)[0]<bend(i+1)[0] for i in range(-8,41))
assert np.linalg.norm(point(share_pose(802)[2],-.49,-1,.49)-point(share_phone(),.394,-.842,.054))<.001
Path('../out/routes.json').write_text(json.dumps(dict(exit_frames=[480,540,640],wave_step=STEP,missing_clearance=round(2*STEP-H-W,3),
    yellow_contact=946,blue_contact=951,grip=p.round(4).tolist(),first_million=next(f for f in range(REVEAL,END) if screens(f)[0]>1000000)),indent=2))
