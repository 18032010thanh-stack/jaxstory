"""Actual source F49: coherent source-facing head world direction through existing canonical articulated neck, with all real UVs visible. No camera, rig, model, pigment, or render change."""
import bpy as b,sys,json,math,time,itertools,hashlib
from mathutils import Vector as V,Quaternion as Q
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view as PJ
S=b.context.scene;O=b.data.objects;D=O['DAD | R6'];head=D.pose.bones['Head'];H=O['R6 | Head'];hair=O['Pal Hair | 63690008'];t0=time.monotonic()
dest,out,legacy=map(Path,sys.argv[sys.argv.index('--')+1:]);ns={'__file__':str(legacy.resolve()),'__name__':'r30_source_actual_face'};sys.path[:0]=[str(legacy.resolve().parent)];exec(compile(legacy.read_text().split('interval=sorted')[0],str(legacy),'exec'),ns)
marks=ns['marks'][59]['features'];BV=ns['BV'];first=ns['first'];lights=[x for x in O if x.type=='LIGHT'and x.name.startswith('R24 hall')]
def frame(f):S.frame_set(f);b.context.view_layer.update()
def angle(a,z):return 2*math.acos(min(1.,abs(a.dot(z)/(a.magnitude*z.magnitude))))
def active(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get())
 while e:
  if e.hide_render:return False
  e=e.parent
 return True
frozen={};static={}
for f in range(172,221):
 frame(f);basis=(D.matrix_world@head.parent.matrix@head.parent.bone.matrix_local.inverted()@head.bone.matrix_local).to_quaternion();frozen[f]=(head.rotation_quaternion.copy(),basis.copy())
# Source Dad pushes forward looking at the same toy direction throughout
# 49-frame shot; previous independent pose search could not form a continuous
# path. Use a single motivated world-facing reference orientation plus actual
# torso/limb motion, and verify derived local neck continuity at every source frame.
anchor=frozen[197][1]@frozen[197][0]
polygons=[x for x in [*ns['dynamic'],*ns['stage']] if x.type in ('MESH','FONT') and x.name not in (H.name,hair.name)];polygons=list({x.name:x for x in polygons}.values())
def evaluate(f,pitch,yaw):
 frame(f);g=b.context.evaluated_depsgraph_get();q0,B=frozen[f]
 # One fixed small source-facing world correction multiplied onto each exact
 # original source pose; preserves original source nods, no frame-specific aim.
 q=B.inverted()@Q((0,0,1),math.radians(yaw))@Q((1,0,0),math.radians(pitch))@B@q0
 head.rotation_quaternion=q;b.context.view_layer.update();c=S.camera;eye=c.matrix_world.translation.copy()
 if f not in static:static[f]=BV([o.evaluated_get(g)for o in polygons if active(o)])
 he=H.evaluated_get(g);ha=hair.evaluated_get(g);forest=(static[f],BV([he,ha]));m={};world=he.matrix_world.to_quaternion().copy()
 for lab,(_,__,(loc,N,___))in marks.items():
  p=he.matrix_world@loc;n=he.matrix_world.to_quaternion()@N;v=p-eye;name,_,pt=first(forest,eye,v.normalized(),v.length+.045);proj=PJ(S,c,p);nd=n.dot(-v.normalized());rays=sum(len(ns['light_samples'](l,p,n,forest))for l in lights)
  m[lab]={'native_actual_UV_hit':name,'genuine_feature':name==H.name and pt is not None and (p-pt).length<.045 and nd>.29 and min(proj.x,1-proj.x,proj.y,1-proj.y)>.025 and rays>0,'incidence':nd,'clear_light_lanes':rays}
 head.rotation_quaternion=q0;b.context.view_layer.update();old_world=H.matrix_world.to_quaternion().copy()
 return q.copy(),m,world,old_world
