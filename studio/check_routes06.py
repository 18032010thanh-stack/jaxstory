"""Compare cast attachments, floor contact, camera rays and the subscriber clock."""
from episodes.ep06 import *

def verify():
    report={}
    for f in range(5,36):
        m,h,q=pour(f)
        assert np.linalg.norm(point(h,0,-1,0)-point(q))<.68
    report['flow_target']=[0,0,-.65]
    report['stamp_y']=round(float(point(drag_pose(88),-.5,-3,.03)[1]),6)
    assert abs(report['stamp_y'])<.001
    report['shoe_travel']=float(drag_pose(113)[2,3]-drag_pose(88)[2,3])
    assert 2.8<report['shoe_travel']<2.82
    left,right=slap(133)
    report['high_five_gap']=float(np.linalg.norm(point(left[1],.49,-.82,0)-point(right[1],-.49,-.82,0)))
    assert report['high_five_gap']<.025
    for f in (1105,1125,1139):
        m,h=prod(f)
        report['poke_'+str(f)]=float(min(point(h,x,-1,z)[1] for x in (-.49,.49) for z in (-.49,.49)))
    assert report['poke_1105']>.5 and 0<report['poke_1125']<.02 and report['poke_1139']>.5
    camera(MARK,WIDTH,0,ANGLE,0,LENS)
    eye=np.array([0,EY,EZ])
    assert np.linalg.norm(engine.eye-eye)<.001
    errors=[]
    for x,d,z in ((1,4,-2),(-3,.15,.5),(2.5,1.6,-1)):
        a,b=project(x,d,z)
        errors.append(float(np.linalg.norm(np.cross([x,-d-EY,z-EZ],[a,-EY,b-EZ]))))
    report['max_ray_error']=max(errors)
    assert max(errors)<1e-6
    report['million_frame']=next(f for f in range(REVEAL,1052) if screens(f)[0]>1000000)
    Path('../out/routes.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
