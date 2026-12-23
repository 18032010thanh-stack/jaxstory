"""Contact checks for EP05 V3. The final visual check uses the actual MP4."""
from episodes.ep05 import *
def verify():
    report={}
    report['hotel_clearance']=CENTER-.92-(2.19+.83/2)
    assert report['hotel_clearance']>0 and STEP+.535/RATIO < CENTER-.92
    assert abs(point(boot(60),0,-.0075,0)[1])<.003
    widths=[pullback(f)[0] for f in range(693,782)]
    assert all(a<b for a,b in zip(widths,widths[1:]))
    report['pullback_frames']=len(widths)
    report['share_frame']=802
    assert np.linalg.norm(point(share_pose(802)[2],-.49,-1,.49)-point(share_phone(),.394,-.842,.054))<.001
    assert car_z(60)-.66>6.8
    report['taxi_z']=car_z(60)
    for f in range(108,145):
        m,arms,t,w,k=tower_hand(f)
        for i,sign in enumerate((-1,1)):
            inner=point(arms[i],-sign*.49,-1,0)
            gap=float(np.linalg.norm(inner-point(t,sign*w,0,0)))
            assert gap<.001
        if f in (108,120,127,135,144):report['tower_width_'+str(f)]=float(2*w)
    assert report['tower_width_135'] < .4*report['tower_width_120']
    for start,lock,stop in ((376,406,420),(420,445,458)):
        for f in range(start,stop):
            m,q,hand,a,b=assembly(f)
            assert np.linalg.norm(point(q,0,-1,-.48)-hand)<.001
            peg=point(prop_pose(f),0,ROOF if lock==406 else CROWN,0)
            if f<=lock:assert np.linalg.norm(peg-hand)<.001
            else:assert hand[1]+.001>=peg[1]
        assert assembly(lock+10)[2][1]>peg[1]+.28
        report['assembly_anchor_'+str(lock)]=peg.tolist()
    assert np.allclose(prop_pose(419),T(0,BASE,0)@S(RATIO)@T(CENTER,0,-.66))
    assert np.allclose(prop_pose(457),mount(CHASSIS))
    assert np.allclose(point(tube(mount(CHASSIS),0,0)),point(tube(mount(CHASSIS),51,0)))
    assert [f for f in range(LOAD,REVEAL) if screens(f)[1]==99][0]<=CLICK
    report['clicked_frames']=REVEAL-CLICK
    report['first_million']=next(f for f in range(REVEAL,953) if screens(f)[0]>1000000)
    assert len(ASSETS)>=30
    for key in ASSETS:load(key)
    report['verified_glbs']=len(ASSETS)
    print('EP05 contacts',report)
    Path('../out/routes.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
