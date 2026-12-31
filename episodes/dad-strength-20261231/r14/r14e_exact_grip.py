import os
import bpy as B,math,json
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];gri=B.data.objects['DS.fridge grip'];h=B.data.objects['R14.weak sculpt Right Hand']
def geom(ob):
 e=ob.evaluated_get(B.context.evaluated_depsgraph_get());a=e.to_mesh();q=[e.matrix_world@v.co for v in a.vertices];p=[x.vertices[:] for x in a.polygons];e.to_mesh_clear();return q,p
def cen(o):
 q,_=geom(o);return V(tuple(sum(v[i] for v in q)/len(q) for i in range(3)))
def aim(pb,t):
 q=D.matrix_world.inverted()@cen(h);p=pb.head.copy();v=D.matrix_world.inverted()@t-p
 pb.matrix=Matrix.Translation(p)@(q-p).rotation_difference(v).to_matrix().to_4x4()@Matrix.Translation(-p)@pb.matrix;B.context.view_layer.update()
def gap():
 hp,_=geom(h);vp,fp=geom(gri);tree=BVHTree.FromPolygons(vp,fp,all_triangles=False);best=min(tree.find_nearest(p)[3] for p in hp);return best
r=[]
# Read entire existing native root positions first, so new keyed corrections don't corrupt later source interpolation.
orig={}
for f in range(106):s.frame_set(f+1);orig[f]=D.location.copy()
last=V((0,0,0))
for f in range(0,106):
 s.frame_set(f+1);B.context.view_layer.update()
 if f<81:
  pb=D.pose.bones['Right Arm'];v=cen(gri);target=v.copy();target.x-=.09;target.y-=.075;target.z=max(v.z-.58,min(v.z+.58,cen(h).z))
  for j in range(5):
   aim(pb,target);diff=target-cen(h);D.location.x+=diff.x*.88;D.location.y+=diff.y*.88;B.context.view_layer.update()
  last=D.location-orig[f];D.keyframe_insert(data_path='location',frame=f+1);pb.keyframe_insert(data_path='rotation_quaternion',frame=f+1);r.append({'frame':f,'actual_evaluated_palm_to_grip_mesh_clearance':gap(),'root_shift_vs_R14D':list(last),'same_rig':True})
 else:
  a=1-max(0,min(1,(f-81)/15));a=a*a*(3-2*a);D.location=orig[f]+last*a;D.keyframe_insert(data_path='location',frame=f+1)
# Save candidate and exact contact metric. If it doesn't meet physics, don't call approved.
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14E.blend'),compress=True,relative_remap=False)
(P/'qa/R14E_S01_physical-grip.json').write_text(json.dumps(r,indent=2));print('grip physical',max(t['actual_evaluated_palm_to_grip_mesh_clearance'] for t in r),sum(t['actual_evaluated_palm_to_grip_mesh_clearance'] for t in r)/len(r),flush=True)

