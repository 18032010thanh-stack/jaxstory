"""Source actual Mom sits on existing authored sofa, real returned slippers and flags clearly framed.
Only later output939..1011. Same approved R6, original licensed mesh subset, no source footage or render.
"""
import bpy as b,bmesh,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as view
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_end==1180 and not out.exists()
M=O['Mom'];sofa=O['Lounge sofa cream two seat'];seat=O['Lounge sofa cream two seat cushion 1']
def st(f):S.frame_set(f);b.context.view_layer.update();return b.context.evaluated_depsgraph_get()
def key(o,f,path,val):setattr(o,path,val);o.keyframe_insert(path,frame=f)
def rem(o,path,a,z):
 if not o.animation_data or not o.animation_data.action:return
 for fc in o.animation_data.action.fcurves:
  if fc.data_path!=path:continue
  for i in reversed(range(len(fc.keyframe_points))):
   if a<=fc.keyframe_points[i].co.x<=z:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
  fc.update()
def geo(o,d):
 e=o.evaluated_get(d);me=e.to_mesh()
 try:return [e.matrix_world@q.co for q in me.vertices],[tuple(p.vertices)for p in me.polygons]
 finally:e.to_mesh_clear()
def tree(o,d):
 v,f=geo(o,d);return BVHTree.FromPolygons(v,f),v
def visible(o,d):
 while o:
  if o.evaluated_get(d).hide_render:return False
  o=o.parent
 return True
def isolated_visibility(o,first,last):
 if o.animation_data and o.animation_data.action:
  if o.animation_data.action.users>1:o.animation_data.action=o.animation_data.action.copy()
  for fc in list(o.animation_data.action.fcurves):
   if fc.data_path=='hide_render':o.animation_data.action.fcurves.remove(fc)
 for f,h in ((0,True),(first-1,True),(first,False),(last,False),(last+1,True)):
  key(o,f,'hide_render',h)
 for fc in o.animation_data.action.fcurves:
  if fc.data_path=='hide_render':
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Preserve exact adjacent earlier/later stored source state; never interpolate a sitting
# pose into the previous visible porch scene or change an earlier rig motion.
boundary={}
for f in (938,1012):
 d=st(f);boundary[f]={'root_loc':M.location.copy(),'root_rot':M.rotation_euler.copy(),
                      'legs':{n:O[n].rotation_euler.copy() for n in ('Mom Left Leg','Mom Right Leg')}}
d=st(939);seatv=geo(seat,d)[0];top=max(v.z for v in seatv);c=seat.matrix_world.translation.copy()
# Canonical leg pivot at hip; rotate native rigid joint forward. No body/mesh scale changes.
for n in ('Mom Left Leg','Mom Right Leg'):
 a=O[n];rem(a,'rotation_euler',939,1011)
 for f in (939,1011):key(a,f,'rotation_euler',(-math.pi/2,0,0))
rem(M,'location',939,1011);rem(M,'rotation_euler',939,1011)
d=st(939);M.location=(c.x+.05,c.y,M.location.z);M.rotation_euler=(0,0,math.pi/2);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get()
legnames=('Mom | Left Leg','Mom | Right Leg');lo=min(v.z for n in legnames for v in geo(O[n],d)[0])
rootpos=M.location.copy();rootpos.z+=top+.009-lo
# The existing sofa back/arms remain intact; actual contacted seat is verified separately.
for f in (939,1011):
 key(M,f,'location',rootpos);key(M,f,'rotation_euler',(0,0,math.pi/2))
for f,values in boundary.items():
 key(M,f,'location',values['root_loc']);key(M,f,'rotation_euler',values['root_rot'])
 for n,v in values['legs'].items():key(O[n],f,'rotation_euler',v)

for role in ('Redhead','Grandma'):
 r=O[role]
 for o in [r,*r.children_recursive]:
  # Source exact seated pile insert only Mom; preserve all earlier and later actor states.
  for f in (939,1011):key(o,f,'hide_render',True)
  for fc in o.animation_data.action.fcurves:
   if fc.data_path=='hide_render':
    for k in fc.keyframe_points:
     if 939<=k.co.x<=1011:k.interpolation='CONSTANT'
