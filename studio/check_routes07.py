from episodes.ep07 import *
def contact(hand,side):
    p=point(hand,0,-1,-.49)
    miss=math.hypot(p[0]-side*1.5,p[2]-1.15)
    assert miss<.3 and abs(p[1]-hand_y(58))<.001,(p,miss)
    return round(miss,4)
samples={}
for f in [27,660]:
    samples[f]=contact(rival(f)[1],1)
for f,side in NOTES:
    if 320<=f<383:continue
    a=98-40*note(f,side)
    samples[f]=contact(arm(T(0,3.03,0),side,a),side)
assert np.linalg.norm(point(share_pose(802)[2],-.49,-1,.49)-point(share_phone(),.394,-.842,.054))<.001
Path('../out/routes.json').write_text(json.dumps(dict(hit_offsets=samples,pad_radius=.695,
    share=467,first_million=next(i for i in range(REVEAL,611) if screens(i)[0]>1000000)),indent=2))
