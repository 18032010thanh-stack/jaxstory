"""Replay authored R15 numerical keys on verified original rig/scene.
Before any provider render, still requires actual independent current native evidence,
source check, Root/A5 scope, and explicit preview-only or full final policy.
"""
import bpy as b, json, hashlib,sys, math, os
from pathlib import Path
from mathutils import Matrix as M
R15_SOURCE='4dfc9cb5da47a6c7f92a0f93cca27656bcc2e17a1633163c1e08c6e2124db555'
s=b.context.scene; src=Path(b.data.filepath)
manifest_path,baseline_verification,dst=map(Path,sys.argv[sys.argv.index('--')+1:])
r=json.loads(manifest_path.read_text())
basis=json.loads(baseline_verification.read_text())
def sha(f):return hashlib.file_digest(Path(f).open('rb'),'sha256').hexdigest()
assert not dst.exists() and dst.resolve()!=src.resolve() and dst.suffix==".blend"
if os.environ.get("GITHUB_ACTIONS")=="true":assert dst.resolve().is_relative_to(Path(os.environ["RUNNER_TEMP"]).resolve())
assert (s.frame_end,s.frame_start,s.render.fps)==(147,1,30)
assert (r['exact_reference_clock_sha256'],r['n'],r['fps'])==(R15_SOURCE,[0,146],30)
assert basis['actual_source_sha256']==R15_SOURCE and basis['verified_reopened_native_sha256']==sha(src)
assert basis['scope']=='pre-existing exact positional/source binding authorized for R15 numerical authoring only'
assert len(r['six_source_action_blocks'])==6 and [a for a,n in r['six_source_action_blocks']]==[1,26,52,71,109,125]
assert [n['f']for n in r['authored_frame_motion_only']]==list(range(1,148))
T=s.objects['TOY | bubble coupe root'];D=s.objects['DAD | R6'];R=s.objects['Redhead']
assert R['canonical_actor_id']=='Redhead' and D['canonical_actor_id']=='DadTank'
assert s.objects['BabySister']['source_role']=='baby_sister'
C=b.data.objects.new('S01 physical small driver steering control',None);s.collection.objects.link(C);C.parent=T;C.location=r['existing_wheel_control_parent_toy_space'];C.rotation_mode='XYZ'
rim=r['existing_wheel_piece_local_poses_relative_to_genuine_control']
assert len(rim)==16
for key,v in rim.items():
 assert key.startswith('Toy front steering wheel circle') and len(v)==4
 o=s.objects[key];assert o.parent==T and o.type=='MESH'
 o.parent=C;o.matrix_parent_inverse=M.Identity(4);o.matrix_basis=M(v)
column=s.objects['Toy steering column'];assert column.parent==T
q=r['existing_wheel_support_column_pose']
column.location=q['loc'];column.rotation_euler=q['euler'];column.scale=q['scale']
orig=s.objects['01A Tiny driver / tracking hook']
for m in [m for m in s.timeline_markers if 1<=m.frame<=147 and m.camera]:s.timeline_markers.remove(m)
cs={}
for f,n in r['six_source_action_blocks']:
 z=r['camera_intrinsics'][n]
 assert z['frames'][0]==f and n.startswith('01')
 data=orig.data.copy();data.name=n;data.lens=z['lens'];data.clip_start=z['clip_start'];data.clip_end=z['clip_end']
 cam=b.data.objects.new(n,data);s.collection.objects.link(cam);s.timeline_markers.new(n,frame=f).camera=cam;cam.rotation_mode='QUATERNION';cs[n]=cam
fixed=set()
def touched(o,path,span,act=None):
 if act is None:act=o
 if o.animation_data and o.animation_data.action:ac=o.animation_data.action
 elif act.animation_data and act.animation_data.action:ac=act.animation_data.action
 else:return
 trail=path if o==act else act.path_from_id(path)
 for fc in ac.fcurves:
  if fc.data_path!=trail:continue
  for k in reversed(range(len(fc.keyframe_points))):
   if span[0]<=fc.keyframe_points[k].co.x<=span[-1]:fc.keyframe_points.remove(fc.keyframe_points[k],fast=True)
  fc.update()
