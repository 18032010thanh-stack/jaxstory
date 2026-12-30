"""S09 same actual C6 classroom and twelve immutable roles; source curious glance, original raised shoulder and question."""
from pathlib import Path
import sys,json,math,hashlib,bpy as b
from mathutils import Vector as V,Quaternion as Q,Matrix
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sets_and_cast import st
from use_cast_c6 import audit
from misc_preflight import preload,from_saved,verify_saved
from sh01_solid_guard import Solid
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert mode in ('guard','snap','full'), 'Current approved saved stage only; historical preflight/solve modes disabled';O=D/(args[1] if len(args)>1 else 'scene09_r2');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
P=O/'S09_Classroom_Stage_First.blend';assert P.is_file(),'Rehydrate exact approved current stage first';restored=True
base=P if restored else T/'scene06_work/scene06_r6/snapshots/S06_Protest_1242.blend';b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={};S.frame_start=1683;S.frame_end=2000
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['SH01 class set | locally built'];K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg');rev={x['id']:k for k,x in audit.items()};roles={}
for o in S.objects:
 if o.get('cast_id'):
  n=rev[o['cast_id']];roles[n]=(o,{k:b.data.objects[n+' | '+k].parent for k in K})
assert len(roles)==12
lead,j=roles['Lead'];prior_file=T/'scene06_work/same_classroom_actual_geometry_preplanning.json';sol_file=D/'s09_seated_real_arm_solution.json';assert hashlib.sha256(prior_file.read_bytes()).hexdigest()=='f21a955751777c786f4ae2af7882f8e19fe328281fff9d8953a0796c67975aea' and hashlib.sha256(sol_file.read_bytes()).hexdigest()=='ff7cb953ce47629253f32167565ae17887d180229ff5fcb3f8f5770429086ad5','Exact original seated geometry and approved current desk and shoulder solution required';prev=json.loads(prior_file.read_text())['roles']['TCH-LEAD'];solution=json.loads(sol_file.read_text())
if not restored:
 lead.location=prev['root'];lead.rotation_mode='XYZ';lead.rotation_euler=(0,0,0)
 for k in K:j[k].rotation_mode='QUATERNION';j[k].rotation_quaternion=Q(prev['body']['Lead | '+k]['joint_quat'])
 j['Right Arm'].rotation_quaternion=Q(solution['q_start'])
 desk=b.data.objects[solution['desk_original_parent_existing_group_name']];desk.matrix_world=Matrix(solution['desk_original_world_transform'])
 b.context.view_layer.update()
tracks={'Lead':[(0,39),(1771,5),(1812,130)],'Orange':[(0,47)],'Redhead':[(0,1)],'Brunette':[(0,17),(1771,47)],'LeftStudent':[(0,17),(1771,47)],'Sport':[(0,47)],'BlondDark':[(0,47)],'BlondWhite':[(0,47)],'Nerd':[(0,47)],'CatBlack':[(0,47)],'AuburnPlaid':[(0,47)],'SkyBlue':[(0,47)]}
change=from_saved(tracks) if restored else preload((0,0,{}),tracks,1682)
qstart=Q(solution['q_start']);qend=Q(solution['q_end'])
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
head0={n:zz['Head'].rotation_euler.to_quaternion() if zz['Head'].rotation_mode!='QUATERNION' else zz['Head'].rotation_quaternion.copy() for n,(r,zz) in roles.items()}
# Head tracks assigned once independent of prior scene save position; immutable head pivot, actual listener gaze.
def frame(f):
 S.frame_set(f+1);t=(f-1682)/60;change(f)
 for i,(n,(r,zz)) in enumerate(roles.items()):
  h=zz['Head'];h.rotation_mode='QUATERNION'
  if n=='Lead':
   if f<1771:
    yaw=32+6*smooth((f-1690)/25);pitch=0
   else:
    yaw=-11-8*smooth((f-1771)/10)-4*smooth((f-1812)/35);pitch=1.5*math.sin((f-1771)*.10)
  elif n=='Orange':
   yaw=0.0+2.0*math.sin(t*1.8) if f>=1771 else -53-8*smooth((f-1690)/28);pitch=0
  elif n in ('Brunette','LeftStudent'):
   yaw=8 if f>=1771 else 10+14*smooth((f-1682-(i%5))/19);pitch=-4 if f<1771 else 0
  elif n=='Redhead':
   yaw=-7 if f>=1771 else -22+8*smooth((f-1691)/17);pitch=1.5
  else:
   yaw=(-1)**i*(2+2*math.sin(t*1.8+i));pitch=1.3*math.sin(t*2.1+i)
  h.rotation_quaternion=Q((0,0,1),math.radians(yaw))@Q((1,0,0),math.radians(pitch))
 j['Right Arm'].rotation_quaternion=qstart.slerp(qend,smooth((f-1773)/13)).slerp(Q((1,0,0),math.radians(-164)),smooth((f-1804)/7))
 b.context.view_layer.update();h=ctr(b.data.objects['Lead | Head'])
 if f<1771:
  u=smooth((f-1682)/43);E=V((3.65,-10.2,6.95)).lerp(V((2.50,-9.90,6.87)),u);look(E,h,(284,395-10*u),35.8+.7*u)
 elif f<1812:
  u=smooth((f-1771)/40);E=V((2.40,-10.10,6.75)).lerp(V((2.72,-10.05,6.73)),u);look(E,h,(275,531-6*u),37.2)
 else:
  u=smooth((f-1812)/90);E=V((4.20,-9.50,6.50)).lerp(V((3.90,-8.65,6.40)),u);look(E,h,(263,472-3*u),35.5+.9*u)
 b.context.view_layer.update()
