"""SL01 revised physical blocking, exact owner-approved cast E. F0–97 only.
Keeps canonical staging object topology, actual physically grounded roots,
one held prop, no actor or structural scaling to cheat screen framing."""
from pathlib import Path
import os,sys,json,math,hashlib
BASE=Path(__file__).resolve().parent
MODE=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'keys'
FARGS=[int(x) for x in sys.argv[sys.argv.index('--')+2:] if x.isdigit()] if '--' in sys.argv else []
OUT=BASE/os.environ.get('SL01_OUT','render/S1-supportfix');OUT.mkdir(exist_ok=True,parents=True)
prior=BASE/'opening_v1k.py'; code=prior.read_text().split("\nif MODE=='fit':",1)[0]
d={'__file__':str(prior),'__name__':'stage_reuse_architecture'}
oldargv=sys.argv[:];sys.argv=['blender','--','keys'];exec(compile(code,str(prior),'exec'),d);sys.argv=oldargv
b=d['b'];st=d['st'];S=d['S'];cam=d['camera'];V=d['V'];Q=d['Q'];M=d['M'];rad=math.radians;np=d['np'];e=d['e'];pose_xyz=d['pose_xyz'];setcam=d['setcam'];land=d['land']
oldA=d['A'];oldP=d['P'];shoe=d['shoe'];pivot=d['pivot'];home=d['home']
# Use immutable reviewed Blender actor objects, not regenerated cosmetic copies.
CAST=BASE/'render/cast-pack-E/Slipper_Cast_Authoring.blend'
approved=json.loads((BASE/'locked/CAST_E/APPROVAL.json').read_text());assert approved['status']=='OWNER_CAST_APPROVED'
assert hashlib.sha256(CAST.read_bytes()).hexdigest()==approved['sha256']
for root in (oldA,oldP):
 for o in list(root.children_recursive)[::-1]:b.data.objects.remove(o,do_unlink=True)
 b.data.objects.remove(root,do_unlink=True)
# Remove only uncast donor rig from this shot copy; original approved Dad in packed cast stays untouched.
legacy=b.data.objects.get('DAD | R6')
if legacy:
 for ob in list(legacy.children_recursive)[::-1]:b.data.objects.remove(ob,do_unlink=True)
 b.data.objects.remove(legacy,do_unlink=True)
# Scene load packed only; exact owner-reviewed persistent asset object names.
role_names=json.loads((BASE/'audit/approved_role_names.json').read_text())
with b.data.libraries.load(os.environ['SLIPPER_CAST_RUNTIME'],link=False) as (src,dst):
 dst.objects=[n for rr in role_names.values() for n in rr]
for o in dst.objects:
 if o is not None and o.name not in S.collection.objects:S.collection.objects.link(o)
A=b.data.objects['Son'];P=b.data.objects['Mom']
assert A['SL_actor_id']=='SL.CH.SON' and P['SL_actor_id']=='SL.CH.MOM_REAL'
# Rebind visibility to the actual story state. The imported Mom was hidden in
# reviewed cast file solely to show Son from front; both are at baseline here.
def hidden(o,flag):
 o.hide_render=flag;o.hide_viewport=flag
for r in (A,P):
 for o in (r,*r.children_recursive):hidden(o,False)
for o in A.children_recursive:
 if o.name.startswith(('Son | transformation','Son transformed platinum','Son pearl bead')) or any(k in o.name for k in ('Son optical','Son blue sunglasses')):hidden(o,True)
 if o.parent and (o.parent.name.startswith(('Son | transformation','Son transformed platinum')) or o.parent.name=='Son | transformation pearl necklace'):hidden(o,True)
for o in P.children_recursive:
 if o.name.startswith('Mom | blue sunglasses') or (o.parent and o.parent.name=='Mom | blue sunglasses plot variation'):hidden(o,True)