def add(o,path,f,v):
 setattr(o,path,v);o.keyframe_insert(path,frame=f)
sample=r['authored_frame_motion_only'][0]
Rots=set('Redhead '+q for q in ('Left Leg','Right Leg','Left Arm','Right Arm','Head'))
Dbones={'Left Leg','Right Leg','Left Arm','Right Arm'}
B={'BabySister Left Arm','BabySister Right Arm'}
WN={o.name for o in T.children if o.name.startswith('Toy rolling wheel anchor')}
assert set(sample['root_translations'])=={T.name,D.name,R.name} and set(sample['r6_red_local_euler'])==Rots and set(sample['r6_dad_local_rot_quat'])==Dbones and set(sample['r6_child_native_local_steer_rot_quat'])==B and set(sample['actual_tire_x_roll'])==WN
for n in Rots:touched(s.objects[n],'rotation_euler',(1,147))
for n in B:touched(s.objects[n],'rotation_quaternion',(1,147))
# Keep all later existing canonical pose actions; S02 seam stays independent rebase.
for n in Dbones:touched(D,'rotation_quaternion',(1,147),D.pose.bones[n])
for o in (T,D,R):touched(o,'location',(1,147))
for n in WN:touched(s.objects[n],'rotation_euler',(1,147))
for row in r['authored_frame_motion_only']:
 f=row['f']; assert row['n']==f-1 and row['source_even']==2*(f-1)
 z=cs[row['cam']];add(z,'location',f,row['cam_pos']);add(z,'rotation_quaternion',f,row['cam_rotq'])
 for n,v in row['root_translations'].items():add(s.objects[n],'location',f,v)
 for n,v in row['r6_red_local_euler'].items():add(s.objects[n],'rotation_euler',f,v)
 for n,v in row['r6_dad_local_rot_quat'].items():add(D.pose.bones[n],'rotation_quaternion',f,v)
 for n,v in row['r6_child_native_local_steer_rot_quat'].items():add(s.objects[n],'rotation_quaternion',f,v)
 for n,v in row['actual_tire_x_roll'].items():add(s.objects[n],'rotation_euler',f,(v,0,0))
 add(C,'rotation_euler',f,row['true_steering_ring_local_euler'])
nt=s.objects['Redhead | Head'].material_slots[0].material.node_tree
live=[u for u in nt.nodes if u.type=='OUTPUT_MATERIAL'and u.is_active_output]
assert len(live)==1 and live[0].inputs['Surface'].links[0].from_node.type=='EMISSION'
for node in nt.nodes:
 if not(node.name.startswith('Misc ID ') and node.name.endswith(' selector')):continue
 id=int(node.name.split()[2]);sl=node.inputs[0]
 fc=nt.animation_data.action.fcurves.find(sl.path_from_id('default_value'));assert fc
 for k in reversed(range(len(fc.keyframe_points))):
  if 1<=fc.keyframe_points[k].co.x<=148:fc.keyframe_points.remove(fc.keyframe_points[k],fast=True)
 fc.update()
 for f,x in r['exact_live_original_misc_state_keys']:
  sl.default_value=float(id==x);sl.keyframe_insert('default_value',frame=f)
 for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Never alter existing interpolation on wardrobe/whole-actor scale,
# rotations, authorized later scene pose or any other untouched channels.
# The last two independent reopen rows caught an original scale curve
# otherwise perturbed by setting all action F-curves to LINEAR.
wanted={o:{'location'} for o in (T,R,D)}
for n in Rots|WN:wanted[s.objects[n]]={'rotation_euler'}
for n in B:wanted[s.objects[n]]={'rotation_quaternion'}
for cam in cs.values():wanted[cam]={'location','rotation_quaternion'}
wanted[C]={'rotation_euler'}
wanted[D].update(D.pose.bones[x].path_from_id('rotation_quaternion') for x in Dbones)
for o,paths in wanted.items():
 if not o.animation_data or not o.animation_data.action:continue
 for fc in o.animation_data.action.fcurves:
  if fc.data_path not in paths:continue
  for k in fc.keyframe_points:
   if 1<=k.co.x<=147:k.interpolation='LINEAR'
s.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
print('Authored motion replay assigned to original named objects; no mesh/material/actor provider edits, no rendering.')
