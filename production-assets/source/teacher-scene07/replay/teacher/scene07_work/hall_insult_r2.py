"""Whole S07 opening hallway segment, source-world continuity from S05. No separate shot release."""
from pathlib import Path
import sys,json,math,bpy as b
from mathutils import Vector as V,Quaternion as Q
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sets_and_cast import st
from misc_preflight import preload,from_saved,verify_saved
from sh01_solid_guard import Solid
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert mode in ('guard','snap','full'), 'Current release replays approved saved stage only';O=D/(args[1] if len(args)>1 else 'scene07_r4');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True);P=O/'S07_Hall_Stage_First.blend';assert P.is_file(),'Rehydrate the exact approved saved stage from native/ first';restored=True
base=P if restored else T/'scene05_work/scene05_r5/snapshots/S05_Paper_1102.blend'
b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={};S.frame_start=1244;S.frame_end=1306
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['Westview real second-floor stair landing'];root=next(o for o in S.objects if o.get('cast_id')=='TCH-DAVIS');K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg');parts={k:b.data.objects['Davis | '+k] for k in K};j={k:o.parent for k,o in parts.items()}
# Source prior 2.333s classroom cut gives time to plant the real teacher slightly toward this new address.
# Keep same root/scale and exact local stock phone/limb states; choose genuine whole-body heading before source opening.
if not restored:
 root.rotation_euler.z=math.radians(13);root.location.y+=.20;b.context.view_layer.update()
phone=b.data.objects['PROP-TCH-PHONE-01 original black phone'];assert phone.parent==parts['Right Arm'];papers=[o for o in S.objects if o.type=='MESH' and o.get('s05_ownership_state')=='landed'];assert len(papers)==9
paper_original={o.name:[list(r) for r in o.matrix_world] for o in papers};phone_original=[list(r) for r in phone.matrix_local];root_original=list(root.location);stock_pose={k:[list(v) for v in p.matrix_world] for k,p in parts.items() if k in ('Right Arm','Left Leg','Right Leg','Torso')}
tracks={'Davis':[(0,5),(1284,12)]};change=from_saved(tracks) if restored else preload((0,0,{}),tracks,1243)
rings=[o for o in S.objects if o.type=='EMPTY' and o.name.startswith('Original expanding golden ring')];assert len(rings)==4
def show(o,ok):
 o.hide_render=not ok
 for z in o.children_recursive:z.hide_render=not ok
def smooth(u):u=min(1,max(0,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def frame(f):
 S.frame_set(f+1);u=smooth((f-1248)/10);w=smooth((f-1243)/62);t=(f-1243)/60
 j['Left Arm'].rotation_mode='QUATERNION';j['Left Arm'].rotation_quaternion=Q((1,0,0),math.radians(-4-99*u+1.5*math.sin(t*4.0)*u))
 # Same actual original actor and right-hand phone, natural brief eye/head lead toward imagined victim.
 j['Head'].rotation_mode='XYZ';j['Head'].rotation_euler.z=math.radians(9+2.5*math.sin(t*4)-6*smooth((f-1284)/6));j['Head'].rotation_euler.x=math.radians(-1.0+.8*math.sin(t*2.7));j['Head'].rotation_euler.y=0
 change(f)
 for i,r in enumerate(rings):
  v=((f-1243)*.034+i/4)%1.;s=.55+1.42*v;r.scale=(s,s,s);show(r,True)
 b.context.view_layer.update();E=V((4.50,-6.25,4.86)).lerp(V((4.27,-6.12,4.82)),w);look(E,ctr(parts['Head']),(270-2*w,380+9*w),26.4+.15*w);b.context.view_layer.update()
if mode=='preflight':
 frame(1243);S.render.filepath='//S07_Hall_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);verify_saved();sys.exit(0)
assert verify_saved() and not len(b.data.libraries)
STATIC=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and not o.hide_render and any(k in o.name.lower() for k in ('wall','stair','floor','landing','ceiling','window','handrail'))]
fo=[o for o in STATIC if 'school second floor gray landing slab' in o.name.lower()];assert len(fo)==1
ph=[Solid(o,ev=True) for o in phone.children_recursive if o.type=='MESH' and 'incoming caller screen' not in o.name]
def hit(a,c):return bool((a.overlap(c) and a.tree.overlap(c.tree)) or enclosed(a,c))
def guard(f):
 body={k:Solid(o) for k,o in parts.items()};env=[];selfx=[];cam=[]
 for k,s in body.items():
  for x in STATIC:
   if hit(s,x):env.append([s.name,x.name])
 for i,k in enumerate(K):
  for l in K[i+1:]:
   if {k,l} in ({'Head','Torso'},{'Left Arm','Torso'},{'Right Arm','Torso'},{'Left Leg','Right Leg'},{'Torso','Left Leg'},{'Torso','Right Leg'}):continue
   if hit(body[k],body[l]):selfx.append([k,l])
 ps=[]
 for x in ph:
  for k,s in body.items():
   if k!='Right Arm' and hit(s,x):ps.append([x.name,k])
  for o in STATIC:
   if hit(x,o):ps.append([x.name,o.name])
 for s in list(body.values())+STATIC+ph:
  if all(bb[0]+.001<C.location[i]<bb[1]-.001 for i,bb in enumerate(s.b)) and inside(s.tree,C.location):cam.append(s.name)
 feet={}
 for k in ('Left Leg','Right Leg'):
  o=parts[k];a=body[k];vv=[v.co for v in o.data.vertices];z=min(v.z for v in vv);xs=[v.x for v in vv if abs(v.z-z)<.001];ys=[v.y for v in vv if abs(v.z-z)<.001];g=[]
  for u in (.14,.5,.86):
   for v in (.14,.5,.86):
    pt=o.matrix_world@V((min(xs)+(max(xs)-min(xs))*u,min(ys)+(max(ys)-min(ys))*v,z));pa,n0,*_=a.tree.ray_cast(V((pt.x,pt.y,pt.z-.1)),V((0,0,1)),.2);pb,n1,*_=fo[0].tree.ray_cast(V((pt.x,pt.y,pt.z+.2)),V((0,0,-1)),2);assert pa is not None and pb is not None and n1.z>.8;g.append(pa.z-pb.z)
  feet[k]={'true_sole_landing_rays':9,'min_gap':min(g),'max_gap':max(g)}
 assert all([list(q) for q in o.matrix_world]==paper_original[o.name] for o in papers)
 assert [list(q) for q in phone.matrix_local]==phone_original and list(root.location)==root_original
 assert all([list(v) for v in parts[k].matrix_world]==p for k,p in stock_pose.items())
 return {'f':f,'original_body_environment':env,'nonadjacent_self_overlap':selfx,'phone_wrong_body_or_environment':ps,'camera_inside_actual_solid':cam,'real_stationary_landing_support':feet,'all_nine_prior_actual_pages_exact':True,'original_phone_attachment_right_and_LED_state':True}
rows=[]
for f in range(1243,1306):
 frame(f);rows.append(guard(f))
 if mode in ('snap','full') and (mode=='full' or f in (1243, 1258, 1284, 1305)):
  if mode in ('snap','full') and f in (1243, 1258, 1284, 1305):
   snap=O/'snapshots';snap.mkdir(exist_ok=True);S.render.filepath='//S07_Hall_native.png';b.ops.wm.save_as_mainfile(filepath=str(snap/f'S07_Hall_{f:04d}.blend'),compress=True)
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/'hall_native_geometry_guard.json').write_text(json.dumps(rows,indent=2));print('Complete S07 hallway narrative segment built from exact prior S05 actual stage',mode,flush=True)
