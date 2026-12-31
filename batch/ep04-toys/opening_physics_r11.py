"""EP04 R11 data preparation: preserve native cast, correct physical stance and toy custody.
No rendering, no independent QA claim. Same approved motion solver; this story has new poses.
"""
import bpy as b,sys,math,importlib.util,json,hashlib
from mathutils import Vector as V,Quaternion as Q
from mathutils.bvhtree import BVHTree
from pathlib import Path

SOLVER_SHA256='179c99d416e87275404e777719cdb90b0ad5b99b2afde413b7bb0542d4b5946a'
def attach(H):
 H=Path(H).resolve()
 assert hashlib.sha256(H.read_bytes()).hexdigest()==SOLVER_SHA256
 s=importlib.util.spec_from_file_location('original_variant_exact_tank_plant',H);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
 S=b.context.scene;r=b.data.objects['DAD | R6'];toy=b.data.objects['P01 unique carry-size fire engine']
 p=m.TankGroundedPath(b,r,.006)
 x=23.44
 R=p.plan((0,8.61),[(1,12,'Left Leg',0,x,0,0),(13,27,'Right Leg',-x,x,0,0),(28,44,'Left Leg',-x,0,0,0)])
 def palm(side):
  return r.matrix_world@r.pose.bones[side+' Hand'].matrix@V((-.261 if side=='Right' else .261,.270,-.027))
 for f in range(1,45):
  S.frame_set(f)
  p.apply(f,False)
  r.keyframe_insert('location',frame=f);r.keyframe_insert('rotation_quaternion',frame=f)
  for side in ('Left Leg','Right Leg'):
   r.pose.bones[side].keyframe_insert('rotation_quaternion',frame=f)
  if f<=43:
   toy.location=(palm('Left')+palm('Right'))*.5+V((0,-.18,-.13));toy.keyframe_insert('location',frame=f)
 for o in (r,toy):
  for fc in o.animation_data.action.fcurves:
   if fc.data_path not in ('location','rotation_quaternion','pose.bones["Left Leg"].rotation_quaternion','pose.bones["Right Leg"].rotation_quaternion'):continue
   for k in fc.keyframe_points:
    if 1<=k.co.x<=44:k.interpolation='LINEAR'
 def vec(v):return [round(x,8) for x in v]
 records=[]
 for f in range(1,45):
  S.frame_set(f);e=b.context.evaluated_depsgraph_get();s0=R[f];k=s0['stance'];o=p.mesh[k].evaluated_get(e);mesh=o.to_mesh()
  try:
   co=o.matrix_world@mesh.vertices[s0['contact_eval_vertex']].co
   actual_sole=min((o.matrix_world@x.co).z for x in mesh.vertices)
   records.append({'frame':f,'side':k,'actual_world':vec(co),'actual_lowest':actual_sole,'pin_error':(co-V(s0['planned_anchor'])).length, 'target':s0['planned_anchor']})
  finally:o.to_mesh_clear()
 maxerr=max(v['pin_error'] for v in records);assert maxerr<.004,maxerr
 assert max(abs(v['actual_lowest']-.006) for v in records)<.004,records
 stance=records
 S=b.context.scene
 src=b.data.objects;r=src['DAD | R6'];toy=src['P01 unique carry-size fire engine'];hand=src['Right Hand | sculpt'];arm=src['Right Arm | sculpt']
 def vertices(o,d):
  p=o.evaluated_get(d);m=p.to_mesh()
  try:return [p.matrix_world@v.co for v in m.vertices],[tuple(x.vertices) for x in m.polygons]
  finally:p.to_mesh_clear()
 def M(o,d):
  v,f=vertices(o,d);return BVHTree.FromPolygons(v,f),v
 def aabb(v):return tuple((min(p[i] for p in v),max(p[i] for p in v)) for i in range(3))
 S.frame_set(106);d=b.context.evaluated_depsgraph_get()
 rotate=Q((0,0,1),math.radians(-19));ref=toy.matrix_world.inverted()
 local=[];faces=[]
 for p in toy.children_recursive:
  if p.type!='MESH':continue
  v,f=vertices(p,d);off=len(local);local.extend(rotate@(ref@q) for q in v);faces.extend(tuple(i+off for i in t) for t in f)
 peak=max(q.z for q in local);roof=[q for q in local if q.z>=peak-.085];assert len(roof)>8
 # Choose toward the shoulder within the genuine upper ladder/shell, so the truck body weight is away from Dad's forearm.
 ladder=sum(roof,V())/len(roof);base_placement=toy.location.copy()
 records=[]
 # A true grip no longer inherits the old key gap at the camera cut. Move the native
 # shoulders continuously between the observed touch and the fully raised hold.
 bone=r.pose.bones['Right Arm']
 S.frame_set(109);low=bone.rotation_quaternion.copy()
 S.frame_set(127);high=bone.rotation_quaternion.copy()
 for n in range(105,128):
  u=max(0,min(1,(n-109)/18));u=u*u*(3-2*u)
  S.frame_set(n);bone.rotation_quaternion=low.slerp(high,u);bone.keyframe_insert('rotation_quaternion',frame=n)
 for fc in r.animation_data.action.fcurves:
  if fc.data_path=='pose.bones["Right Arm"].rotation_quaternion':
   for k in fc.keyframe_points:
    if 105<=k.co.x<=127:k.interpolation='LINEAR'
 for f in range(106,172):
  S.frame_set(f);d=b.context.evaluated_depsgraph_get()
  th,h=M(hand,d);ta,a=M(arm,d)
  lh=min(p.z for p in h);ring=[p for p in h if p.z<=lh+.09]
  hand_center=sum(ring,V())/len(ring)
  sh=r.matrix_world@r.pose.bones['Right Arm'].matrix.translation
  nominal=hand_center-sh
  # A top grip during pickup transitions to a side/underside carry when the
  # forearm points upward. Keep the rigid prop on the far side of the hand.
  wnext=max(0,min(1,(f-113)/14))
  # Smooth the axis before choosing contact geometry to prevent changing grip across a straight hold.
  axis=V((.18,0,-1)).lerp(nominal.normalized(),wnext).normalized()
  hp=max(q.dot(axis) for q in h);digits=[q for q in h if q.dot(axis)>=hp-.063]
  hand_center=sum(digits,V())/len(digits)
  near_edge=min(q.dot(axis) for q in local);support=[q for q in local if q.dot(axis)<=near_edge+.11]
  contact=sum(support,V())/len(support)
  best=None
  for shift in (-.10,-.045,0,.045,.10,.18,.26):
   goal=hand_center+axis*shift;desired=goal-contact
   # The floor-owned object stays on its actual original support until at or above floor. One anticipation hold.
   if f<=109: w=0
   elif f>=115:w=1
   else: w=(f-109)/6
   target=base_placement.lerp(desired,w);target.z=max(.053,target.z)
   t=BVHTree.FromPolygons([q+target for q in local],faces)
   ac=len(t.overlap(ta));hc=len(t.overlap(th));near=t.find_nearest(hand_center)
   gap=float(near[3]);sc=ac*10+(0 if hc else 70)+gap*70+shift*5
   if best is None or sc<best[0]:best=(sc,target,ac,hc,gap,shift)
  _,target,ac,hc,gap,sh=best
  toy.rotation_mode='QUATERNION';toy.rotation_quaternion=rotate;toy.location=target
  toy.keyframe_insert('rotation_quaternion',frame=f);toy.keyframe_insert('location',frame=f)
  records.append({'frame':f,'prop_height':round(target.z,4),'arm_limit_intersection_pairs':ac,'intent_hand_contact_pairs':hc,'geometry_gap_at_actual_hand_underside':round(gap,4),'normalized_horizontal_offset':sh})
 for fc in toy.animation_data.action.fcurves:
  if fc.data_path in ('location','rotation_quaternion'):
   for k in fc.keyframe_points:
    if 106<=k.co.x<=171:k.interpolation='LINEAR'
 result={'scope':'Native episode opening corrections only; not physical QA PASS', 'stances':stance,'grip':records,
         'stance_pin_error_max':max(x['pin_error'] for x in stance),'grip_forearm_pairs_max':max(x['arm_limit_intersection_pairs'] for x in records),
         'post_latch_hand_pair_contact_min':min(x['intent_hand_contact_pairs'] for x in records if x['frame']>=112),
         'max_interframe_lift_step':max(abs(q['prop_height']-z['prop_height']) for q,z in zip(records,records[1:]))}
 assert result['grip_forearm_pairs_max']==0,result
 S.frame_set(1);b.context.view_layer.update()
 return result
