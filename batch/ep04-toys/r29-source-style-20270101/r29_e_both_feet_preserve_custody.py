"""Actual source E standing Dad: native leg orientation + measured re-seat.
Preserve complete original upper body/canonical rig and exact relative prop grips,
unchanged camera, no new geometry and no rendering.
"""
import bpy as b,math,json,sys
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as PJ
S=b.context.scene;O=b.data.objects;D=O['DAD | R6'];P=D.pose.bones
props=(O['First gate sign'],O['P01 unique carry-size fire engine'])
parts=(O['First gate sign lacquered placard'],O['P01 unique carry-size fire engine mesh 0'])
legs=('Left Leg','Right Leg');feet=[O[n+' | sculpt']for n in legs]
def frame(f):S.frame_set(f);b.context.view_layer.update()
def geo(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices)for p in m.polygons]
 finally:e.to_mesh_clear()
def bt(o):return BVHTree.FromPolygons(*geo(o))
def low(o):return min(v.z for v in geo(o)[0])
def basis(p):return D.matrix_world@p.parent.matrix@p.parent.bone.matrix_local.inverted()@p.bone.matrix_local
def gap(o,ground):
 v,_=geo(o);z=min(q.z for q in v);gs=[]
 for pt in v:
  if pt.z>z+.035:continue
  h,_,__,___=ground.ray_cast(pt+V((0,0,.30)),V((0,0,-1)),.8)
  if h is not None:gs.append(pt.z-h.z)
 assert gs,o.name
 return min(gs)
def center(o):return sum(geo(o)[0],V())/len(geo(o)[0])
def matrix_err(a,b):return max(abs(x-y)for r,z in zip(a,b)for x,y in zip(r,z))
def frame_projection():
 cam=S.camera;return {o.name:tuple(PJ(S,cam,center(o)))for o in [O['R6 | Head'],*parts]}
def fit():
 frame(126);ground=bt(O['R23 Lounge support matched rug']);rows=[]
 for f in range(126,172):
  frame(f);cam=S.camera.matrix_world.copy();proj0=frame_projection();oldZ=D.location.z
  rel={o.name:D.matrix_world.inverted()@o.matrix_world for o in props}
  old_upper={p.name:p.rotation_quaternion.copy()for p in P if p.name not in legs}
  q0={n:gap(O[n+' | sculpt'],ground)for n in legs}
  target={n:(D.matrix_world@P[n].bone.matrix_local).to_quaternion()for n in legs}
  for n in legs:P[n].rotation_quaternion=basis(P[n]).to_quaternion().inverted()@target[n]
  b.context.view_layer.update()
  D.location.z+=.043-min(low(o)for o in feet);b.context.view_layer.update()
  for o in props:o.matrix_world=D.matrix_world@rel[o.name]
  b.context.view_layer.update()
  gaps={o.name:gap(o,ground)for o in feet};assert all(.005<=v<=.019 for v in gaps.values()),(f,gaps)
  cross=[];hands={};legal={parts[0].name:'Left Hand | sculpt',parts[1].name:'Right Hand | sculpt'}
  actor_parts=[x for root in (D,O['Redhead'],O['BabySister'])for x in root.children_recursive if x.type=='MESH'and not x.evaluated_get(b.context.evaluated_depsgraph_get()).hide_render]
  for x in parts:
   tv=bt(x);h=legal[x.name];n=len(tv.overlap(bt(O[h])));assert n>0,(f,x.name,h,n);hands[h]=n
   xa=geo(x)[0];bx=[(min(v[i]for v in xa),max(v[i]for v in xa))for i in range(3)]
   for o in actor_parts:
    if o.name==h:continue
    box=[o.matrix_world@V(v)for v in o.bound_box]
    b0=[(min(v[i]for v in box),max(v[i]for v in box))for i in range(3)]
    if not all(a<d and c<e for (a,e),(c,d)in zip(bx,b0)):continue
    n=len(tv.overlap(bt(o)))
    if n:cross.append([x.name,o.name,n])
  assert not cross,('E native props unexpectedly intersect body',f,cross)
  assert max(matrix_err(D.matrix_world.inverted()@o.matrix_world,rel[o.name])for o in props)<2e-5
  assert max(matrix_err(p.rotation_quaternion.to_matrix(),old_upper[p.name].to_matrix())for p in P if p.name not in legs)<1e-6
  proj=frame_projection();maxs=max(math.dist(p[:2],proj[k][:2])for k,p in proj0.items())
  assert maxs<.025 and matrix_err(cam,S.camera.matrix_world)<1e-7,(f,maxs)
  D.keyframe_insert('location',frame=f)
  for n in legs:P[n].keyframe_insert('rotation_quaternion',frame=f)
  for o in props:o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
  rows.append({'f':f,'source_ordinal':2*(f-1),'old_native_sole_gaps':q0,'true_new_native_sole_gaps':gaps,'root_z_shift':D.location.z-oldZ,
               'max_screen_shift_head_sign_toy':maxs,'same_relative_prop_grips':hands,'no_unintended_current_body_collision':True})
 for o,ps in ((D,{'location',*[f'pose.bones["{n}"].rotation_quaternion'for n in legs]}),*((o,{'location','rotation_quaternion'})for o in props)):
  for fc in o.animation_data.action.fcurves:
   if fc.data_path in ps:
    for k in fc.keyframe_points:
     if 126<=k.co.x<=171:k.interpolation='LINEAR'
    fc.update()
 # Actual stable adjacent root correction, source standing rather than jerky
 # jogging. The hard source cut at native126/native172 is not interpolated.
 assert max(abs(a['root_z_shift']-z['root_z_shift'])for a,z in zip(rows,rows[1:]))<.055
 print('Actual E both native grounded feet plus same true sign/engine grips',len(rows),'max gap',max(max(r['true_new_native_sole_gaps'].values())for r in rows),'max screen delta',max(r['max_screen_shift_head_sign_toy']for r in rows),flush=True)
 return rows
if __name__=='__main__':
 dest,proof=map(Path,sys.argv[sys.argv.index('--')+1:]);rows=fit()
 proof.write_text(json.dumps({'scope_native':[126,171],'actual_rows':rows,'camera_and_other_native_interactions_preserved':True,'no_render':True},indent=2)+'\n')
 frame(45);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=True)
