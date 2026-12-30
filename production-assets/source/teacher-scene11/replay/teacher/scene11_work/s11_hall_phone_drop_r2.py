"""S11 genuine source pale complexion, official Misc, original R6, fixed prior stage and props."""
from pathlib import Path
import sys,json,math,hashlib,bpy as b,numpy as np
from mathutils import Vector as V,Quaternion as Q,Matrix
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sets_and_cast import st,empty,simple_mesh,ellipse
from misc_preflight import preload,from_saved,verify_saved
from sh01_solid_guard import Solid
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];O=D/(args[1] if len(args)>1 else 'scene11_r3');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True);P=O/'S11_Pale_Hall_Stage_First.blend';restored=mode!='preflight' and P.exists()
base=P if restored else T/'scene10_work/scene10_r3/snapshots/S10_Hall_2153.blend';b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={};S.frame_start=2155;S.frame_end=2359
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['Westview real second-floor stair landing'];root=next(o for o in S.objects if o.get('cast_id')=='TCH-DAVIS');K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg');parts={k:b.data.objects['Davis | '+k] for k in K};j={k:o.parent for k,o in parts.items()}
head=parts['Head'];arm=parts['Left Arm'];right=parts['Right Arm'];phone=b.data.objects['PROP-TCH-PHONE-01 original black phone'];assert phone.parent==right
pack=b.data.objects['Personal mic LED stays ON'];led=b.data.objects['Wearable live light'];assert led.parent==pack;original_led_color=list(led.active_material.diffuse_color)
papers=[o for o in S.objects if o.get('s05_ownership_state')=='landed'];assert len(papers)==9;paper_original={o.name:[list(r) for r in o.matrix_world] for o in papers};phone_original=[list(r) for r in phone.matrix_basis];root_original=[list(r) for r in root.matrix_world]
stock_constant={k:[list(v) for v in p.matrix_world] for k,p in parts.items() if k in ('Left Leg','Right Leg','Torso')}
rings=[o for o in S.objects if o.type=='EMPTY' and o.name.startswith('Original expanding golden ring')];assert len(rings)==4
tracks={'Davis':[(0,28),(2306,75),(2311,87)]}
headmat=head.active_material;headnode=headmat.node_tree.nodes.active
armmat=arm.active_material;assert armmat==right.active_material;armnode=armmat.node_tree.nodes.active
armmap=json.loads(S['teacher_pallor_source_arm_map']);facemap=json.loads(S['teacher_pallor_genuine_face_map']);skin=np.array(json.loads(S['teacher_pallor_target_skin_linear']),dtype=np.float32)
assert int(S['teacher_current_pallor_step'])==16 and armnode.image.name==armmap['16']
def prepare_faces():
 rawpath=next((T/'face').rglob('Misc'));table={}
 for _,fid in tracks['Davis']:
  key=f'{fid}:16'
  if key not in facemap:
   raw=b.data.images.load(str(rawpath/f'texture.{fid:04d}.png'),check_existing=False);raw.scale(384,384);a=np.empty(384*384*4,dtype=np.float32);raw.pixels.foreach_get(a);a=a.reshape((-1,4));b.data.images.remove(raw);alpha=a[:,3:4];rgba=a.copy();rgba[:,:3]=rgba[:,:3]*alpha+skin*(1-alpha);rgba[:,3]=1
   im=b.data.images.new(f'Davis C6 Project Misc {fid} explicit source complexion 16',384,384,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.update();im.use_fake_user=True;im.pack();facemap[key]=im.name
  table[str(fid)]=facemap[key]
 S['teacher_pallor_genuine_face_map']=json.dumps(facemap)
 S['teacher_required_misc_map']=json.dumps({'Davis':table});S['teacher_required_misc_tracks']=json.dumps(tracks)
 headnode.image=b.data.images[table['28']];S['teacher_required_misc_active']=json.dumps({'Davis':{'misc_id':28,'image_name':headnode.image.name}})
if not restored:prepare_faces()
change=from_saved(tracks)
def face_frame(f):
 fid=next(i for t,i in reversed(tracks['Davis']) if t<=f);change(f);assert headnode.image.name==facemap[f'{fid}:16'];S['teacher_current_pallor_misc']=fid
 assert armnode.image.name==armmap['16'] and int(S['teacher_current_pallor_step'])==16
 return fid,16
sweat=b.data.objects['Original source-anxiety genuine head attached sweat VFX'];drop=sorted(sweat.children,key=lambda x:x.name)
# The previous same nine actual landed and graded sheets persist untouched. One unique phone prop physically releases.
grades={o.parent.name:o for o in S.objects if o.name=='S05 first landed paper grade A reveal' or o.name.startswith('S10 actual red grade on ')}
assert len(grades)==9 and all(not q.hide_render for q in grades.values())
trajectory=json.loads((D/'s11_actual_phone_release_solution_nearer.json').read_text());q0=Q(trajectory['original_right_hold_q']);release_pitch=trajectory['source_original_stock_release_pitch'];releaseF=trajectory['source_native_release'];landF=trajectory['source_native_stable_land'];basis=Matrix(trajectory['original_matrix_basis']);inv=Matrix(trajectory['original_parent_inverse']);M0=Matrix(trajectory['exact_release_world_matrix']);p0,r0,sc=M0.decompose();target=V(trajectory['land_world_position']);r1=Q(trajectory['land_world_rotation']);capdir=V(trajectory['actual_original_hand_cap_outward_release_direction']);exp=trajectory['gravity_timing_linear_term'];bump=trajectory['source_cap_outward_clearance_pulse_amplitude']
assert phone['prop_id']==trajectory['same_phone_prop_id'];chassis=b.data.objects['Phone black rounded chassis'];floor=b.data.objects['School second floor gray landing slab']
def compose(p,q):return Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Diagonal((*sc,1.))
def phone_pose(f):
 if f<=releaseF:
  phone.parent=right;phone.matrix_parent_inverse=inv;phone.matrix_basis=basis;phone['s11_phone_owner']='held';b.context.view_layer.update()
  if f==releaseF:
   assert max(abs(x-y) for a,z in zip(phone.matrix_world,M0) for x,y in zip(a,z))<3e-6
 else:
  phone.parent=None;phone.matrix_parent_inverse=Matrix.Identity(4);u=max(0,min(1,(f-releaseF)/(landF-releaseF)))
  if f>=landF:p=target;q=r1;phone['s11_phone_owner']='landed'
  else:
   p=V((p0.x+(target.x-p0.x)*u**.75,p0.y+(target.y-p0.y)*u,p0.z+(target.z-p0.z)*(exp*u+(1-exp)*u*u)))+capdir*bump*math.sin(math.pi*u)**.85
   rot=max(0,min(1,(u-.09)/.91));q=Q((0,0,1),math.radians(25*math.sin(math.pi*rot)))@r0.slerp(r1,rot);phone['s11_phone_owner']='released'
  phone.matrix_world=compose(p,q);b.context.view_layer.update()
def show(o,ok):
 o.hide_render=not ok
 for z in o.children_recursive:z.hide_render=not ok
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def frame(f):
 S.frame_set(f+1);t=(f-2285)/60
 j['Left Arm'].rotation_mode='QUATERNION';j['Left Arm'].rotation_quaternion=Q((1,0,0),math.radians(-4))
 j['Head'].rotation_mode='QUATERNION';j['Head'].rotation_quaternion=Q((0,0,1),math.radians(2*math.sin(t*3.1)))@Q((1,0,0),math.radians(1.2*math.sin(t*4.1)))
 j['Right Arm'].rotation_mode='QUATERNION'
 if f<=releaseF:j['Right Arm'].rotation_quaternion=q0.slerp(Q((1,0,0),math.radians(release_pitch)),smooth((f-2308)/5))
 else:j['Right Arm'].rotation_quaternion=Q((1,0,0),math.radians(release_pitch+(-8-release_pitch)*max(0,min(1,(f-releaseF)/10))**.72))
 b.context.view_layer.update();phone_pose(f);fid,pale=face_frame(f)
 for i,r in enumerate(rings):
  u=((f-1518)*.033+i/4)%1.;k=.55+1.42*u;r.scale=(k,k,k);show(r,True)
 show(sweat,True)
 for i,o in enumerate(drop):
  loc=V(o['original_anchor_local']);loc.z-=.012*((f-1642+i*3)%21)/21;o.location=loc;o.scale=(o['source_base_scale']*(1+.05*math.sin(t*4+i)),)*3
 assert all(not q.hide_render for q in grades.values())
 b.context.view_layer.update();h=ctr(head);u=smooth((f-2308)/9)
 E=V((1.20,-8.1,4.92)).lerp(V((1.70,-8.60,4.90)),u);look(E,h,(266-28*u,300-6*u),29.4-1.6*u)
 b.context.view_layer.update();return fid,pale
if mode=='preflight':
 frame(2285);S.render.filepath='//S11_Hall_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);verify_saved();print('S11 exact pale stage + all required genuine face states saved',flush=True);sys.exit(0)
proof=verify_saved();assert not len(b.data.libraries)
for key,n in facemap.items():
 q=b.data.images[n];assert q.packed_file and q.use_fake_user and len(q.pixels)>64 and q.has_data
(O/'S11_Hall_loaded_actual_misc_preflight.json').write_text(json.dumps(proof,indent=2))
STATIC=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and not o.hide_render and any(k in o.name.lower() for k in ('wall','stair','floor','landing','ceiling','window','handrail'))];fo=[o for o in STATIC if 'school second floor gray landing slab' in o.name.lower()];assert len(fo)==1
page_solids=[Solid(o,ev=True) for o in papers];landed_phone_world=None
def hit(a,c):return bool((a.overlap(c) and a.tree.overlap(c.tree)) or enclosed(a,c))
feet0={}
def guard(f,fid,pale):
 body={k:Solid(o) for k,o in parts.items()};env=[];selfx=[];cam=[];badphone=[];badmic=[];ph=[Solid(o,ev=True) for o in phone.children_recursive if o.type=='MESH' and 'incoming caller screen' not in o.name]
 for k,s in body.items():
  for x in STATIC:
   if hit(s,x):env.append([s.name,x.name])
 for i,k in enumerate(K):
  for l in K[i+1:]:
   if {k,l} in ({'Head','Torso'},{'Left Arm','Torso'},{'Right Arm','Torso'},{'Left Leg','Right Leg'},{'Torso','Left Leg'},{'Torso','Right Leg'}):continue
   if hit(body[k],body[l]):selfx.append([k,l])
 for x in ph:
  for k,s in body.items():
   if (k!='Right Arm' or f>releaseF) and hit(s,x):badphone.append([x.name,k])
  for o in STATIC+page_solids:
   if hit(x,o):badphone.append([x.name,o.name])
 packs=[Solid(o,ev=True) for o in pack.children_recursive if o.type=='MESH' and not o.hide_render]
 for x in packs:
  for k,s in body.items():
   if k!='Torso' and hit(s,x):badmic.append([x.name,k])
 for s in list(body.values())+STATIC+ph+packs:
  if all(bb[0]+.001<C.location[i]<bb[1]-.001 for i,bb in enumerate(s.b)) and inside(s.tree,C.location):cam.append(s.name)
 feet={}
 for k in ('Left Leg','Right Leg'):
  o=parts[k];a=body[k];vv=[v.co for v in o.data.vertices];z=min(v.z for v in vv);xs=[v.x for v in vv if abs(v.z-z)<.001];ys=[v.y for v in vv if abs(v.z-z)<.001];g=[];pts=[]
  for u in (.14,.5,.86):
   for v in (.14,.5,.86):
    pt=o.matrix_world@V((min(xs)+(max(xs)-min(xs))*u,min(ys)+(max(ys)-min(ys))*v,z));pa,n0,*_=a.tree.ray_cast(V((pt.x,pt.y,pt.z-.1)),V((0,0,1)),.2);pb,n1,*_=fo[0].tree.ray_cast(V((pt.x,pt.y,pt.z+.2)),V((0,0,-1)),2);assert pa is not None and pb is not None;g.append(pa.z-pb.z);pts.append(pa)
  cen=sum(pts,V())/len(pts);feet0.setdefault(k,cen);feet[k]={'true_sole_landing_rays':9,'min_gap':min(g),'max_gap':max(g),'actual_world_sole_drift':(cen-feet0[k]).length}
 assert all([list(q) for q in o.matrix_world]==paper_original[o.name] for o in papers) and [list(r) for r in root.matrix_world]==root_original
 if f<=releaseF:assert phone.parent==right and [list(r) for r in phone.matrix_basis]==phone_original
 else:assert phone.parent is None
 if f>=landF:assert max(abs(x-y) for a,z in zip(phone.matrix_world,compose(target,r1)) for x,y in zip(a,z))<2e-6
 assert all([list(v) for v in parts[k].matrix_world]==p for k,p in stock_constant.items())
 assert list(led.active_material.diffuse_color)==original_led_color and led.parent==pack
 return {'f':f,'actual_stock_body_environment':env,'nonadjacent_original_stock':selfx,'phone_wrong_stock_or_environment':badphone,'wearable_wrong_stock':badmic,'camera_inside_actual_solid':cam,'true_landing_support':feet,'source_misc':fid,'source_material_pallor_step':pale,'genuine_active_misc':headnode.image.name,'source_arm_skin_only_atlas':armnode.image.name,'actual_red_LED_material':list(led.active_material.diffuse_color),'same_nine_prior_landed_pages':True,'same_original_unique_phone_id':phone['prop_id'],'actual_phone_owner':phone['s11_phone_owner'],'actual_phone_parent':phone.parent.name if phone.parent else None,'actual_phone_world_matrix':[list(r) for r in phone.matrix_world],'source_sweat_effect_visible':not sweat.hide_render}
rows=[];frames=list(range(2285,2346));keyframes=(2285,2306,2313,2314,2318,2324,2345)
for f in frames:
 fid,pale=frame(f);g=guard(f,fid,pale);g['all_original_nine_page_grades']={n:not ob.hide_render for n,ob in grades.items()};g['all_original_nine_grade_parents']=all(ob.parent.name==n for n,ob in grades.items());rows.append(g)
 if mode in ('keys','snap','full') and (mode=='full' or f in keyframes):
  if mode in ('snap','full') and f in keyframes:
   snap=O/'snapshots';snap.mkdir(exist_ok=True);S.render.filepath='//S11_Hall_native.png';b.ops.wm.save_as_mainfile(filepath=str(snap/f'S11_Hall_{f:04d}.blend'),compress=True)
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/'s11_hall_native_geometry_phone_release_guard.json').write_text(json.dumps(rows,indent=2));print('S11 actual pale teacher original phone release',mode,len(rows),flush=True)
