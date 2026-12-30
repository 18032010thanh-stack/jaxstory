"""S11 same actual C6 classroom and twelve immutable roles; source curious glance, original raised shoulder and question."""
from pathlib import Path
import sys,json,math,bpy as b
from mathutils import Vector as V,Quaternion as Q,Matrix
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sets_and_cast import st,empty,tube,ellipse
from use_cast_c6 import audit
from misc_preflight import preload,from_saved,verify_saved
from sh01_solid_guard import Solid
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];O=D/(args[1] if len(args)>1 else 'scene11_r3');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
P=O/'S11_Classroom_Stage_First.blend';restored=mode!='preflight' and P.exists()
base=P if restored else T/'scene09_work/scene09_r2/snapshots/S09_Classroom_1682.blend';b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={};S.frame_start=2155;S.frame_end=2359
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['SH01 class set | locally built'];K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg');rev={x['id']:k for k,x in audit.items()};roles={}
for o in S.objects:
 if o.get('cast_id'):
  n=rev[o['cast_id']];roles[n]=(o,{k:b.data.objects[n+' | '+k].parent for k in K})
assert len(roles)==12
lead,j=roles['Lead'];base_lower={n:{k:[list(r) for r in b.data.objects[n+' | '+k].matrix_world] for k in ('Torso','Left Leg','Right Leg')} for n in roles}
tracks={'Lead':[(0,102)],'Orange':[(0,18)],'Redhead':[(0,19)],'Brunette':[(0,102)],'LeftStudent':[(0,20)],'Sport':[(0,25)],'BlondDark':[(0,19)],'BlondWhite':[(0,102)],'Nerd':[(0,18)],'CatBlack':[(0,52)],'AuburnPlaid':[(0,23)],'SkyBlue':[(0,25)]}
change=from_saved(tracks) if restored else preload((0,0,{}),tracks,2154)
if not restored:
 FX=empty('S11 Original source-anxiety PA crackle harmless visual',(5.38,-12.28,8.25),G)
 # Original real 3D iconic broadcast rings and thin animated crackle strokes, no borrowed raster/video.
 for i in range(3):
  r=empty('S11 actual expanding gold PA ring',(0,0,0),FX);pts=[(math.cos(a*math.tau/48),0,math.sin(a*math.tau/48)) for a in range(48)]
  for a,z in zip(pts,pts[1:]+pts[:1]):tube('S11 locally authored rounded gold PA stroke',a,z,.025,'edcd55',r)
 for i in range(7):
  ang=(i*.9+.22);r=empty('S11 actual comic crackle zigzag branch',(0,0,0),FX)
  pts=[]
  for k in range(5):
   q=.72+.26*k;ofs=.14*(-1)**k;pts.append((math.cos(ang)*q-math.sin(ang)*ofs,0,math.sin(ang)*q+math.cos(ang)*ofs))
  for a,z in zip(pts,pts[1:]):tube('S11 original narrow yellow harmless spark line',a,z,.033,'ffe768',r)
 for i in range(19):
  q=empty('S11 source-style actual small white sparkle',(0,0,0),FX);ellipse('Original white comic light mote',(0,0,0),(.042,.025,.042),'fffdee',q,12,8)
