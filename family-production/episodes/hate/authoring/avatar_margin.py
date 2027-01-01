"""Keep a real finger over the anonymous icon's far edge, and keep the anonymous head itself legible, all 31 source pairs."""
import bpy as b,numpy as np,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();s=b.context.scene;dg=b.context.evaluated_depsgraph_get();A=s.objects['DAD | R6'];arm=A.pose.bones['Left Arm'];motions={};stats={}
def mesh(n):
 o=s.objects[n].evaluated_get(dg);me=o.to_mesh();vs=[o.matrix_world@v.co for v in me.vertices];me.calc_loop_triangles();tr=[t.vertices[:]for t in me.loop_triangles];o.to_mesh_clear();return vs,tr
def go(f,dd,solve):
 s.frame_set(f);cam=s.camera;co=cam.matrix_world.translation;U=cam.matrix_world.to_quaternion();v,tr=mesh('Left Hand | sculpt');current=sum(v,V())/len(v);sh=A.matrix_world@arm.head;armq=(A.matrix_world@arm.matrix).to_quaternion()
 def mv(d):
  # Move target horizontally in image plane by specified fraction of actual camera field at hand distance.
  z=cam.matrix_world.inverted()@current;field=(-z.z)*18/cam.data.lens;goal=current+U@V((-d*field,0,0));ray=(goal-co).normalized();L=(current-sh).length;t=(sh-co).dot(ray);per=co+ray*t;dl=(per-sh).length;h=math.sqrt(max(0,L*L-dl*dl));opts=[co+ray*(t+sg*h)for sg in [-1,1]];pt=min(opts,key=lambda q:(q-current).length)if dl<=L else sh+(per-sh).normalized()*L;return (current-sh).rotation_difference(pt-sh)
 if not solve:
  R=mv(dd);motions[f]=arm.rotation_quaternion@(armq.inverted()@R@armq);return
 vv,tt=mesh('Left Arm | sculpt');B=BVHTree.FromPolygons(v+vv,tr+[tuple(j+len(v)for j in t)for t in tt],all_triangles=True);orig=s.objects['Anonymous silhouette head'].matrix_world;dmat=s.objects['Anonymous silhouette disk'].matrix_world
 samples=[(u/8,v/8)for u in range(-8,9)for v in range(-8,9)if u*u+v*v<=64];points={'head':[orig@V((x*.177,y*.201,0))for x,y in samples],'disk':[dmat@V((x*.55,y*.55,0))for x,y in samples]}
 for D in dd:
  R=mv(D).inverted();oldco=sh+R@(co-sh);cs={}
  for n,pts in points.items():
   nn=0
   for pt in pts:
    dir=R@(pt-co);hit=B.ray_cast(oldco,dir.normalized(),dir.length-.002)
    nn+=hit[2]is not None
   cs[n]=nn/len(pts)
  stats.setdefault(str(D),[]).append(cs)
values=[.025,.035,.045,.055,.065,.075,.085,.095,.105,.115,.125,.135]
for f in [56,64,71,79,86]:go(f,values,True)
def score(v):
 # Reference legible head, natural left fingertip. No complete loss of gesture and never >50% head cover.
 r=stats[str(v)];return sum((x['head']-.25)**2*.7+(x['disk']-.25)**2*.32+float(x['head']>.54)*.4+float(x['disk']<.08)*.9 for x in r)
pick=.055;assert all(.01<=v['disk']<=.55 and v['head']<.6 for v in stats[str(pick)]);print('candidate',pick,stats[str(pick)],flush=True)
for f in range(56,87):go(f,pick,False)
for f,r in motions.items():arm.rotation_quaternion=r;arm.keyframe_insert('rotation_quaternion',frame=f)
for fc in A.animation_data.action.fcurves:
 if fc.data_path=='pose.bones["Left Arm"].rotation_quaternion':
  for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);(p/'margin-source-note.json').write_text(json.dumps({'tested_shifts':stats,'choice':pick,'concern':'Real hand intersects avatar margin, icon center remains readable; check pixel witness separately.'},indent=1));b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p/'S01/native.blend'),compress=True,relative_remap=False)
