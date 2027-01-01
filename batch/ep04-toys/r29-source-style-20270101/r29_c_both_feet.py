"""Correct the true source C standing Dad stance; no rig/shape change or render."""
import bpy as b,math,json,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
from mathutils.bvhtree import BVHTree
S=b.context.scene;O=b.data.objects;D=O['DAD | R6']; P=D.pose.bones; B=O['First claim sign'];M=O['First claim sign lacquered placard']
names=('Left Leg','Right Leg');parts=[O[n+' | sculpt']for n in names]
def frame(f):S.frame_set(f);b.context.view_layer.update()
def points(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@x.co for x in m.vertices],[tuple(p.vertices)for p in m.polygons]
 finally:e.to_mesh_clear()
def low(o):return min(v.z for v in points(o)[0])
def basis(p):
 return D.matrix_world@p.parent.matrix@p.parent.bone.matrix_local.inverted()@p.bone.matrix_local
def actual_gap(o,ground):
 vv,_=points(o);z=min(v.z for v in vv);g=[]
 for pt in vv:
  if pt.z>z+.032:continue
  h,_,__,d=ground.ray_cast(pt+V((0,0,.30)),V((0,0,-1)),.8)
  if h is not None:g.append(pt.z-h.z)
 assert g,o.name
 return min(g)
def correct():
 rows=[];F=O['R23 Lounge support matched rug'];frame(45);ground=BVHTree.FromPolygons(*points(F))
 for f in range(45,92):
  frame(f);before={o.name:low(o)for o in parts};rel=D.matrix_world.inverted()@B.matrix_world
  target={n:(D.matrix_world@P[n].bone.matrix_local).to_quaternion()for n in names}
  for n in names:P[n].rotation_quaternion=basis(P[n]).to_quaternion().inverted()@target[n]
  b.context.view_layer.update()
  lows={o.name:low(o)for o in parts};D.location.z+=.043-min(lows.values());b.context.view_layer.update()
  B.matrix_world=D.matrix_world@rel;b.context.view_layer.update()
  gaps={o.name:actual_gap(o,ground)for o in parts}
  if max(gaps.values())>.019:
   print('C actual neutral stance still high',f,before,lows,gaps,flush=True)
  D.keyframe_insert('location',frame=f)
  for n in names:P[n].keyframe_insert('rotation_quaternion',frame=f)
  B.keyframe_insert('location',frame=f);B.keyframe_insert('rotation_quaternion',frame=f)
  board=BVHTree.FromPolygons(*points(M));hands={n:len(board.overlap(BVHTree.FromPolygons(*points(O[n]))))for n in ('Left Hand | sculpt','Right Hand | sculpt')}
  rows.append({'f':f,'before_true_leg_minZ':before,'actual_ground_sole_gaps':gaps,'palm_contact':hands})
 for o,prefix in ((D,{'location',*[f'pose.bones["{n}"].rotation_quaternion'for n in names]}),(B,{'location','rotation_quaternion'})):
  for fc in o.animation_data.action.fcurves:
   if fc.data_path in prefix:
    for k in fc.keyframe_points:
     if 45<=k.co.x<=91:k.interpolation='LINEAR'
    fc.update()
 return rows
if __name__=='__main__':
 d,j=map(Path,sys.argv[sys.argv.index('--')+1:]);r=correct();flags=[x for x in r if min(x['actual_ground_sole_gaps'].values())<.005 or max(x['actual_ground_sole_gaps'].values())>.019 or min(x['palm_contact'].values())<1]
 j.write_text(json.dumps({'rows':r,'flags':flags},indent=2)+'\n')
 print('Actual two-foot source correction',len(r),'flags',len(flags),'max gap',max(max(x['actual_ground_sole_gaps'].values())for x in r),flush=True)
 assert not flags,('must fix both original source standing soles, no approval',flags[:2])
 frame(45);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(d.resolve()),compress=True,relative_remap=True)
