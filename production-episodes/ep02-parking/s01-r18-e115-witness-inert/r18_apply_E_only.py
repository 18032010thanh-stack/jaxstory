import bpy as B,sys,json,math,itertools,hashlib
from mathutils import Vector as V
from pathlib import Path
S=B.context.scene; P=Path(B.data.filepath).resolve()
assert S.frame_start==1 and S.frame_end==147 and S.render.resolution_x==432 and S.render.resolution_y==768 and S.render.fps==30
assert S.view_settings.view_transform=='Standard'
T=S.objects['TOY | bubble coupe root']; H=S.objects['BabySister | Head']; BA=S.objects['BabySister']
assert P.name=='Parking_R17_Bright_Cartoon_Witness.blend' and S.objects.get('R17 face-linked driver insert bounce')
G=sorted([o for o in T.children_recursive if o.type=='MESH' and o not in BA.children_recursive],key=lambda o:o.name)
W=sorted([o for o in G if o.name.startswith('Toy actual rubber wheel')],key=lambda o:o.name)
R=sorted([o for o in G if o.name.startswith('Toy front steering wheel circle')],key=lambda o:o.name)
PA=[S.objects[n] for n in ('Plate.001','BabySister | Right Arm')]
FPTS=[(u,-.59,v)for u in (-.50,-.333,-.167,0.,.167,.333,.50)for v in (-.43,-.286,-.143,0.,.143,.286,.43)]
LAND=[(-.13,-.59,.09),(.13,-.59,.09),(0,-.59,-.14),(0,-.59,.15),(0,-.59,-.05)]
aspect=768/432
def getpoints(o,d,sizes=10):
 q=o.evaluated_get(d); m=q.matrix_world
 if q.hide_render:return []
 mesh=q.to_mesh()
 try:
  v=[x.co.copy()for x in mesh.vertices]
  if not v:return []
  ids=set(range(0,len(v),max(1,len(v)//sizes)))
  for k in range(3):ids.update([max(range(len(v)),key=lambda i:v[i][k]),min(range(len(v)),key=lambda i:v[i][k])])
  return [m@v[i]for i in sorted(ids)]
 finally:q.to_mesh_clear()
def st(f):
 S.frame_set(f);B.context.view_layer.update();d=B.context.evaluated_depsgraph_get()
 assert S.camera.name[2]=='E'
 face=H.matrix_world
 C=H.evaluated_get(d).matrix_world; F0=(C.to_quaternion()@V((0,-1,0))).normalized()
 ctx={'f':f,'d':d,'t':T.matrix_world.translation.copy(),'fc':face@V((0,-.5,0)),'normal':F0,'face':[face@V(q)for q in FPTS],
      'land':[face@V(q)for q in LAND],'bbox':[q.evaluated_get(d).matrix_world@V(x)for q in G if not q.evaluated_get(d).hide_render for x in q.bound_box],
      'wheels':{o.name:getpoints(o,d,7)for o in W}, 'palm':{o.name:getpoints(o,d,15)for o in PA}, 'rim':{o.name:getpoints(o,d,4)for o in R}}
 return ctx
def shot(ctx,cfg,detail=False):
 dx,dy,h,aim,lens,shift=cfg;f=ctx['f'];v=(f-109)/15-.5
 t=ctx['t'];pos=t+V((dx+.067*v,dy+.052*v,h-.02*v));at=t+V((-.15,0,aim))
 r0=(at-pos).to_track_quat('-Z','Y');at+=r0@V((shift,0,0));rot=(at-pos).to_track_quat('-Z','Y');forw=rot.inverted()
 def proj(p):
  q=forw@(p-pos)
  if q.z>=-.03:return (1e8,1e8)
  k=lens/32/(-q.z);return (.5+q.x*k*aspect,.5+q.y*k)
 def rg(q):return min(q)>0.018 and max(q)<.982
 car=[proj(p)for p in ctx['bbox']];xs=[q[0]for q in car];zs=[q[1]for q in car];lo,hi=min(xs),max(xs);bot,top=min(zs),max(zs);wid=hi-lo
 crop_ok=lo>=.014 and hi<=.986 and bot>=.02 and top<=.98 and .67<=wid<=.975
 d=ctx['d'];n=ctx['normal'];cos=(pos-ctx['fc']).normalized().dot(n)
 if not crop_ok or cos<.36:return {'reason':'crop/frontal','cos':cos,'car':[lo,hi,bot,top]}
 def true(p,obj,front=False):
  uv=proj(p)
  if not rg(uv):return (False,uv,None,0.)
  diff=p-pos;ok,q,norm,_,hit,_=S.ray_cast(d,pos,diff.normalized(),distance=diff.length+.035)
  # A nominal head hit on a side/back polygon does not count as front-face proof.
  nn=norm.dot(n)if ok else -1
  return (ok and hit.name==obj and (not front or nn>.78),uv,hit.name if ok else None,nn)
 details=[true(q,H.name,True)for q in ctx['face']]
 visible=[a[1]for a in details if a[0]]
 lands=[true(q,H.name,True)for q in ctx['land']]
 if not visible:return {'reason':'no_front_face','frontal_cos':cos,'landmarks':lands,'grid':details,'car':[lo,hi,bot,top]}
 facew=(max(q[0]for q in visible)-min(q[0]for q in visible))*432
 faceh=(max(q[1]for q in visible)-min(q[1]for q in visible))*768
 
 def named(group,cap=999):
  out={};ct=0
  for nm,ps in ctx[group].items():
   for q in ps:
    if true(q,nm)[0]:ct+=1;out[nm]=out.get(nm,0)+1
    if ct>=cap:return out
  return out
 p=named('palm',36);r=named('rim',27);w=named('wheels',36)
 
 fcx,fcy=proj(ctx['fc'])
 score=facew*2.5+faceh*.8+len(visible)*1.3+sum(a[0]for a in lands)*6 + 28*cos + 12*min(wid/.92,1) - 16*abs(wid-.92)-12*abs(fcx-.48)-8*abs(fcy-.57)+min(sum(p.values()),18)*.55+min(len(r),7)*1.4
 out={'reason':'metrics','frame':f,'score':score,'actual_face_front_grid_visible':len(visible),'actual_face_landmarks':[a[0]for a in lands],'head_front_visible_bbox_px':[facew,faceh],'face_orientation_cos':cos,'full_car_uv':[lo,hi,bot,top],
      'palm_true_hits':p,'rim_true_hits':r,'actual_tire_true_hits':w,'face_uv':(fcx,fcy)}
 if detail:out['face_grid_raw']=details;out['landmark_raw']=lands
 return out




# Exact focused native mutation; no Blender raster or world/global art changes.
recipe_path,prev_report,report_path,dst=map(lambda s:Path(s).resolve(),sys.argv[sys.argv.index('--')+1:])
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
R18=json.loads(recipe_path.read_text());R17=json.loads(prev_report.read_text());cfg=tuple(R18['selected_camera'])
assert R18['only_output_ordinals']==[115] and R18['only_edit_blender_frames']==[109,124]
assert R17['fixed_147_state_semantic_sha256']==R18['source_R17_semantic_matrix_hash'] and R17['unchanged_real_147_actor_prop_matrices_and_AD_camera']
assert R18['r17_recipe_sha256']==sha(P.parent/'r17_source_bright_cartoon_recipe.json')
assert dst.name=='Parking_R18_E115_Face_Clear_Witness.blend' and dst.parent==P.parent and not dst.exists() and not report_path.exists()
L=S.objects['R17 face-linked driver insert bounce'];F=L.data
assert F.type=='SUN' and tuple(L.light_linking.receiver_collection.objects)==(H,)
old_angle=F.angle;assert abs(math.degrees(old_angle)-23)<1e-4
def fixed(f):
 S.frame_set(f);B.context.view_layer.update();d=B.context.evaluated_depsgraph_get()
 vals={}
 def mat(q):return [round(float(x),8) for a in q for x in a]
 for o in sorted(S.objects,key=lambda q:q.name):
  q=o.evaluated_get(d)
  if o.type not in ('CAMERA','LIGHT'):
   vals[o.name]=[o.type,mat(q.matrix_world),bool(q.hide_render),[a.material.name if a.material else None for a in o.material_slots] if o.type=='MESH' else [],[mat(z.matrix)for z in q.pose.bones] if o.type=='ARMATURE' else []]
 light={o.name:[mat(o.matrix_world),round(o.data.energy,7),round(o.data.angle,7)if o.data.type=='SUN'else None,list(o.data.color)]for o in S.objects if o.type=='LIGHT' and (o!=L or not 109<=f<=124)}
 cam=S.camera
 fixedcam=[cam.name,mat(cam.matrix_world),round(cam.data.lens,7)]if not 109<=f<=124 else [cam.name]
 return hashlib.sha256(json.dumps([vals,light,fixedcam],sort_keys=True,separators=(',',':')).encode()).hexdigest()
before=[fixed(f)for f in range(1,148)]
anchors={}
for f in (108,125):
 S.frame_set(f);B.context.view_layer.update();anchors[f]=(L.location.copy(),L.rotation_quaternion.copy());assert F.energy==0
cam=S.objects['01E Close actual baby palm steering'];assert cam.data.lens==17 and cam.rotation_mode=='QUATERNION';assert cam.animation_data and L.animation_data
def erase(obj):
 for fc in obj.animation_data.action.fcurves:
  if fc.data_path not in ('location','rotation_quaternion'):continue
  for i in reversed(range(len(fc.keyframe_points))):
   if 109<=fc.keyframe_points[i].co.x<=124:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
  fc.update()
erase(cam);erase(L)
for f,(loc,rot)in anchors.items():
 L.location=loc;L.rotation_quaternion=rot;L.keyframe_insert('location',frame=f);L.keyframe_insert('rotation_quaternion',frame=f)
for f in (109,124):
 F.energy=R18['local_face_light']['new_energy'];F.keyframe_insert('energy',frame=f)
for f in (1,108,109,124,125,147):
 F.angle=math.radians(R18['local_face_light']['new_angle_degrees'])if 109<=f<=124 else old_angle
 F.keyframe_insert('angle',frame=f)
for fc in F.animation_data.action.fcurves:
 if fc.data_path in ('energy','angle'):
  for p in fc.keyframe_points:p.interpolation='CONSTANT'
cam.data.lens=cfg[4]
def pose(ctx):
 dx,dy,h,aim,lens,shift=cfg;f=ctx['f'];v=(f-109)/15-.5
 t=ctx['t'];pos=t+V((dx+.067*v,dy+.052*v,h-.02*v));at=t+V((-.15,0,aim))
 a0=(at-pos).to_track_quat('-Z','Y');at+=a0@V((shift,0,0));rot=(at-pos).to_track_quat('-Z','Y')
 center=H.matrix_world@V((0,-.59,0));I=(pos-center).normalized()
 return pos,rot,center,I
for f in range(109,125):
 ctx=st(f);pos,rot,center,I=pose(ctx)
 cam.location=pos;cam.rotation_quaternion=rot;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
 L.location=center+I*3.15;L.rotation_quaternion=(-I).to_track_quat('-Z','Y');L.keyframe_insert('location',frame=f);L.keyframe_insert('rotation_quaternion',frame=f)
for ob in (cam,L):
 for fc in ob.animation_data.action.fcurves:
  if fc.data_path in ('location','rotation_quaternion'):
   for p in fc.keyframe_points:
    if 108<=p.co.x<=125:p.interpolation='LINEAR'
result=[]
for f in range(109,125):
 ctx=st(f);pos,rot,center,I=pose(ctx);m=shot(ctx,cfg,detail=f==116)
 assert m['reason']=='metrics' and m['actual_face_front_grid_visible']>=14 and all(m['actual_face_landmarks'][:3]) and m['head_front_visible_bbox_px'][0]>=24 and m['head_front_visible_bbox_px'][1]>=33 and m['face_orientation_cos']>=.79
 assert sum(m['palm_true_hits'].values())>=6 and m['palm_true_hits'].get('Plate.001',0)>=2 and len(m['rim_true_hits'])>=3 and len(m['actual_tire_true_hits'])>=2
 assert (S.camera.matrix_world.translation-pos).length<1e-5 and (S.camera.matrix_world.to_quaternion()@V((0,0,-1))-(rot@V((0,0,-1)))).length<1e-5
 J=(L.matrix_world.to_quaternion()@V((0,0,1))).normalized()
 assert J.dot(I)>1-1e-7 and abs(F.energy-1.6)<1e-6
 def surf(pt):
  diff=pt-pos;d=ctx['d'];ok,a,n,_,o,_=S.ray_cast(d,pos,diff.normalized(),distance=diff.length+.035)
  if ok and o.name==H.name and n.dot(ctx['normal'])>.78:return (a,n)
 face=[surf(p)for p in ctx['face']];land=[surf(p)for p in ctx['land']];assert all(land[:3])
 def light(x):
  a,n=x;ok,_,_,_,o,_=S.ray_cast(ctx['d'],a+n*.002,J,distance=150.)
  return {'lambert':n.dot(J),'blocker':o.name if ok else None}
 visible=[light(x)for x in face if x];core=[light(x)for x in land[:3]]
 assert sum(x['blocker'] is None and x['lambert']>.54 for x in visible)>=14
 assert all(x['blocker'] is None and x['lambert']>.65 for x in core)
 result.append({'frame':f,'source_native_ordinal':2*(f-1),'actual_camera_pose_front_angle_and_direct_surface':m,'actual_linked_light_front_points':visible,'actual_core_face_fill':core})
after=[fixed(f)for f in range(1,148)]
assert before==after,'Unapproved geometry, active A/B/C/D/F camera or non-E lighting shift'
S.frame_set(1);B.context.view_layer.update();B.context.preferences.filepaths.save_version=0
B.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
out={'schema':1,'actual_reconstructed_R17_input_native_sha256':sha(P),'actual_current_R18_native_sha256':sha(dst),'r18_recipe_sha256':sha(recipe_path),
'protected_actual_all147_geometry_other_active_cameras_and_lights_exact_evaluations_sha256':hashlib.sha256(json.dumps(after,separators=(',',':')).encode()).hexdigest(),
'only_E_camera_and_source_face_link_changed':True,'untouched_five_actual_prior_witness_ordinals':[16,37,64,105,138],
'only_new_actual_requested_output_ordinals':[115],'all16_actual_native_E_source_front_face_and_steering_evidence':result,'no_visual_or_stage_approval':True}
report_path.write_text(json.dumps(out,indent=2)+'\n')
native_report=json.loads(P.with_suffix('.native.json').read_text())
dst.with_suffix('.native.json').write_text(json.dumps(native_report,indent=2)+'\n')
print('R18 only E actual 16 true front/eye/mouth/hand/rim/real direct fill and all147 other protected states exact. No local or cloud render.')
