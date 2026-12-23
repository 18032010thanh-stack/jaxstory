"""EP04 V2 contact checks on the same transforms and times as the picture."""
from episodes.ep04 import *
from episodes.ep04_montage import flip_pose,launch

def verify():
    distances={}
    for side in [-1,1]:
        path=np.array([rival_pos(f,side) for f in range(752,1091)])
        assert np.max(np.abs(path[:,0]))<4.4 and path[:,1].min()>5.5
        assert np.linalg.norm(np.diff(path,axis=0),axis=1).max()<.24
        early=np.array([taunt_pos(f,side) for f in range(25,165)])
        assert early[0,1]>8 and early[-1,1]<0
        assert np.min(early[:,0]-JX)>3
        release=1010+(3 if side<0 else 0)
        p=np.array([boast_phone(f,side)[:3,3] for f in range(release,1045)])
        assert p[0,1]>2 and .04<p[-1,1]<.13
        assert np.linalg.norm(np.diff(p,axis=0),axis=1).max()<.65
        distances[str(side)]=p[-1].tolist()
    assert abs(distances['1'][0]-distances['-1'][0])>2
    for k in (452,499):
        for f in range(k,k+12):
            grip=(launch(T(0,3.02,0),f-k)@T(0,-1.33,0))[:3,3]
            assert np.allclose(grip,flip_pose(f)[0])
        path=np.array([flip_pose(f)[0] for f in range(k,k+44)])
        assert np.linalg.norm(np.diff(path,axis=0),axis=1).max()<.75
    pos,z=flip_pose(544)
    assert z==-360 and abs(pos[1]-.29*2.87-2.52)<.005
    assert np.allclose(pos,flip_pose(555)[0])
    Path('../out/routes.json').write_text(json.dumps(dict(phones=distances,bottle=pos.tolist())))
if __name__=='__main__':verify()
