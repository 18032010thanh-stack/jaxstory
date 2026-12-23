"""On the EGL worker, verify phone release, floor and the two running lanes."""
from episodes.ep04 import *
def verify():
    distances={}
    for side in [-1,1]:
        path=np.array([rival_pos(f,side) for f in range(752,1091)])
        assert np.max(np.abs(path[:,0]))<4 and path[:,1].min()>6
        assert np.linalg.norm(np.diff(path,axis=0),axis=1).max()<.24
        p=[boast_phone(f,side)[:3,3] for f in range(1010,1045)]
        assert p[0][1]>2 and .04<p[-1][1]<.13
        distances[str(side)]=p[-1].tolist()
    p=np.array([dropped(f)[:3,3] for f in range(82,173)])
    assert p[:,1].min()>.04 and p[21,1]<.1 and p[-1,1]>2
    assert np.linalg.norm(np.diff(p,axis=0),axis=1).max()<.6
    Path('../out/routes.json').write_text(json.dumps(dict(phones=distances,low=float(p[:,1].min()))))
if __name__=='__main__':verify()

