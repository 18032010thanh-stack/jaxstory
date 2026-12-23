"""Production checks. Evaluate these contacts in the review sheet as well."""
from episodes.ep05 import *
def verify():
    report={}
    for f in (37,46):
        sole=point(boot(f),0,-.0075,0)
        top=2.05*1.293*(1-.956*phase(f,37,HIT))
        report['shoe_to_hotel_'+str(f)]=float(sole[1]-top)
        assert abs(sole[1]-top)<.048 and abs(sole[0]-CENTER)<.001
    # Check the car has already crossed behind the lens at impact.
    assert car_z(37)-.66>6.8
    report['taxi_z']=car_z(37)
    for f in (101,119,126,135):
        m,a,t,s=tower_hand(f)
        roof=point(t@T(0,-1.82+.86*s,0)@Z(7*s),0,3.15*.573*(1-.48*s),0)
        gap=np.linalg.norm(roof-point(a,0,-1,0))
        report['roof_to_palm_'+str(f)]=float(gap)
        assert gap<.143
    for f in (406,445):
        m,q,hand,a,b=assembly(f)
        assert np.linalg.norm(point(q,0,-1,0)-hand)<.004 and hand[1]>BASE+.54
        assert assembly(f+10)[2][1]>hand[1]+.28
        report['assembly_anchor_'+str(f)]=hand.tolist()
    assert [f for f in range(LOAD,REVEAL) if screens(f)[1]==99][0]<=CLICK
    report['clicked_frames']=REVEAL-CLICK
    report['first_million']=next(f for f in range(REVEAL,953) if screens(f)[0]>1000000)
    assert len(ASSETS)>=30
    for key in ASSETS:load(key)
    report['verified_glbs']=len(ASSETS)
    print('EP05 contacts',report)
    Path('../out/routes.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
