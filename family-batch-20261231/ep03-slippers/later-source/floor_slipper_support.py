"""Source actual returned pile rests on the existing genuine dark rug, not hovering wood.
Moves only later prop pile/flags and later two source cameras, source seated Mom/rig fixed. No render."""
import bpy as b,sys,json,hashlib
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as view
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_end==1180 and not out.exists()
def st(f):S.frame_set(f);b.context.view_layer.update();return b.context.evaluated_depsgraph_get()
def pts(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices]
 finally:e.to_mesh_clear()
def allpts(r,d):return [p for o in r.children_recursive if o.type=='MESH'and not o.evaluated_get(d).hide_render for p in pts(o,d)]
def bounds(q):return [(min(v[k]for v in q),max(v[k]for v in q))for k in range(3)]
def ground(p,d):
 origin=p+V((0,0,.16));remain=.55;direction=V((0,0,-1))
 for _ in range(40):
  hit,x,n,i,o,m=S.ray_cast(d,origin,direction,distance=remain)
  if not hit:return None
  if o.name=='Midnight lounge rug' and n.z>.75:return (o.name,p.z-x.z)
  g=x+direction*.001;remain-=(g-origin).length;origin=g
  if remain<=0:return None
 return None
roots=[O[f'Returned floor slippers {i:02d}']for i in range(18)]
flags=[O['World gift note '+n]for n in ('FRA','DEU','ITA','HUN','NLD','BEL')]
d=st(939);rug=O['Midnight lounge rug'];rp=pts(rug,d);rb=bounds(rp);union=bounds([v for r in roots for v in allpts(r,d)])
assert union[0][1]-union[0][0]<rb[0][1]-rb[0][0] and union[1][1]-union[1][0]<rb[1][1]-rb[1][0]
shift=[]
for k in (0,1):
 delta=0.
 if union[k][1]>rb[k][1]-.14:delta=rb[k][1]-.14-union[k][1]
 if union[k][0]+delta<rb[k][0]+.14:delta+=rb[k][0]+.14-(union[k][0]+delta)
 shift.append(delta)
delta=V((*shift,0))
for o in [*roots,*flags]:o.location+=delta
b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();rugtop=max(v.z for v in pts(rug,d))
rows=[];issues=[]
for r in roots:
 q=allpts(r,d);low=min(v.z for v in q);r.location.z+=rugtop+.004-low
b.context.view_layer.update();d=b.context.evaluated_depsgraph_get()
for r in roots:
 q=allpts(r,d);low=min(v.z for v in q);bottom=[v for v in q if v.z<=low+.004]
 # Real bottom sole sample across original both shoe subsets; each touches same actual rug.
 sample=bottom[::max(1,len(bottom)//48)];hits=[ground(x,d)for x in sample];good=[x[1]for x in hits if x is not None]
 if len(good)!=len(hits)or not good or min(good)<-.003 or min(good)>.022 or max(good)>.030:issues.append([r.name,'actual rug support missing/large gap',len(good),len(hits),min(good,default=None),max(good,default=None)])
 rows.append({'prop':r.name,'actual_original_sole_support_sample_count':len(hits),'actual_rug_hits':len(good),'actual_min_gap_world':min(good,default=None),'actual_max_gap_world':max(good,default=None)})
# Real source pile shifted diagonally toward existing rug, retain same Mom and source closeup movement.
for name,a,z,eye_weight,aim_weight in [('mom_by_slipper_pile',939,973,.38,.58),('close_flags_and_slippers',974,1011,1.,1.)]:
 c=O['Camera '+name];old=[]
 for f in (a,z):
  d=st(f);p=c.location.copy();fw=c.rotation_quaternion@V((0,0,-1))
  depth=7.0 if a==939 else 4.9
  t=p+fw*depth;old.append((f,p,t))
 for f,p,t in old:
  d=st(f);c.location=p+delta*eye_weight;c.rotation_quaternion=(t+delta*aim_weight-c.location).to_track_quat('-Z','Y');c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f)
 for fc in c.animation_data.action.fcurves:
  for q in fc.keyframe_points:
   if a<=q.co.x<=z:q.interpolation='LINEAR'
# Actual source theft before grasp rests on true cabinet shelf (allow a small original overhang,
# but majority actual sole near-contact). After grasp the exact existing MISC and native Dad wrist path stays.
orig=O['Original distinct pink pair on closet shelf'];Dad=O['DAD | R6'];she=O['Closet visible shelf 2'];theft=[]
for f in range(416,446):
 d=st(f);q=allpts(orig,d);surface=pts(she,d);sb=bounds(surface);low=min(v.z for v in q);base=[v for v in q if v.z<=low+.004]
 fraction=sum(sb[0][0]<=v.x<=sb[0][1] and sb[1][0]<=v.y<=sb[1][1]for v in base)/len(base)
 grip=(Dad.matrix_world@Dad.pose.bones['Left Hand'].tail-(orig.matrix_world.translation+V((.03,.012,.063))*2.6)).length
 if f<=424 and (fraction<.50 or not -.005<=low-sb[2][1]<=.022):issues.append([f,'actual original shelf support not adequate',fraction,low-sb[2][1]])
 if f>=429 and grip>.015:issues.append([f,'actual same Dad native grip detached',grip])
 theft.append({'ordinal':f,'shelf_supported_sole_fraction':fraction,'actual_shelf_gap_world':low-sb[2][1],'actual_dad_native_left_grip_gap_world':grip,'source_state':'shelf support before pickup' if f<=424 else 'handoff liftoff' if f<=428 else 'actual Dad held'})
proof={'method':'actual real existing rug sole geometry and source Dad cabinet pickup before/after native hand contact, no renderer/independent approval','prior_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'source_rug_pile_shift_world':list(delta),'source_actual_rug_support':rows,'source_same_original_pair_theft':theft,'issues':issues}
out.with_suffix('.floor-support.json').write_text(json.dumps(proof,indent=2)+'\n');print('Actual source real floor and theft support',len(issues),issues[:7],flush=True);assert not issues
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
