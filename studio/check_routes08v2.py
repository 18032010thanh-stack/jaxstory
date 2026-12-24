"""Verify contacts on the same animation functions used in the shot and replay."""
from episodes.ep08v2 import *
for f in range(532,547):
    assert plate(f)[0][1]>plate(f+1)[0][1]
for f in range(547,565):
    assert np.linalg.norm(plate(f)[0]-catcher(f+25)[2]-[0,.06,0])<.001
assert plate(547)[0][0]>TABLE+1
assert all(pillow_pose(i)[0][2]<pillow_pose(i+1)[0][2] for i in range(578,617))
assert np.linalg.norm(pillow_pose(617)[0][[0,2]]-LAND[[0,2]])<.001
assert pillow_pose(619)[1]<.6<pillow_pose(625)[1]
assert np.linalg.norm(return_pose(969)[2]-HOME)<.001
for f in range(HIT,663):
    p,s,*_=pillow_pose(f)
    root=point(stumble(f)[0])
    assert np.linalg.norm(root-p-[0,1.02+.357*s,0])<.001
assert screens(MILLION)[0]==1000000 and screens(MILLION-1)[0]<1000000
assert 2.72*1.90>4
def fmt(p):return p.round(3).tolist()
report=dict(pillow={i:fmt(pillow_pose(i)[0]) for i in [578,584,592,602,610,617,619,625,650]},
            plate={i:fmt(plate(i)[0]) for i in [504,516,532,547,555,564]},
            first_million=MILLION,seat=HIT,contact=547)
Path('../out/routes.json').write_text(json.dumps(report,indent=2))
