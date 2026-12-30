"""Verify actual native current Court F / Field G timeline state against optional
authorized original. No image raster bytes are emitted/read for comparison."""
import argparse,hashlib,json,sys,struct
from pathlib import Path
import bpy as b
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--component',choices=['court','field'],required=True)
p.add_argument('--original',type=Path,help='Optional original authorized local packed source')
p.add_argument('--output',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
first,last=(1487,1789)if a.component=='court'else(1626,1741)
def push(h,*v):h.update(str(v).encode());h.update(b'\0')
def role_material_image(n,part):
 o=b.data.objects[n+' | '+part];m=o.active_material
 im=m.node_tree.nodes.active.image
 assert im
 return im.name
def sig():
 s=b.context.scene;assert [s.frame_start,s.frame_end]==[1,last-first+1]
 objects=sorted(s.objects,key=lambda q:q.name);gh=hashlib.sha256();cache={};kh=hashlib.sha256();ac=set()
 def curve_sig(owner):
  ad=owner.animation_data
  if ad is None or ad.action is None:return
  x=ad.action
  if x.as_pointer()in ac:return
  ac.add(x.as_pointer());push(kh,x.name)
  for fc in sorted(x.fcurves,key=lambda f:(f.data_path,f.array_index)):
   push(kh,fc.data_path,fc.array_index,fc.extrapolation)
   for k in fc.keyframe_points:push(kh,tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),k.interpolation,k.easing,k.handle_left_type,k.handle_right_type)
 for o in objects:
  push(gh,o.name,o.type,o.parent.name if o.parent else '',o.rotation_mode)
  curve_sig(o)
  if o.data is not None and hasattr(o.data,'animation_data'):curve_sig(o.data)
  if o.type=='MESH':
   m=o.data;k=m.as_pointer()
   if k not in cache:
    x=hashlib.sha256()
    for v in m.vertices:x.update(struct.pack('3d',*v.co))
    for f in m.polygons:push(x,tuple(f.vertices),f.material_index)
    for layer in m.uv_layers:
     push(x,layer.name)
     for uv in layer.data:x.update(struct.pack('2d',*uv.uv))
    cache[k]=x.hexdigest()
   push(gh,cache[k],tuple(m.name for m in o.data.materials if m))
   for mod in o.modifiers:push(gh,mod.name,mod.type,mod.show_render,mod.show_viewport)
  elif o.type=='FONT':push(gh,o.data.body,o.data.size,o.data.extrude,o.data.align_x,o.data.align_y)
 for m in sorted(b.data.materials,key=lambda m:m.name):
  if not m.node_tree:continue
  curve_sig(m);curve_sig(m.node_tree)
 for o in objects:
  if o.get('story_role_id'):push(gh,o.get('story_role_id'))
 assert b.data.objects['Lead']['story_role_id']=='PD_SON_JUDGE' and b.data.objects['Applicant 5']['story_role_id']=='PD_AP05'
 info={'native_frames':last-first+1,'scene_objects':len(objects),'component':a.component,'keyed_actions':len(ac)}
 if a.component=='field':
  assert not any(o.get('story_role_id') in ('PD_FAMILY_DAD_RESERVED','PD_AP05_FOOTBALL')for o in objects)
  for i in range(1,11):assert b.data.objects[f'Brother {i:02d}']['story_role_id']==f'PD_BRO_{i:02d}'
  assert role_material_image('Lead','Torso')=='son_torso_clean.png' and role_material_image('Lead','Left Arm')=='son_arm_clean.png' and role_material_image('Lead','Left Leg')=='son_legs.png'
  assert role_material_image('Applicant 5','Torso')=='polo_torso.png' and role_material_image('Brother 01','Torso')=='team_torso_clean.png'
  ball=b.data.objects['PD_PROP_S06_CC0 classic football true dimensional'];assert ball.type=='MESH' and len(ball.data.polygons)==19732
  info.update(son_role_red_kit=True,coach_original_cyan_polo=True,original_brother_roles=10,football_actual_mesh_polygons=len(ball.data.polygons))
 rows=[]
 for f in range(first,last+1):
  s.frame_set(f-first+1);b.context.view_layer.update();h=hashlib.sha256()
  for o in objects:
   push(h,o.name,o.hide_render,o.hide_viewport,o.parent.name if o.parent else '')
   h.update(struct.pack('16d',*[float(v)for row in o.matrix_world for v in row]))
   if o.type in ('MESH','FONT'):
    for slot in o.material_slots:
     m=slot.material
     if not m:continue
     push(h,m.name,tuple(m.diffuse_color))
     if m.use_nodes:
      for n in sorted(m.node_tree.nodes,key=lambda q:q.name):
       if n.type=='TEX_IMAGE' and n.image:push(h,n.image.name)
       if n.type=='BSDF_PRINCIPLED':push(h,tuple(n.inputs['Base Color'].default_value))
  cam=s.camera;push(h,cam.name,cam.data.type,cam.data.lens,cam.data.ortho_scale,cam.data.shift_x,cam.data.shift_y,cam.data.clip_start,cam.data.clip_end)
  rows.append(h.hexdigest())
 return gh.hexdigest(),kh.hexdigest(),rows,info
a0=sig()
if a.original:
 b.ops.wm.open_mainfile(filepath=str(a.original.resolve()),use_scripts=False)
 a1=sig()
 assert a0[0]==a1[0],'Rest mesh, UV, observed parent topology or source identity mismatch'
 assert a0[1]==a1[1],'Native animation keys, handles, modes or interpolation mismatch'
 bad=[i+first for i,(x,y) in enumerate(zip(a0[2],a1[2])) if x!=y]
 assert not bad,('Native loaded pose mismatch',bad[:12])
 a0[3].update(exact_native_geometry_material_id_camera_pose_matches=len(a0[2]),exact_rest_geometry_identity=True,exact_animation_keys_and_interpolation=True)
 print('Every loaded native pose, original rest geometry and native animation keys/handles match',len(a0[2]),flush=True)
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(a0[3],indent=2)+'\n')