J={k:b.data.objects['Son '+k] for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
Jm={k:b.data.objects['Mom '+k] for k in J}
d['A']=A;d['P']=P;d['J']=J;d['Jm']=Jm
# Binding proof for exact immutable body and look from E file (excluding the
# permitted authentic Misc channel step changes, which get separate manifest).
def hs(v):return hashlib.sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest()
def geom_sig(o):return hs([o.name,o.parent.name if o.parent else '',o.parent_bone,[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],list(o.location),list(o.scale)])
expected=json.loads((BASE/'render/cast-pack-E/cast_signature.json').read_text())['verified_models']
role_proof={}
for role,root in [('Son',A),('Mom',P)]:
 exp=expected[role]
 for key,h in exp['body_objects'].items():assert geom_sig(b.data.objects[role+' | '+key])==h,(role,key)
 assert list(root.scale)==exp['scale'] and root['immutable_rig_mesh_signature']==exp['signature']
 role_proof[role]=dict(actor_id=root['SL_actor_id'],root=root.name,body_hash=exp['signature'],parts=exp['body_objects'],root_scale=exp['scale'],approved_asset_file_sha256=approved['sha256'],from_packed_library=True)
# Real Misc switch: recreate only the approved face material's active composite
# image from original authorized panel texture; no detached overlays, no rig/UV edits.
panel=d['panel'];url=panel[2];misc={}
for role,choices in [('Son',[39,5]),('Mom',[59])]:
 h=b.data.objects[role+' | Head'];node=h.active_material.node_tree.nodes.active
 skin=np.array(h.active_material.diffuse_color[:3],dtype=np.float32)
 for k in choices:
  existing=next((im for im in b.data.images if im.name==role+' Misc '+str(k) and im.packed_file),None)
  if existing is None:
   src=b.data.images.load(url[k],check_existing=False);src.scale(384,384)
   px=np.empty(384*384*4,dtype=np.float32);src.pixels.foreach_get(px);b.data.images.remove(src)
   rgba=px.reshape(-1,4);alpha=rgba[:,3:4].copy();rgba[:,:3]=rgba[:,:3]*alpha+skin*(1-alpha);rgba[:,3]=1
   existing=b.data.images.new(role+' Authentic Misc '+str(k),384,384,float_buffer=True);existing.pixels.foreach_set(rgba.ravel());existing.update();existing.pack()
  misc[role,k]=(node,existing)
def se(k,m=59):
 for role,f in [('Son',k),('Mom',m)]:
  node,im=misc[(role,f)];node.image=im
# Use stair coordinates: unchanged architecture; choose exposed tread3 nose,
# clear walkable corridor and planted root. The scene is not shrunk.
b.context.view_layer.update(); H=pivot.matrix_world.copy();inv=H.inverted(); ZF=st.color('ffffff')
toW=lambda p:H@V(p)
toL=lambda p:inv@V(p)
tread=b.data.objects['Amber tread 3']
vp=[inv@(tread.matrix_world@v.co) for v in tread.data.vertices]
top=max(v.z for v in vp)
# The sole is supported on the upper exposed tread surface, while the strap
# is within reach from the side; its center remains inside the tread edge.
REST_LOCAL=V((1.071,.312,top+.001))
REST=toW(REST_LOCAL);RESTQ=H.to_quaternion()@Q((0,0,1),rad(65))
GRIP=V((.175,0,.142))
WRIST=V((0,-.045,-.063));TIP=V(d['PIV'])
rootyaw=rad(5.0) # 5 degrees world keeps both shoulders clear of the step
floor=max((v.co.z+b.data.objects['Oak floor long grain'].matrix_world.translation.z for v in b.data.objects['Oak floor long grain'].data.vertices),default=0.0)
# ground target = actual plane, within normal numerical tolerance
floorz=-.005
# Compute exact local reference arm radius under original stock pivots and uniform scale.
scale=A.scale.x
armvec=TIP*scale+WRIST
target=REST+RESTQ@GRIP
# Solve root once at planted contact using allowed root y and original torso yaw,
# preserving fixed shoulder radius even when the floor support is corrected.
POSE_ROOT_Y=1.485
neck=Q((0,0,1),rootyaw);q_local=(H.to_quaternion().inverted()@neck)
arm_anchor_local=q_local@(J['Left Arm'].location*scale)
zroot=3*scale+floorz
# Need derive min foot rest Z by exact source neutral model.
A.location=(0,0,zroot);pose_xyz(A,(0,0,math.degrees(rootyaw)))
for jo in J.values():pose_xyz(jo,(0,0,0))
b.context.view_layer.update()
neutral_foot_bottom=min((b.data.objects['Son | '+k].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects['Son | '+k].data.vertices)
zroot+=floorz-neutral_foot_bottom
target_local=toL(target);root_local_z=toL(V((0,0,zroot))).z
dy=target_local.y-(POSE_ROOT_Y+arm_anchor_local.y)
dz=target_local.z-(root_local_z+arm_anchor_local.z)
remaining=armvec.length**2-dy*dy-dz*dz
assert remaining>0,(remaining,dy,dz)
# Choose root x so the hand reaches forward/left rather than extending
# over the occupied stair. Target relative x negative for body mostly right in camera.
root_local_x=target_local.x-arm_anchor_local.x+math.sqrt(remaining)
END_L=V((root_local_x,POSE_ROOT_Y,root_local_z))
FIRST_L=V((END_L.x+.12,4.49,root_local_z))
# Physical fixed mom lane separated from the stair and boy, does not follow camera screen.
MOM_FROM=V((END_L.x+3.82,4.38,toL(V((0,0,3*.95))).z))
MOM_TO=V((END_L.x+5.40,4.75,MOM_FROM.z))
# Ground support helper follows real rigid leg root and never stretches either leg.
def support(root,role):
 b.context.view_layer.update()
 lo=min((b.data.objects[role+' | '+k].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects[role+' | '+k].data.vertices)
 root.location.z+=floorz-lo;b.context.view_layer.update()
def aiming_arm(point,vec=armvec,roll=0):
 root_q=A.matrix_world.to_quaternion()
 sh=J['Left Arm'].matrix_world.translation
 v=root_q.inverted()@(V(point)-sh)
 q=vec.rotation_difference(v)
 if roll:q=Q(v.normalized(),rad(roll))@q
 return q
def pin_now():
 q=J['Left Arm'].matrix_world.to_quaternion()
 return J['Left Arm'].matrix_world@TIP+q@WRIST
TARGET_PIN=(.33,.52)
SHOE_ANGLE=80.0
SHOE_TILT=.07
def pose_floor(f):
 # Source beats (not mechanical matching): walk; pause; eye leads down;
 # shoulder reaches; arm contacts; same shoe rises and settles.
 walk=e(f,5,47); lean=e(f,61,77);lift=e(f,77,89)
 A.location=toW(FIRST_L.lerp(END_L,walk))
 pose_xyz(A,(0,0,math.degrees(rootyaw)-2.0*(1-walk)))
 pose_xyz(J['Head'],(-1+25*e(f,51,57)-22*e(f,74,80)-3*e(f,82,89),0,4-7*e(f,18,45)-10*e(f,49,60)+10*e(f,73,81)))
 pulse=math.sin(walk*math.tau)
 for k,s in [('Left Leg',-1),('Right Leg',1)]:pose_xyz(J[k],(s*15*pulse,0,0))
 pose_xyz(J['Right Arm'],(2+7*pulse*(1-lean),-2,2))
 support(A,'Son')
 pstep=e(f,0,55);P.location=toW(MOM_FROM.lerp(MOM_TO,pstep))
 pose_xyz(P,(0,0,149+14*pstep));pose_xyz(Jm['Head'],(1,0,4))
 for k,s in [('Left Leg',-1),('Right Leg',1)]:pose_xyz(Jm[k],(s*15*math.sin(pstep*math.tau),0,0))
 pose_xyz(Jm['Left Arm'],(-9*math.sin(pstep*math.tau),0,0));pose_xyz(Jm['Right Arm'],(9*math.sin(pstep*math.tau),0,0));support(P,'Mom')
 se(39 if f<51 else 5,59)
 b.context.view_layer.update()
 init=Q((1,0,0),rad(-6*pulse))
 pick=aiming_arm(target,armvec,roll=0)
 sh=J['Left Arm'].matrix_world.translation
 # Lift forward toward reader without forfeiting the occupied stair boundary.
 # Select a physically reachable point on the source-like camera ray;
 # solve the exact original shoulder/wrist sphere and keep the projected
 # end palm visible instead of cropping the readable hero shoe.
 camera_mode(92);b.context.view_layer.update()
 m=cam.matrix_world;v=cam.data.view_frame(scene=S)
 lx,hx=min(q.x for q in v),max(q.x for q in v)
 ly,hy=min(q.y for q in v),max(q.y for q in v)
 tx,ty=TARGET_PIN
 dr=(m.to_quaternion()@V((lx+(hx-lx)*tx,hy-(hy-ly)*ty,v[0].z))).normalized()
 dd=m.translation-sh; aa=dr.dot(dd);disc=aa*aa-dd.dot(dd)+armvec.length**2
 length=-aa-.55*math.sqrt(max(0,disc))
 desired=m.translation+dr*length
 hold=aiming_arm(desired,armvec,roll=10)
 arm=J['Left Arm'];arm.rotation_mode='QUATERNION';arm.rotation_quaternion=init.slerp(pick,lean).slerp(hold,lift)
 b.context.view_layer.update()
 if f<=77:shoe.location=REST;shoe.rotation_euler=RESTQ.to_euler()
 else:
  hold_world=neck@hold
  # Face the recognizable rounded sole and band toward the actual reader.
  v=(toW((-.58,-2.88,2.19))-pin_now()).normalized()
  z=(v*SHOE_TILT+V((0,0,.72))).normalized()
  x=V((0,0,1)).cross(v).normalized(); y=z.cross(x).normalized(); z=x.cross(y).normalized()
  goal=M((tuple(x),tuple(y),tuple(z))).transposed().to_quaternion()@Q((0,0,1),rad(SHOE_ANGLE))
  orient=RESTQ.slerp(goal,e(f,78,88))
  shoe.location=pin_now()-orient@GRIP;shoe.rotation_euler=orient.to_euler()
 d['set_hidden'](d['glow'],f>=78)
 for o in d['magic_print']:d['set_hidden'](o,f>=78)
 b.context.view_layer.update()
def camera_mode(f):
 # Candidate physical camera trajectory. Camera first moves toward the
 # subject but never into the solid house; scene landmarks are tracked below.
 cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=32
 ck=[(0,(-1.1,-2.3,4.16),19.5,.15,.37),(20,(-.87,-2.34,3.72),21.5,.33,.34),(44,(-.20,-2.50,2.80),31.5,.55,.34),(55,(-.26,-2.56,2.70),32.0,.56,.35),
     (77,(-.38,-2.60,2.61),32.5,.62,.32),(92,(-.58,-2.88,2.19),29.2,.60,.315),(97,(-.60,-2.98,2.05),28.8,.58,.315)]
 for (a,aa,l,nx,ny),(z,zz,ll,xx,yy) in zip(ck,ck[1:]):
  if a<=f<=z:
   t=e(f,a,z); xyz=V(aa).lerp(V(zz),t);lens=l+(ll-l)*t;fx=nx+(xx-nx)*t;fy=ny+(yy-ny)*t;break
 face=J['Head'].matrix_world@V((0,-.54,.49))
 eye=toW(xyz);setcam(eye,face,lens);b.context.view_layer.update()
 x,y,_=land(face)
 cam.data.shift_x=(x-fx)*.5625;cam.data.shift_y=fy-y;b.context.view_layer.update()
# Coherent scene locomotion correction: use actual stock original pivots
# and actual sole corner anchors instead of previous sin + moving contact glide.
import sys as _sys
_sys.path.insert(0,str(BASE/'audit'))
from rigid_footplant import RigidFootPlant
_old_pose_floor=pose_floor
# Original path positions in actor world. Source root finish and stock neutral grounded pose unchanged.
def _yaw_path(start,end,y0,y1,s):
 delta=end-start;head=math.atan2(delta.x,-delta.y);orig=y0+(y1-y0)*s;off=math.atan2(math.sin(head-orig),math.cos(head-orig));weight=e(s,0,.18)*(1-e(s,.82,1));return orig+off*weight
_son_plant=RigidFootPlant(b,A,J,'Son',toW(FIRST_L),toW(END_L),5,47,4,lambda s:_yaw_path(toW(FIRST_L),toW(END_L),rootyaw-rad(2),rootyaw,s),floorz)
_mom_plant=RigidFootPlant(b,P,Jm,'Mom',toW(MOM_FROM),toW(MOM_TO),0,55,3,lambda s:_yaw_path(toW(MOM_FROM),toW(MOM_TO),rad(149),rad(163),s),floorz)
plant_meta={}
def pose_floor(f):
 _old_pose_floor(f)
 if f<47:plant_meta['Son']=_son_plant.solve(e(f,5,47),f)
 if f<55:plant_meta['Mom']=_mom_plant.solve(e(f,0,55),f)
 b.context.view_layer.update()
def info(f):
 q=J['Left Arm'].matrix_world.to_quaternion();prop=shoe.matrix_world.to_quaternion()
 return dict(source_frame=f,pts=f/60,carrier='STAIR' if f<=77 else 'SON_LEFT_ARM',
   palm_pin_error=(shoe.location+prop@GRIP-pin_now()).length,world_palm=list(pin_now()),world_prop=list(shoe.location),
   screen={'hero':land(shoe.location),'jax_eye':land(J['Head'].matrix_world@V((0,-.54,.49))),'mom_eye':land(Jm['Head'].matrix_world@V((0,-.52,.48)))},
   lens_mm=cam.data.lens,camera=list(cam.location),root_local=list(toL(A.location)),misc=39 if f<51 else 5,actor_ids=[A['SL_actor_id'],P['SL_actor_id']],actual_plant_metadata={k:v for k,v in plant_meta.items() if v['frame']==f})
# Reusable preflight import marker - no render until called.
if __name__=='__main__':
 d['holdpars'](json.loads((BASE/'audit'/'palmfit_J_selected.json').read_text())['params'])
 frames=list(range(98)) if MODE=='motion' else FARGS or [0,17,44,55,77,86,92,97]
 rows=[]; role_proof['input_root_lead']=list(END_L)
 (OUT/'approved_cast_binding.json').write_text(json.dumps(role_proof,indent=2))
 for f in frames:
  pose_floor(f);camera_mode(f);rows.append(info(f))
  S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f==92 and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/'SL01_F092_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(rows,indent=2))
 print('SL01 L actual frame keys only',len(rows),flush=True)
