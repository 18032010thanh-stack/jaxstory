"""Compare cast attachments, floor contact, camera rays and the subscriber clock."""
from episodes.ep06 import pour,drag_pose,slap,prod
from episodes.ep06v2 import *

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
    for f in (1105,1125,1134):
        m,h=prod(f)
        report['poke_'+str(f-223)]=float(min(point(h,x,-1,z)[1] for x in (-.49,.49) for z in (-.49,.49)))
    assert report['poke_882']>.5 and 0<report['poke_902']<.02 and report['poke_911']>.27
    sight(1.08,5.98)
    eye=np.array([0,H,E])
    assert np.linalg.norm(engine.eye-eye)<.001
    report['eye']=eye.tolist()
    errors=[]
    for x,d,z in ((1,4,-2),(-3,.15,.5),(2.5,1.6,-1)):
        a,b=x*H/(H+d),E+(z-E)*H/(H+d)
        errors.append(float(np.linalg.norm(np.cross([x,-d-H,z-E],[a,-H,b-E]))))
    report['max_ray_error']=max(errors)
    assert max(errors)<1e-6
    report['toe']={str(f):point(shoe_pose(f),0,0,.83).tolist() for f in [660,681,723,736]}
    assert report['toe']['723'][2]<report['toe']['681'][2]<report['toe']['660'][2]
    assert report['toe']['736'][2]>report['toe']['723'][2]
    report['flinch_frames']=[next(f for f in range(736,766) if pose(i,f)[2]>.1) for i in (1,0)]
    assert report['flinch_frames'][1]-report['flinch_frames'][0]==8
    report['million_frame']=next(f for f in range(REVEAL,1128) if screens(f)[0]>1000000)
    Path('../out/routes.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