# The original direct genuine F proof has teeth + >=1 eye on every frame;
# a narrow source-style diagnostic still requires all 3 exactly at f197. In
# addition select the possible coherent correction maximizing both-eyes all49,
# but never turn the unresolved full-motion ID into a pass if some stay occluded.
opts=[]
for a,z in ((0,-9),(0,-12),(0,-15),(0,-18),(-3,-12),(3,-12),(-6,-12),(6,-12),(-9,-9),(9,-9)):
 q,m,_,_=evaluate(197,a,z)
 if all(x['genuine_feature']for x in m.values()):opts.append((a,z))
print('Current actual source target197 genuine all-three candidate relative world corrections',opts,flush=True)
sol=[]
for a,z in opts:
 for mode in ('constant_relative_source_yaw','localized_source_ease'):
  r=[];last=None;worldlast=None;oldlast=None;bad=False;num=0
  for f in range(172,221):
   if mode=='constant_relative_source_yaw':w=1.
   else:
    u=max(0.,min(1.,(f-188)/6.,(207-f)/7.));w=u*u*(3-2*u)
   q,m,world,old_world=evaluate(f,a*w,z*w);delta=angle(q,last)if last else None;wd=angle(world,worldlast)if worldlast else None;od=angle(old_world,oldlast)if oldlast else None;orig=angle(q,frozen[f][0]);last=q.copy();worldlast=world;oldlast=old_world
   truth={k:v['genuine_feature']for k,v in m.items()};ok=truth['teeth'] and (truth['left_eye']or truth['right_eye']);all3=all(truth.values());num+=int(all3)
   if not ok or (f==197 and not all3) or (wd is not None and abs(wd-od)>.1):bad=True;break
   r.append({'f':f,'source_frame':2*(f-1),'same_native_head_q':list(q),'original_native_delta_rad':orig,'adjacent_native_delta_rad':delta,'actual_world_adjacent_rad':wd,'original_world_adjacent_rad':od,'features':m,'all_three_visible':all3,'genuine_teeth_and_one_eye':ok})
  print('Actual source visual trajectory candidate',a,z,mode,'frames',len(r),'all3',num,flush=True)
  if not bad:sol.append((-num,sum(x['original_native_delta_rad']for x in r),a,z,mode,r))
  # Stop once one fully genuine all49 is available, otherwise compare a few
  # source-coherent candidates, not arbitrary every-frame pose variants.
  if not bad and num==49:break
 if sol and min(x[0]for x in sol)==-49:break
assert sol,'No source-coherent genuine target197 and continuous smile; HOLD'
_,_,a,z,mode,rows=min(sol,key=lambda x:(x[0],x[1]));print('Selected source-correct coherent native gaze',mode,a,z,'real all3',sum(x['all_three_visible']for x in rows),flush=True)
for row in rows:
 f=row['f'];frame(f);head.rotation_quaternion=Q(row['same_native_head_q']);head.keyframe_insert('rotation_quaternion',frame=f)
for fc in D.animation_data.action.fcurves:
 if fc.data_path=='pose.bones["Head"].rotation_quaternion':
  for k in fc.keyframe_points:
   if 172<=k.co.x<=220:k.interpolation='LINEAR'
  fc.update()
frame(197);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=True)
out.write_text(json.dumps({'actual_output_native_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'actual_rows':rows,'same_role_original_graph_unchanged':True,'scope':'F49 real Misc59 continuous visible teeth and at least one genuine eye; target197 must be all3, report remaining hair-occluded eye frames; unresolved whole motion ID still OPEN, no visual or raster pass','whole_motion_017_OPEN':True,'world_aim_adjustment_pitch_yaw_deg':[a,z],'mode':mode,'both_eyes_and_teeth_all49_count':sum(r['all_three_visible']for r in rows),'other_eye_occlusion_native_frames':[r['f']for r in rows if not r['all_three_visible']],'max_adjacent_radian':max(r['adjacent_native_delta_rad']for r in rows if r['adjacent_native_delta_rad'] is not None),'elapsed_s':time.monotonic()-t0},indent=2)+'\n');print('actual complete F49 canonical UV temporal native correction',max(r['original_native_delta_rad']for r in rows),time.monotonic()-t0,flush=True)