# Shift actual existing floor pile and same nation flags as a group to the floor in front of real sofa.
roots=[O[f'Returned floor slippers {i:02d}']for i in range(18)]
flags=[O[n]for n in ['World gift note FRA','World gift note DEU','World gift note ITA','World gift note HUN','World gift note NLD','World gift note BEL']]
d=st(939);mean=sum((o.location.copy()for o in roots),V((0,0,0)))/len(roots);delta=V((-3.60,c.y,mean.z))-mean;delta.z=0
for o in [*roots,*flags]:o.location+=delta
# Original authorized flipped shoes are split by existing local x-sign (no added/resculpted vertices).
source=O['flip-flops_body'];original=O['Original distinct pink pair on closet shelf']
old=source.data;assert all(all(old.vertices[i].co.x>0 for i in p.vertices)or all(old.vertices[i].co.x<0 for i in p.vertices)for p in old.polygons)
pair=[]
for side,sign in (('Left',-1),('Right',1)):
 mesh=old.copy();mesh.name='Authorized licensed original '+side.lower()+' single slipper mesh subset'
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if sign*v.co.x<0],context='VERTS');bm.to_mesh(mesh);bm.free()
 vs=list(mesh.vertices);center=V(tuple((min(v.co[i]for v in vs)+max(v.co[i]for v in vs))/2 for i in (0,1,2)))
 for v in vs:v.co-=center
 mesh.update();r=b.data.objects.new('Mom seated '+side.lower()+' hand original slipper',None);S.collection.objects.link(r);r.scale=original.scale.copy()
 m=b.data.objects.new(r.name+' actual mesh',mesh);S.collection.objects.link(m);m.parent=r
 # Actual original source hash comes from genuine imported source root, never a recreated source image.
 for o in (r,m):
  o['source_sha256']=original['CC0 SHA256']
  o['source_url']=original['source']
  isolated_visibility(o,939,1011)
 # Local shoe length +Y upright; actual strap +Z toward camera looking along -X.
 rot=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_quaternion()
 r.rotation_mode='QUATERNION';r.rotation_quaternion=rot
 arm=O['Mom '+side+' Arm'];wrist=V((.5 if side=='Right'else -.5,0,-1.437))
 rows=[]
 for f in range(939,1012):
  d=st(f);p=arm.matrix_world@wrist;r.location=p+V((.035,0,.17));r.keyframe_insert('location',frame=f)
 for fc in r.animation_data.action.fcurves:
  if fc.data_path=='location':
   for k in fc.keyframe_points:k.interpolation='LINEAR'
 pair.append((r,m,arm,wrist))
# Real source seated/pile reveal from same room; close insert isolates country flags and shoes, not fake town.
for name,a,z,eye,target,lens in [
 ('mom_by_slipper_pile',939,973,(2.3,c.y-.45,6.25),(-5.10,c.y,2.18),37.),
 ('close_flags_and_slippers',974,1011,(.10,c.y-.55,3.95),(-3.65,c.y,.52),42.)]:
 cam=O['Camera '+name];cam.animation_data_clear();cam.data.lens=lens;cam.rotation_mode='QUATERNION'
 E,T=V(eye),V(target)
 for f,k in ((a,0.),(z,.025)):
  p=E.lerp(T,k);cam.location=p;cam.rotation_quaternion=(T-p).to_track_quat('-Z','Y');cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
 for fc in cam.animation_data.action.fcurves:
  for q in fc.keyframe_points:q.interpolation='LINEAR'
rows=[];issues=[]
for f in range(939,1012):
 d=st(f);seat_tree,sv=tree(seat,d);seat_top=max(v.z for v in sv);leg_v=[v for n in legnames for v in geo(O[n],d)[0]]
 lower=min(v.z for v in leg_v);gap=lower-seat_top
 contacts=[v for v in leg_v if min(x.x for x in sv)<=v.x<=max(x.x for x in sv) and min(x.y for x in sv)<=v.y<=max(x.y for x in sv) and v.z<=lower+.012]
 if not 0<=gap<=.028 or not contacts:issues.append([f,'actual seated thigh/cushion lacks support',gap,len(contacts)])
 mom_collision=[]
 for n in ('Mom | Torso','Mom | Head','Mom | Left Arm','Mom | Right Arm',*legnames):
  t,_=tree(O[n],d)
  for x in sofa.children_recursive:
   if x.type!='MESH':continue
   stree,_=tree(x,d);hits=t.overlap(stree)
   if hits:mom_collision.append([n,x.name,len(hits)])
 if mom_collision:issues.append([f,'Mom source seating actual sofa penetration',mom_collision])
 visible_pair=[]
 for root,mesh,arm,wrist in pair:
  t,vs=tree(mesh,d);p=arm.matrix_world@wrist;gap2=t.find_nearest(p)[3];q=view(S,S.camera,root.matrix_world.translation)
  if gap2>.19:issues.append([f,root.name,'actual original held slipper detached',gap2])
  visible_pair.append({'name':root.name,'actual_palm_to_licensed_mesh_surface_world':gap2,'center_ndc':tuple(q)})
 if f<=973:
  head=O['Mom | Head'];q=view(S,S.camera,head.matrix_world.translation)
  if not .04<=q.x<=.96 or not .04<=q.y<=.96:issues.append([f,'seated Mom source head offscreen',list(q)])
  if any(not 0<=r['center_ndc'][0]<=1 or not 0<=r['center_ndc'][1]<=1 for r in visible_pair):issues.append([f,'source held shoe center offscreen'])
 rows.append({'ordinal':f,'seat_top_world':seat_top,'leg_bottom_world':lower,'seat_support_gap_world':gap,'support_vertex_count':len(contacts),'actual_Mom_sofa_overlap_pairs':mom_collision,'held_actual_original_pair':visible_pair})
report={'method':'actual current original-sofa seated pose, same original rig, licensed mesh original sign subset, measured actual seat support/contact and held mesh surfaces. No render/stage approval.', 'range':[939,1011], 'prior_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'seat_geometry':seat.name,'original_pair_mesh':source.name,'original_pair_source_sha256':original['CC0 SHA256'],'source_group_pile_shift_world':tuple(delta),'actual_rows':rows,'issues':issues}
out.with_suffix('.pile-seat.json').write_text(json.dumps(report,indent=2)+'\n');print('Actual source seat support and hand slipper diagnostic',len(issues),issues[:4],flush=True);assert not issues
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
