"""Only later holiday-sign camera, no rig/door/prop change; exact all36 actual source subject checks.
Shift inside already authored front door and compensate lens, rather than hide geometry or move actors.
"""
import bpy as b,json,sys,math,hashlib
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as view
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_end==1180 and not out.exists()
C=O['Camera dad_holiday_sign'];assert any(x.camera==C and x.frame==511 for x in S.timeline_markers)
def bbox_center(o,d):
 e=o.evaluated_get(d);return sum((e.matrix_world@V(v)for v in e.bound_box),V((0,0,0)))/8
def projected(o,cam,d):
 p=bbox_center(o,d);q=view(S,cam,p);return p,tuple(q)
names=('R6 | Head','Mom | Head','Solid holiday sign board');before={}
for f in range(511,547):
 S.frame_set(f);d=b.context.evaluated_depsgraph_get();e=C.evaluated_get(d);pos=e.matrix_world.translation.copy();q=e.matrix_world.to_quaternion();fw=q@V((0,0,-1))
 anchors={n:projected(O[n],C,d)for n in names};z=sum((p-pos).dot(fw)for p,c in anchors.values())/len(anchors)
 assert z>3.0
 before[f]=(pos,q,fw,e.data.lens,z,anchors)
# Current original camera near front door: push actual forward0.78 native world with focal change to retain target size; no artificial set alteration.
shift=.78
for f,(pos,q,fw,L,z,anchors)in before.items():
 S.frame_set(f)
 C.location=pos+fw*shift;C.rotation_quaternion=q;C.data.lens=L*(z-shift)/z
 C.keyframe_insert('location',frame=f);C.keyframe_insert('rotation_quaternion',frame=f);C.data.keyframe_insert('lens',frame=f)
for target in (C,C.data):
 for fc in target.animation_data.action.fcurves:
  for k in fc.keyframe_points:
   if 511<=k.co.x<=546:k.interpolation='LINEAR'
rows=[];issues=[]
for f,(_,_,_,_,_,anchors)in before.items():
 S.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();cam=S.camera
 assert cam==C
 for n in names:
  o=O[n];P,Q=projected(o,cam,d);old=anchors[n][1];gap=max(abs(Q[i]-old[i])for i in (0,1))
  direction=(P-cam.matrix_world.translation).normalized();origin=cam.matrix_world.translation.copy();first=None
  for _ in range(50):
   remain=(P-origin).dot(direction)+.001
   if remain<=0:break
   ret,where,normal,poly,hit,mat=S.ray_cast(d,origin,direction,distance=remain)
   if not ret:break
   if not hit.hide_render:first=hit.name;break
   origin=where+direction*.004
  issue=[]
  if not 0.02<=Q[0]<=.98 or not 0.02<=Q[1]<=.98 or Q[2]<=0:issue.append('source primary subject off frame')
  if gap>.045:issue.append('prior authored framing drift >4.5%')
  if first and first.startswith(('Cobalt porch door leaf','Painted porch door jamb','Front door wall boundary','Porch post')):issue.append('source subject still occluded by architecture')
  if n=='Solid holiday sign board':
   vs=[cam.matrix_world.inverted()@(o.matrix_world@V(v))for v in o.bound_box]
   allp=[view(S,cam,o.matrix_world@V(v))for v in o.bound_box]
   # Actual sign should present all corners, source shows full board and text.
   if not all(0<=q.x<=1 and 0<=q.y<=1 and q.z>0 for q in allp):issue.append('whole sign board clipped')
  if issue:issues.append([f,n,first,issue])
  rows.append({'ordinal':f,'actual_subject':n,'previous_ndc':old,'current_ndc':Q,'first_visible_hit':first,'absolute_ndc_drift':gap,'issues':issue})
# Independent real visual witness still required; no fake pass.
proof={'source_range':[511,546],'method':'actual evaluated camera center/perspective/raycast geometry; original coherent later camera translated through near obstruction and focal length compensated; no actor, rig, prop, door or earlier source changes','prior_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'issues':issues,'observations':rows,'source_board_requires_real_visual_readback':True}
out.with_suffix('.holiday-camera.json').write_text(json.dumps(proof,indent=2)+'\n')
print('Actual all36 holiday camera diagnostic issues',len(issues),issues[:4],flush=True)
assert not issues
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
