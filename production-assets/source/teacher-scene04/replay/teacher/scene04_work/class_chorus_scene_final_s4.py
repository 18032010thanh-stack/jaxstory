"""S04 classmates repeat the nickname, F743–780. Exact same R7 classroom and 12 approved roles."""
from pathlib import Path
import sys,json,math,bpy as b
from mathutils import Vector as V,Quaternion as Q
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
import sets_and_cast as kit
from sets_and_cast import st
from use_cast_c6 import authentic_faces,audit,reg
from sh01_solid_guard import Solid,Guard
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0] if args else 'keys';O=D/(args[1] if len(args)>1 else 'scene04_r3');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
base=T/'scene03_work/scene03_r7/snapshots/S03_Classroom_0577.blend';b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={}
S.frame_start=744;S.frame_end=781
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['SH01 class set | locally built'];roles={};rev={v['id']:k for k,v in audit.items()}
for r in (o for o in S.objects if o.get('cast_id')):
 n=rev[r['cast_id']];j={k:b.data.objects[n+' | '+k].parent for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')};roles[n]=(r,j)
assert len(roles)==12
# Remove only prior decorative singing cue, same actual geometry and furniture remain.
old=b.data.objects.get('Original 3D PA floating eye-catching notes')
if old:
 for ob in tuple(old.children_recursive):b.data.objects.remove(ob,do_unlink=True)
 b.data.objects.remove(old,do_unlink=True)
tracks={n:[(0,27)] for n in roles};change=authentic_faces((0,0,{}),tracks)
base_arm={n:{k:j[k].rotation_euler.copy() for k in ('Left Arm','Right Arm')} for n,(r,j) in roles.items()}
base_head={n:j['Head'].rotation_euler.copy() for n,(r,j) in roles.items()}
# Shared yell but staggered listener onset and distinct gesture. Exact source role, seat position and untouched leg/torso.
# Each raised shoulder uses native original X motion, no reshaping body or wrist replacement.
# Source returns to the class after more than 2 seconds offscreen. Several pupils are already
# beginning their lift on entry; interpolate their actual original shoulder clearance paths
# upward, never snap a hand through a desk. Individual onset and gestures differ.
elevated=json.loads((D/'chorus_safe_paths_elevated.json').read_text())
graph=json.loads((D/'chorus_safe_paths_graph.json').read_text())
timing={'Lead':{'Right Arm':(747,757)},'Orange':{'Right Arm':(751,764)},'Redhead':{'Right Arm':(755,770)},'Brunette':{'Left Arm':(751,769)},'LeftStudent':{'Right Arm':(754,768)}}
pathmap={}
for role,arms in timing.items():
 for arm,t in arms.items():
  src=graph if role=='Brunette' else elevated
  pathmap[(role,arm)]=[Q(q) for q in src[role][arm]['q_path']]
def travel(ps,u):
 if len(ps)==1:return ps[0]
 lengths=[a.rotation_difference(z).angle for a,z in zip(ps,ps[1:])];total=sum(lengths);d=u*total
 for i,dist in enumerate(lengths):
  if d<=dist:return ps[i].slerp(ps[i+1],d/max(dist,1e-8))
  d-=dist
 return ps[-1]
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def frame(f):
 S.frame_set(f+1);change(f)
 for i,(n,(r,j)) in enumerate(roles.items()):
  for arm in ('Left Arm','Right Arm'):
   q=base_arm[n][arm].copy()
   if (n,arm) in pathmap:
    a,z=timing[n][arm];u=smooth((f-a)/(z-a));j[arm].rotation_mode='QUATERNION';j[arm].rotation_quaternion=travel(pathmap[(n,arm)],u)
   else:
    # Distinct quiet listeners gesture only within safe short stock hinge range.
    j[arm].rotation_mode='XYZ';j[arm].rotation_euler=q
  q=base_head[n].copy();s=smooth((f-743-(i%4))/11)
  q.z+=math.radians((-1)**i*(3+i%5)*s+(-17 if n=='Lead' else 0));q.x+=math.radians(-2.5*s);q.y+=math.radians((-1)**i*2.5*math.sin((f-743)*.14)*s);j['Head'].rotation_euler=q
 b.context.view_layer.update()
 u=smooth((f-743)/6);v=smooth((f-749)/31);E=V((3.6,-10.1,7.9)).lerp(V((2.68,-9.18,7.45)),u)+V((-.17,-.02,-.14))*v
 look(E,ctr(b.data.objects['Lead | Head']),(293,386+5*v),33.8+.35*v)
 b.context.view_layer.update()
Gd=Guard(roles,G,{}) if mode=='guard' else None
extra_props=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and any(k in o.name.lower() for k in ('book hard cover','book page block','notebook','pencil','worksheet paper'))] if mode=='guard' else []
def guard(f):
 Gd.frame(f);by={n:[Solid(o) for o in ps] for n,ps in Gd.parts.items()};keys=list(by);selfx=[];props=[];inside_geom=[];tangent=[]
 for n,(root,j) in roles.items():
  parts={k:Solid(b.data.objects[n+' | '+k]) for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
  for a,k in [('Left Arm','Torso'),('Left Arm','Head'),('Right Arm','Torso'),('Right Arm','Head'),('Left Arm','Right Arm')]:
   aa,cc=parts[a],parts[k]
   if aa.overlap(cc) and aa.tree.overlap(cc.tree):
    na=aa.depth(cc);nb=cc.depth(aa)
    depth=max(na[1],nb[1]);count=na[2]+nb[2]
    if k=='Torso' and depth<=5e-5 and count<=1:tangent.append([n,a,k,depth,count])
    else:selfx.append([n,a,k,na,nb])
   elif enclosed(aa,cc):selfx.append([n,a,k,'containment'])
  for a in ('Left Arm','Right Arm','Head'):
   aa=parts[a]
   for q in extra_props:
    if aa.overlap(q) and aa.tree.overlap(q.tree):props.append([aa.name,q.name])
    elif enclosed(aa,q):props.append([aa.name,q.name,'containment'])
 for i,n in enumerate(keys):
  for k in keys[i+1:]:
   for a in by[n]:
    for q in by[k]:
     if enclosed(a,q):inside_geom.append([a.name,q.name])
 cam=[]
 for q,_ in Gd.static:
  if 'ceiling soffit' not in q.name.lower() and all(v[0]+.001<C.location[i]<v[1]-.001 for i,v in enumerate(q.b)) and inside(q.tree,C.location):cam.append(q.name)
 return {'f':f,'actual_own_body_arm_intersections':selfx,'documented_original_stock_joint_numeric_tangencies':tangent,'actual_book_paper_intersections':props,'actual_cross_containment':inside_geom,'camera_inside_actual_solid':cam,'actual_ceiling_clearance':7.74+(7.35-C.location.y)*.1824-C.location.z}
frames=range(743,781) if mode in ('full','guard') else [743,748,751,757,766,780] if mode!='snap' else [743,757,780]
rec=[];gg=[]
for f in frames:
 frame(f);rec.append({'f':f,'source_pts':f/60,'camera':list(C.location),'lens':C.data.lens})
 if mode=='guard':gg.append(guard(f))
 elif mode=='snap':
  for im in b.data.images:
   if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
    try:im.pack()
    except RuntimeError:pass
  dst=O/'snapshots';dst.mkdir(exist_ok=True);S.render.filepath='//S04_class_native.png';b.ops.wm.save_as_mainfile(filepath=str(dst/f'S04_Chorus_{f:04d}.blend'),compress=True)
 else:
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/f'chorus_{mode}_poses.json').write_text(json.dumps(rec,indent=2))
if mode=='guard':Gd.save(O/'chorus_guard.json');(O/'chorus_extra_guard.json').write_text(json.dumps(gg,indent=2))
print('S04 chorus scene end',mode,len(list(frames)),flush=True)
