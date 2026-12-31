"""Read-only exact reopened source seated Mom and original held genuine shoes actual support.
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

legnames=('Mom | Left Leg','Mom | Right Leg');source=O['flip-flops_body'];original=O['Original distinct pink pair on closet shelf'];pair=[]
for side in ('Left','Right'):
 r=O['Mom seated '+side.lower()+' hand original slipper'];m=next(q for q in r.children if q.type=='MESH');arm=O['Mom '+side+' Arm'];wrist=V((.5 if side=='Right'else -.5,0,-1.437));pair.append((r,m,arm,wrist))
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
report={'method':'actual current original-sofa seated pose, same original rig, licensed mesh original sign subset, measured actual seat support/contact and held mesh surfaces. No render/stage approval.', 'range':[939,1011], 'exact_reopened_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'seat_geometry':seat.name,'original_pair_mesh':source.name,'original_pair_source_sha256':original['CC0 SHA256'],'actual_rows':rows,'issues':issues}
out.write_text(json.dumps(report,indent=2)+'\n');print('Actual source seat support and hand slipper diagnostic',len(issues),issues[:4],flush=True);assert not issues