if mode=='preflight':
 frame(1682);S.render.filepath='//S09_Classroom_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);verify_saved();print('S09 exact same actual classroom and all authentic faces preflight saved',flush=True);sys.exit(0)
proof=verify_saved();assert not len(b.data.libraries);(O/'S09_Classroom_loaded_actual_misc_preflight.json').write_text(json.dumps(proof,indent=2))
STATIC=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and not o.hide_render and any(x in o.name.lower() for x in ('wall','wainscot','ceiling','soffit','plank','subfloor','desktop','desk leg','chair','foot rail','book hard cover','book page block','notebook','pencil','worksheet paper'))]
def hit(a,z):return bool((a.overlap(z) and a.tree.overlap(z.tree)) or enclosed(a,z))
def sat(a,z,MA,MB):
 ax=[MA.to_3x3().col[i].normalized() for i in range(3)];bx=[MB.to_3x3().col[i].normalized() for i in range(3)];axes=ax+bx+[u.cross(w).normalized() for u in ax for w in bx if u.cross(w).length>1e-5];g=[]
 for u in axes:
  aa=[p.dot(u) for p in a.v];bb=[p.dot(u) for p in z.v];g.append(min(max(aa),max(bb))-max(min(aa),min(bb)))
 return min(g)
def stock_tangent(a,z):
 pa,da,na=a.depth(z);pb,db,nb=z.depth(a);ov=sat(a,z,a.ob.matrix_world,z.ob.matrix_world)
 return pa>0 and abs(ov)<=3e-6 and da<=1e-6 and db<=1e-6 and na==nb==0
# Cached actual unchanged original lower and stationary arms; independent source head/Lead-arm.
constant={n:{k:Solid(b.data.objects[n+' | '+k]) for k in K if k!='Head' and not (n=='Lead' and k=='Right Arm')} for n in roles}
absolute_static={n:[x for x in STATIC if all(bb[1]>r.location[i]-4.2 and bb[0]<r.location[i]+4.2 for i,bb in enumerate(x.b))] for n,(r,zz) in roles.items()}
def guard(f):
 by={n:{**constant[n],'Head':Solid(b.data.objects[n+' | Head'])} for n in roles};by['Lead']['Right Arm']=Solid(b.data.objects['Lead | Right Arm']);env=[];cross=[];selfx=[];seams=[]
 for n,parts in by.items():
  for k,a in parts.items():
   for z in absolute_static[n]:
    if hit(a,z):env.append([a.name,z.name,a.depth(z),z.depth(a)])
  for p,k in enumerate(K):
   for l in K[p+1:]:
    a,z=parts[k],parts[l]
    if not hit(a,z):continue
    if {k,l} in ({'Head','Torso'},{'Left Leg','Right Leg'},{'Torso','Left Leg'},{'Torso','Right Leg'}):continue
    if ({k,l} in ({'Left Arm','Torso'},{'Right Arm','Torso'}) or (n=='BlondWhite' and {k,l}=={'Left Arm','Left Leg'})) and stock_tangent(a,z):seams.append([a.name,z.name]);continue
    selfx.append([a.name,z.name,a.depth(z),z.depth(a)])
 keys=list(by)
 for i,n in enumerate(keys):
  for m in keys[i+1:]:
   if (roles[n][0].location-roles[m][0].location).length>6.:continue
   for a in by[n].values():
    for z in by[m].values():
     if hit(a,z):cross.append([a.name,z.name,a.depth(z),z.depth(a)])
 cams=[x.name for x in STATIC+[a for ps in by.values() for a in ps.values()] if all(bb[0]+.001<C.location[i]<bb[1]-.001 for i,bb in enumerate(x.b)) and inside(x.tree,C.location)]
 return {'f':f,'all_original_actual_role_environment_and_prop':env,'all_actual_cross_role':cross,'all_nonadjacent_self_and_nonzero_shoulder':selfx,'documented_numerical_original_shoulder_tangent':seams,'actual_camera_inside_solid':cams,'lead_native_source_raised_q':list(j['Right Arm'].rotation_quaternion),'source_misc':next(i for t,i in reversed(tracks['Lead']) if t<=f),'fixed_true_prior_seat_root_and_original_legs':list(lead.location)==prev['root'] and all(j[k].rotation_quaternion.rotation_difference(Q(prev['body']['Lead | '+k]['joint_quat'])).angle<1e-6 for k in ('Left Leg','Right Leg','Torso'))}
rows=[];frames=list(range(1682,1728))+list(range(1771,1903));keys=(1682,1700,1727,1771,1776,1781,1786,1811,1812,1850,1902)
for f in frames:
 frame(f);rows.append(guard(f))
 if mode in ('snap','full') and (mode=='full' or f in keys):
  if mode in ('snap','full') and f in keys:
   snap=O/'snapshots';snap.mkdir(exist_ok=True);S.render.filepath='//S09_Classroom_native.png';b.ops.wm.save_as_mainfile(filepath=str(snap/f'S09_Classroom_{f:04d}.blend'),compress=True)
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/'s09_classroom_native_geometry_guard.json').write_text(json.dumps(rows,indent=2));print('S09 complete original seated class and genuine raise',mode,len(rows),flush=True)
