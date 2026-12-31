import os
import bpy as B,math,json
from pathlib import Path
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;Son=B.data.objects['Son'];g=B.data.objects['DS.fridge grip'];C=s.camera;arm=B.data.objects['Son | Right Arm'];pivot=next(o for o in Son.children if o.type=='EMPTY' and 'Right Arm' in o.name)
def exact(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();v=[e.matrix_world@z.co for z in m.vertices];f=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return v,f
def palm():
 q,_=exact(arm);p=pivot.matrix_world.translation;a=sorted(q,key=lambda x:(x-p).length,reverse=True)[:max(1,len(q)//3)];return sum(a,V((0,0,0)))/len(a)
def aim(t):
 p=pivot.matrix_world.translation.copy();a=palm()-p;b=V(t)-p
 if a.length>.0001 and b.length>.0001:pivot.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@pivot.matrix_world;pivot.keyframe_insert('rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
base={}
for f in range(236,261):s.frame_set(f+1);base[f]=(Son.location.copy(),pivot.rotation_quaternion.copy())
rec=[];last=V((0,0,0));qr=None
for f in range(236,261):
 s.frame_set(f+1);Son.location=base[f][0];pivot.rotation_quaternion=base[f][1];B.context.view_layer.update()
 if f<=244:
  vv,ff=exact(g);q=sum(vv,V((0,0,0)))/len(vv);q.z=min(p.z for p in vv)+.10;q.y-=.19
  # Solve true distal reach sphere with no scale/rig stretch, keeping both feet at same ground z. Then refine
  # actual nearest surface in XY, not just an ideal wrist centre.
  pp=pivot.matrix_world.translation.copy();L=(palm()-pp).length;h=q-pp;h.z=0;r=math.sqrt(max(.08,L*L-(q.z-pp.z)**2));delta=h.normalized()*(h.length-r);Son.location+=delta;B.context.view_layer.update();aim(q)
  for i in range(4):
   a,_=exact(arm);tree=BVHTree.FromPolygons(vv,ff);near=min((tree.find_nearest(p)[3],p,tree.find_nearest(p)[0]) for p in a)
   if near[0]<.02:break
   shift=(near[2]-near[1]);shift.z=0;Son.location+=shift*.85;B.context.view_layer.update();aim(q)
  a,af=exact(arm);tree=BVHTree.FromPolygons(vv,ff);gap=min(tree.find_nearest(p)[3] for p in a);overlap=len(tree.overlap(BVHTree.FromPolygons(a,af)));rec.append({'ordinal':f,'real_hand_handle_surface_gap':gap,'surface_overlap_pairs':overlap});last=Son.location-base[f][0];qr=pivot.rotation_quaternion.copy()
 else:
  u=max(0,min(1,(f-244)/8));u=u*u*(3-2*u);Son.location+=last*(1-u)
  if qr is not None and f<=252:pivot.rotation_quaternion=qr.slerp(base[f][1],u)
 Son.keyframe_insert('location',frame=f+1);pivot.keyframe_insert('rotation_quaternion',frame=f+1)
# Source source camera holds back-facing presentation while he opens; actor in right half, refrigerator fully in left.
# Preserve exact R/P accepted g276 camera key, adjust only approach through g260.
for f in [236,260]:
 s.frame_set(f+1);C.location=(4.10,-12.15,4.55);C.rotation_euler=(V((4.8,-.2,4.0))-C.location).to_track_quat('-Z','Y').to_euler();C.data.lens=27.0;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
s.frame_set(277);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14S1.blend'),compress=True,relative_remap=False);(P/'qa/R14S1_grip.json').write_text(json.dumps(rec,indent=2))
