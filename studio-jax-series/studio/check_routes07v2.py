from episodes.ep07v2 import *

def verify():
    x0=push(0)[0]
    hand=limb(T(2.17,3,1.09)@Y(-35),0,88,-50)
    tip=(hand@T(0,-1,0))[0,3]
    assert abs(tip-(x0+2))<.12
    assert push(8)[0]<x0-.99
    assert chair_center(75)[0]-chair_center(49)[0]>2
    for f in range(996,1140):
        row=[table_z(f,i) for i in range(-2,3)]
        assert min(np.diff(row))>=2.7899
    assert max(np.diff(row))<2.791
    phone_pose=T(.14,3.64,3.07)@Y(180)@X(-8)
    _,arm=fingertip_pose(phone_pose,621)
    touch=(arm@T(-.49,-1,-.49))[:3,3]
    error=float(np.linalg.norm(touch-button(phone_pose)[:3,3]))
    assert error<.001
    report=dict(button_error=error,shove_tip=float(tip),seat_end=chair_center(75),desks=len(row)*2,
        spacing={str(f):[table_z(f,i) for i in range(-2,3)] for f in [996,1010,1044]},
        million_frame=next(f for f in range(REVEAL,885) if screens(f)[0]>1000000))
    Path('../out/routes.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':verify()
