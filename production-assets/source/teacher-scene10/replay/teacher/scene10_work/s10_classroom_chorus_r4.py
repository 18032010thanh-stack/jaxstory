"""S10 same actual C6 classroom and twelve immutable roles; source curious glance, original raised shoulder and question."""
from pathlib import Path
import sys,json,math,hashlib,bpy as b
from mathutils import Vector as V,Quaternion as Q,Matrix
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sets_and_cast import st
from use_cast_c6 import audit
from misc_preflight import preload,from_saved,verify_saved
from sh01_solid_guard import Solid
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert mode in ('guard','snap','full'),'Current approved saved stage only; historical preflight/alternate engines disabled';O=D/(args[1] if len(args)>1 else 'scene10_r3');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
P=O/'S10_Classroom_Stage_First.blend';assert P.is_file(),'Rehydrate exact approved current stage first';restored=True
base=P if restored else T/'scene09_work/scene09_r2/snapshots/S09_Classroom_1902.blend';b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={};S.frame_start=2001;S.frame_end=2154
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['SH01 class set | locally built'];K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg');rev={x['id']:k for k,x in audit.items()};roles={}
for o in S.objects:
 if o.get('cast_id'):
  n=rev[o['cast_id']];roles[n]=(o,{k:b.data.objects[n+' | '+k].parent for k in K})
assert len(roles)==12
lead,j=roles['Lead'];sol_file=D/'s10_chorus_actual_stock_pose_solution.json';assert hashlib.sha256(sol_file.read_bytes()).hexdigest()=='480fbeebcef3631292e6aa4d7d3ad260340411f54b5632e854875dcf833414de','Exact approved original stock chorus pose table required';solution=json.loads(sol_file.read_text());base_lower={n:{k:[list(r) for r in b.data.objects[n+' | '+k].matrix_world] for k in ('Torso','Left Leg','Right Leg')} for n in roles}
assert all(q['raised'] for ps in solution.values() for q in ps.values())
tracks={n:[(0,27 if n in ('Brunette','LeftStudent','BlondDark','CatBlack','SkyBlue') else 61)] for n in roles}
change=from_saved(tracks) if restored else preload((0,0,{}),tracks,2059)
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
# Source opens after actual offcamera chorus onset; the class is already holding raised arms.
# Original previous Lead right shoulder endpoint preserved precisely; independently chosen real source high stock shoulders, same lower body.
head0={n:zz['Head'].rotation_euler.to_quaternion() if zz['Head'].rotation_mode!='QUATERNION' else zz['Head'].rotation_quaternion.copy() for n,(r,zz) in roles.items()}
def frame(f):
 S.frame_set(f+1);t=(f-2059)/60;change(f)
 for i,(n,(r,zz)) in enumerate(roles.items()):
  for k in ('Left Arm','Right Arm'):
   a=zz[k];a.rotation_mode='QUATERNION';q=Q(solution[n][k]['q'])
   # Distinct small original held-shoulder articulations on chant accents, not a synchronized repeated lift.
   amp=0 if n=='Lead' and k=='Right Arm' else 1.5+(i%3)*.55;w=amp*math.sin(t*(5.4+(i%4)*.45)+i*.47+(0 if k=='Left Arm' else .8))*smooth((f-2059)/4)
   a.rotation_quaternion=q@Q((1,0,0),math.radians(w))
  h=zz['Head'];h.rotation_mode='QUATERNION';yaw=(15 if n=='Lead' else 8+(i%3-1)*4)+3.6*math.sin(t*(4.0+(i%3)*.8)+i*.7);pitch=(-14 if n=='Brunette' else 0)+2.5*math.sin(t*5.0+i*1.3);h.rotation_quaternion=Q((0,0,1),math.radians(yaw))@Q((1,0,0),math.radians(pitch))
 b.context.view_layer.update();h=ctr(b.data.objects['Lead | Head']);u=smooth((f-2059)/8);v=smooth((f-2067)/34)
 E=V((6.80,-10.80,7.25)).lerp(V((7.20,-9.60,7.35)),u)+V((.02,.08,-.04))*v;look(E,h,(247-7*u,413-3*u),28.5+4.5*u+.10*v)
 b.context.view_layer.update()
if mode=='preflight':
 frame(2059);S.render.filepath='//S10_Classroom_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);verify_saved();print('S10 exact same actual classroom and all authentic faces preflight saved',flush=True);sys.exit(0)
proof=verify_saved();assert not len(b.data.libraries);(O/'S10_Classroom_loaded_actual_misc_preflight.json').write_text(json.dumps(proof,indent=2))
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
constant={n:{k:Solid(b.data.objects[n+' | '+k]) for k in ('Torso','Left Leg','Right Leg')} for n in roles}
absolute_static={n:[x for x in STATIC if all(bb[1]>r.location[i]-4.2 and bb[0]<r.location[i]+4.2 for i,bb in enumerate(x.b))] for n,(r,zz) in roles.items()}
def guard(f):
 by={n:{**constant[n],**{k:Solid(b.data.objects[n+' | '+k]) for k in ('Head','Left Arm','Right Arm')}} for n in roles};env=[];cross=[];selfx=[];seams=[]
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
 return {'f':f,'all_original_actual_role_environment_and_prop':env,'all_actual_cross_role':cross,'all_nonadjacent_self_and_nonzero_shoulder':selfx,'documented_numerical_original_shoulder_tangent':seams,'actual_camera_inside_solid':cams,'lead_native_source_raised_q':list(j['Right Arm'].rotation_quaternion),'source_misc':next(i for t,i in reversed(tracks['Lead']) if t<=f),'fixed_true_prior_seat_root_and_original_legs':all([list(r) for r in b.data.objects[n+' | '+k].matrix_world]==base_lower[n][k] for n in roles for k in ('Torso','Left Leg','Right Leg'))}
rows=[];frames=list(range(2059,2102));keys=(2059,2067,2085,2101)
for f in frames:
 frame(f);rows.append(guard(f))
 if mode in ('snap','full') and (mode=='full' or f in keys):
  if mode in ('snap','full') and f in keys:
   snap=O/'snapshots';snap.mkdir(exist_ok=True);S.render.filepath='//S10_Classroom_native.png';b.ops.wm.save_as_mainfile(filepath=str(snap/f'S10_Classroom_{f:04d}.blend'),compress=True)
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/'s10_classroom_native_geometry_guard.json').write_text(json.dumps(rows,indent=2));print('S10 complete original seated class and genuine raise',mode,len(rows),flush=True)