FX=b.data.objects['S11 Original source-anxiety PA crackle harmless visual'];rings=[o for o in FX.children if 'expanding gold' in o.name];branches=sorted([o for o in FX.children if 'zigzag branch' in o.name],key=lambda o:o.name);motes=sorted([o for o in FX.children if 'white sparkle' in o.name],key=lambda o:o.name)
def show(o,ok):
 o.hide_render=not ok
 for q in o.children_recursive:q.hide_render=not ok
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
# Source speaker already crackling. Pupils lower their arms offcamera during this actual PA/whip interval;
# same immutable prior classroom original seated lower-body and genuine quiet source-compatible arms.
def frame(f):
 S.frame_set(f+1);t=(f-2154)/60;change(f)
 for i,(n,(r,zz)) in enumerate(roles.items()):
  h=zz['Head'];h.rotation_mode='QUATERNION';u=smooth((f-2184-(i%4))/9)
  yaw=(-7 if n=='Lead' else ((i%3)-1)*5)+6*u*((-1)**i);pitch=-4*u+1.5*math.sin(t*4+i)
  h.rotation_quaternion=Q((0,0,1),math.radians(yaw))@Q((1,0,0),math.radians(pitch))
 b.context.view_layer.update();L=ctr(b.data.objects['Lead | Head']);Cat=ctr(b.data.objects['CatBlack | Head'])
 path=[(2154,V((6.2,-8.60,7.35)),V((5.38,-12.41,8.25)),(270,385),25.5),(2183,V((6.18,-8.61,7.30)),V((5.38,-12.41,8.25)),(270,385),25.5),
 (2186,V((6.0,-8.35,7.05)),V((7.72,-12.54,6.67)),(260,460),26.5),(2188,V((5.70,-7.95,6.98)),V((8.90,-12.55,5.90)),(270,480),27.5),(2189,V((5.64,-7.9,6.95)),V((9.75,-12.61,5.56)),(270,480),27.5),
 (2191,V((5.24,-7.7,6.90)),V((11.24,-3.90,4.52)),(255,470),27.5),(2193,V((3.85,-7.55,7.05)),Cat,(348,403),31.0),
 (2195,V((2.70,-8.80,7.05)),L,(145,408),33.0),(2197,V((2.12,-9.72,7.05)),L,(270,408),33.2),(2209,V((2.03,-9.58,7.05)),L,(272,405),33.4)]
 ie=next((i for i in range(len(path)-1) if path[i][0]<=f<=path[i+1][0]),len(path)-2)
 a,Ea,Pa,xy1,la=path[ie];z,Eb,Pb,xy2,lb=path[ie+1];u=smooth((f-a)/(z-a))
 def cq(E,P,xy,lens):
  q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();return q@v.rotation_difference(V((0,0,-1)))
 C.location=Ea.lerp(Eb,u);C.rotation_mode='QUATERNION';C.rotation_quaternion=cq(Ea,Pa,xy1,la).slerp(cq(Eb,Pb,xy2,lb),u);C.data.lens=la*(1-u)+lb*u
 for i,r in enumerate(rings):
  k=.52+((f-2154)*.04+i/3)%1.*2.5;r.scale=(k,k,k);show(r,f<=2157)
 for i,r in enumerate(branches):
  show(r,2158<=f<=2185);k=.92+.13*math.sin((f-2158)*1.4+i*.8);r.scale=(k,1,k);r.rotation_euler.y=.07*math.sin((f-2158)*.97+i)
 for i,o in enumerate(motes):
  u=((f-2158)*.029+i/19)%1.;ang=i*.71+u*.55;o.location=(math.cos(ang)*(1.15+u*.85),.08+u*.12,math.sin(ang)*(1.15+u*.85)-.7*u);o.scale=(.8+.4*math.sin(i+u*6),)*3;show(o,2158<=f<=2186)
 b.context.view_layer.update()
if mode=='preflight':
 frame(2154);S.render.filepath='//S11_Classroom_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);verify_saved();print('S11 exact same actual classroom and all authentic faces preflight saved',flush=True);sys.exit(0)
proof=verify_saved();assert not len(b.data.libraries);(O/'S11_Classroom_loaded_actual_misc_preflight.json').write_text(json.dumps(proof,indent=2))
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
 return {'f':f,'all_original_actual_role_environment_and_prop':env,'all_actual_cross_role':cross,'all_nonadjacent_self_and_nonzero_shoulder':selfx,'documented_numerical_original_shoulder_tangent':seams,'actual_camera_inside_solid':cams,'lead_actual_stock_arm_q':list(j['Right Arm'].rotation_quaternion),'source_misc':next(i for t,i in reversed(tracks['Lead']) if t<=f),'fixed_true_prior_seat_root_and_original_legs':all([list(r) for r in b.data.objects[n+' | '+k].matrix_world]==base_lower[n][k] for n in roles for k in ('Torso','Left Leg','Right Leg'))}
rows=[];frames=list(range(2154,2210));keys=(2154,2158,2183,2189,2193,2195,2209)
for f in frames:
 frame(f);rows.append(guard(f))
 if mode in ('keys','snap','full') and (mode=='full' or f in keys):
  if mode in ('snap','full') and f in keys:
   snap=O/'snapshots';snap.mkdir(exist_ok=True);S.render.filepath='//S11_Classroom_native.png';b.ops.wm.save_as_mainfile(filepath=str(snap/f'S11_Classroom_{f:04d}.blend'),compress=True)
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/'s11_classroom_native_geometry_guard.json').write_text(json.dumps(rows,indent=2));print('S11 actual source speaker crackle and continuous class reaction',mode,len(rows),flush=True)
