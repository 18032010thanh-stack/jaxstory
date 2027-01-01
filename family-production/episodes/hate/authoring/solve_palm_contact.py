from pathlib import Path
import bpy as b,json,math,sys
from mathutils import Vector as V,Quaternion as Q,Matrix as M
from mathutils.kdtree import KDTree
import numpy as np
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve()/'S01';s=b.context.scene;dad=b.data.objects['DAD | R6']
def pts(n):
 o=b.data.objects[n].evaluated_get(b.context.evaluated_depsgraph_get());m=o.to_mesh();v=[o.matrix_world@x.co for x in m.vertices];o.to_mesh_clear();return v
def av(v):return sum(v,V())/len(v)
def rot(bone,xyz,f):
 pb=dad.pose.bones[bone];q=pb.bone.matrix_local.to_quaternion();x,y,z=map(math.radians,xyz);pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q.inverted()@Q((0,0,1),z)@Q((0,1,0),y)@Q((1,0,0),x)@q;pb.keyframe_insert('rotation_quaternion',frame=f)
for f in [1,12,32,55,70,87,104,118,128,145,151,162,181,191]:
 for n,sgn in [('Right Leg',1),('Left Leg',-1)]:rot(n,(-27,sgn*3,0),f)
s.frame_set(1);q=min(min(x.z for x in pts(n)) for n in ['Right Leg | sculpt','Left Leg | sculpt']);dad.location.z-=q;b.context.view_layer.update()
# Author palm target using the actual transformed upper-arm skin mesh, not a guessed IK locator.
def pose_solve(f,fraction):
 s.frame_set(f); d=b.context.evaluated_depsgraph_get();pb=dad.pose.bones['Right Arm'];shoulder=dad.matrix_world@pb.head
 rel=list(pts('Right Hand | sculpt'));lc=pts('Left Arm | sculpt');hc=av(rel);lc_v=av(lc)
 target_center=V((.45,-.47,lc_v.z+.42)); candidates=[v for v in lc if v.z>lc_v.z-.10 and v.y<lc_v.y+0.15]
 targ=min(candidates,key=lambda v:(v-target_center).length); radius=(hc-shoulder).length
 # Measure rigid-group rotation for hand contact with visible front/medial bicep.
 # Solve candidates directly on transformed donor points, retain palm on near side and outside mesh.
 kd=KDTree(len(lc))
 for i,v in enumerate(lc):kd.insert(v,i)
 kd.balance();sample=rel[::max(1,len(rel)//90)];source=(hc-shoulder).normalized();best=None
 for dx in [-.3,0,.26,.48,.72]:
  for dy in [-1,-.72,-.50,-.22,0]:
   for dz in [-.16,.14,.45,.70]:
    t=targ+V((dx,dy,dz));quat=source.rotation_difference((t-shoulder).normalized());nc=shoulder+quat@(hc-shoulder);short=min(kd.find(shoulder+quat@(v-shoulder))[2] for v in sample)
    # Avoid pushing hand too far into bicep; favor 0.04-unit tangency and visible camera-side approach.
    cp=kd.find(nc)[2];score=8*abs(short-.045)+2*abs(cp-.55)+.14*(nc-targ).length+.3*max(0,nc.y-targ.y)+.08*quat.angle
    if best is None or score<best[0]:best=(score,quat,short,cp)
 delta=Q().slerp(best[1],fraction);w=dad.matrix_world@pb.matrix
 new=M.Translation(shoulder)@delta.to_matrix().to_4x4()@M.Translation(-shoulder)@w;pb.matrix=dad.matrix_world.inverted()@new;b.context.view_layer.update();pb.keyframe_insert('rotation_quaternion',frame=f)
 meas=min(kd.find(v)[2] for v in pts('Right Hand | sculpt'))
 return [f,round(meas,4),round(best[2],4),tuple(round(v,3) for v in targ)]
rows=[pose_solve(f,m) for f,m in [(151,.1),(157,.53),(162,1),(169,1),(176,1),(181,1),(187,1),(191,1)]]
# Move the monitor insert camera beyond donor Dad’s arm; allow the WHOLE profile+screen border within native 9:16 horizontal FOV.
cam=b.data.objects['A02 unknown sender insert'];cam.animation_data_clear();cam.data.lens=29
panel=b.data.objects['Anonymous profile display'];s.frame_set(56);t=panel.matrix_world.translation
for f,loc in [(56,(5.7,4.9,6.75)),(86,(5.4,4.65,6.62))]:
 cam.location=loc;cam.rotation_quaternion=(t-V(loc)).to_track_quat('-Z','Y');cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
s.frame_set(1);s.camera=b.data.objects['A01 insult two shot'];b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p/'native.blend'),compress=True,relative_remap=False)
(p/'contact-repair.json').write_text(json.dumps({'method':'evaluated native sculpt palm-to-bicep nearest vertex at chosen sample; not a visual PASS','measured_after':rows,'foot_root_correction':q},indent=1))
