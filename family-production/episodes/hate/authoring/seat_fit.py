"""Fit the split-free chair pan to actual underside of native Dad; no simple bbox acceptance."""
import bpy as b,json,os,numpy as np
from pathlib import Path
from mathutils import Vector as V
p=Path(os.environ['FAMILY_EPISODE_WORK']).resolve()/'S01';s=b.context.scene;s.frame_set(1);c=s.objects['Dad chair support cushion'];x=.7
# Shift leading edge behind both thighs (their maximum posterior Y measured 2.0837).
# Keep a stable flat-topped cushion and native rigid legs outside the hip envelope.
for v in c.data.vertices:v.co.y*=1.45/1.9
c.location.y=2.13+1.45/2;c.location.z=3.25;c.data.update();b.context.view_layer.update()
def binds(f):
 s.frame_set(f);dg=b.context.evaluated_depsgraph_get();ce=c.evaluated_get(dg);mi=ce.matrix_world.inverted();corn=[ce.matrix_world@V(q)for q in ce.bound_box];xy=[(min(q[j] for q in corn),max(q[j]for q in corn))for j in (0,1)]
 scores=[];an={}
 for name in ['Torso | sculpt','Left Leg | sculpt','Right Leg | sculpt']:
  obj=s.objects[name].evaluated_get(dg);m=obj.to_mesh();xyz=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',xyz);tr=np.array(obj.matrix_world);points=xyz.reshape(-1,3)@tr[:3,:3].T+tr[:3,3];obj.to_mesh_clear()
  pts=points[(points[:,0]>=xy[0][0])&(points[:,0]<=xy[0][1])&(points[:,1]>=xy[1][0])&(points[:,1]<=xy[1][1])&(points[:,2]<4.1)];gap=[]
  for x,y,z in pts:
   yes,q,_,_=ce.ray_cast(mi@V((x,y,4.25)),mi.to_3x3()@V((0,0,-1)))
   if yes:gap.append(float(z-(ce.matrix_world@q).z))
  an[name]={'projected_lower_samples':len(gap),'minimum_surface_gap':min(gap)if gap else None,'at_or_below_surface':sum(t<.004 for t in gap)}
  if gap:scores.append(min(gap))
 return min(scores),an
first,_=binds(1);c.location.z+=first+.004;b.context.view_layer.update()
# Refit physical chair legs; no extending above the top or hanging beyond footprint.
bottom=c.location.z-.17
for o in s.objects:
 if o.name.startswith('Chair ash leg'):
  o.location.y=2.34 if o.location.y<2.7 else 3.39;o.location.z=bottom/2;o.scale.z=bottom/3.5
bk=s.objects['Chair curved back'];bk.location.y=3.54;bk.location.z=c.location.z+1.0
b.context.view_layer.update()
measured=[]
for f in [1,25,56,86,118,151,162,181,191]:
 q,an=binds(f);assert -.015<=q<=.035,(f,q);assert an['Left Leg | sculpt']['projected_lower_samples']==0 and an['Right Leg | sculpt']['projected_lower_samples']==0,(f,an);measured.append({'frame':f,'minimum':q,'parts':an})
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p/'native.blend'),compress=True,relative_remap=False)
(p/'surface-fit-receipt.json').write_text(json.dumps({'result':'localized contact only, not an overall picture or physical signoff','chair_front_y':2.13,'native_sit_check':measured},indent=1))
