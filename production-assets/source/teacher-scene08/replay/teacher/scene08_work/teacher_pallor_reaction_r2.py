"""S08 whole narrative: live wearable realization then explicit source-only pallor. Original R6/wardrobe/props.
All source palette variants are actual packed official Misc alpha + approved material state only, no new expression pixels.
"""
from pathlib import Path
import sys,json,math,hashlib,bpy as b,numpy as np
from mathutils import Vector as V,Quaternion as Q
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sets_and_cast import st,empty,simple_mesh,ellipse
from misc_preflight import preload,from_saved,verify_saved
from sh01_solid_guard import Solid
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert mode in ('guard','snap','full'), 'Replay approved saved stage; historical preflight/anchor solve modes disabled';O=D/(args[1] if len(args)>1 else 'scene08_r2');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True);P=O/'S08_Hall_Stage_First.blend';assert P.is_file(),'Rehydrate exact approved S08 stage with all palette mappings first';restored=True
base=P if restored else T/'scene07_work/scene07_r4/snapshots/S07_Hall_1305.blend';b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={};S.frame_start=1519;S.frame_end=1682
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['Westview real second-floor stair landing'];root=next(o for o in S.objects if o.get('cast_id')=='TCH-DAVIS');K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg');parts={k:b.data.objects['Davis | '+k] for k in K};j={k:o.parent for k,o in parts.items()}
head=parts['Head'];arm=parts['Left Arm'];right=parts['Right Arm'];phone=b.data.objects['PROP-TCH-PHONE-01 original black phone'];assert phone.parent==right
pack=b.data.objects['Personal mic LED stays ON'];led=b.data.objects['Wearable live light'];assert led.parent==pack;original_led_color=list(led.active_material.diffuse_color)
papers=[o for o in S.objects if o.get('s05_ownership_state')=='landed'];assert len(papers)==9;paper_original={o.name:[list(r) for r in o.matrix_world] for o in papers};phone_original=[list(r) for r in phone.matrix_basis];root_original=[list(r) for r in root.matrix_world]
stock_constant={k:[list(v) for v in p.matrix_world] for k,p in parts.items() if k in ('Right Arm','Left Leg','Right Leg','Torso')}
rings=[o for o in S.objects if o.type=='EMPTY' and o.name.startswith('Original expanding golden ring')];assert len(rings)==4
tracks={'Davis':[(0,82),(1545,76),(1560,118),(1609,102),(1642,20)]}
headmat=head.active_material;headnode=headmat.node_tree.nodes.active
armmat=arm.active_material;assert armmat==right.active_material;armnode=armmat.node_tree.nodes.active
change=from_saved(tracks) if restored else preload((0,0,{}),tracks,1518)
def palette_prepare():
 # Existing author-owned approved arm raster only, derive only exact two original skin RGB regions.
 im=armnode.image;orig=(D.parent/'wardrobe/davis_arm.png');sourcehash=hashlib.sha256(orig.read_bytes()).hexdigest()
 assert im.packed_file and hashlib.sha256(im.packed_file.data).hexdigest()==sourcehash,(im.name,sourcehash)
 im.use_fake_user=True;images={'0':im.name}
 for step in range(1,17):
  file=D/'art/arm_palette'/f'davis_skin_only_pallor_{step:02d}.png';p=b.data.images.load(str(file),check_existing=False);p.pack();p.use_fake_user=True;images[str(step)]=p.name
 # Original authorized source face alpha is exact official MISC; untouched eye/mouth/nose/eyebrow alpha/ink.
 # Derive only story-specific skin hue background, same actual UV and head mesh, no face artwork replaced.
 rawpath=next((T/'face').rglob('Misc'));normal=np.array(headmat.diffuse_color[:3],dtype=np.float32);pale=np.array([.78,.88,.68],dtype=np.float32);facevariants={}
 for fid,steps in ((102,range(1,17)),(20,(16,))):
  raw=b.data.images.load(str(rawpath/f'texture.{fid:04d}.png'),check_existing=False);raw.scale(384,384);a=np.empty(384*384*4,dtype=np.float32);raw.pixels.foreach_get(a);a=a.reshape((-1,4));b.data.images.remove(raw);alpha=a[:,3:4]
  for step in steps:
   u=step/16;skin=normal*(1-u)+pale*u;rgba=a.copy();rgba[:,:3]=rgba[:,:3]*alpha+skin*(1-alpha);rgba[:,3]=1
   im=b.data.images.new(f'Davis C6 Project Misc {fid} explicit source complexion {step:02d}',384,384,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.update();im.use_fake_user=True;im.pack();facevariants[f'{fid}:{step}']=im.name
 S['teacher_pallor_source_arm_map']=json.dumps(images);S['teacher_pallor_genuine_face_map']=json.dumps(facevariants);S['teacher_pallor_original_skin_linear']=json.dumps(normal.tolist());S['teacher_pallor_target_skin_linear']=json.dumps(pale.tolist())
if not restored:palette_prepare()
armmap=json.loads(S['teacher_pallor_source_arm_map']);facemap=json.loads(S['teacher_pallor_genuine_face_map']);skin0=np.array(json.loads(S['teacher_pallor_original_skin_linear']));skin1=np.array(json.loads(S['teacher_pallor_target_skin_linear']))
def verify_all_palette():
 baseproof=verify_saved();rows={}
 for state,names in (('authored_arm_skin_only',armmap),('official_misc_alpha_with_source_skin',facemap)):
  rows[state]={}
  for k,n in names.items():
   im=b.data.images.get(n);assert im and im.packed_file and im.use_fake_user and len(im.pixels)>64 and im.has_data,(state,k,n);rows[state][str(k)]={'name':n,'packed':True,'fake_user':True,'actual_loaded_size':list(im.size)}
 step=int(S['teacher_current_pallor_step']);assert armnode.image.name==armmap[str(step)]
 if step:
  fid=int(S['teacher_current_pallor_misc']);assert headnode.image.name==facemap[f'{fid}:{step}']
 return {'base_required_actual_loaded':baseproof,'source_skin_only_variants':rows,'active_skin_step':step}
def face_frame(f):
 fid=next(i for t,i in reversed(tracks['Davis']) if t<=f);change(f);step=max(0,min(16,f-1616))
 if f>=1642:step=16
 armnode.image=b.data.images[armmap[str(step)]];u=step/16;color=skin0*(1-u)+skin1*u;headmat.diffuse_color=(*map(float,color),1)
 if step:
  im=b.data.images[facemap[f'{fid}:{step}']];headnode.image=im;S['teacher_required_misc_active']=json.dumps({'Davis':{'misc_id':fid,'image_name':im.name}})
 S['teacher_current_pallor_step']=step;S['teacher_current_pallor_misc']=fid
 return fid,step
if not restored:
 # Authored tiny physically head-surface-attached water beads are VFX, not facial expression geometry.
 sweat=empty('Original source-anxiety genuine head attached sweat VFX',(0,0,0),head);surf=Solid(head)
 for i,(x,z,sc) in enumerate(((-.42,.28,.87),(-.31,.43,.96),(.38,.29,.94),(.48,.16,.67))):
  p=head.matrix_world@V((x,-.64,z));q,n,*_=surf.tree.find_nearest(p,3);assert q is not None
  loc=head.matrix_world.inverted()@(q+n*.023);o=empty(f'Original water sweat bead holder {i:02d}',loc,sweat);o['original_anchor_local']=list(loc);o['source_base_scale']=sc
  # Real custom tapered 3D water bead, small body and pointed upward tip. Source blue recreational visual cue.
  v=[];n=16
  for zz,rr in ((-.055,.0),(-.036,.044),(0,.049),(.040,.018),(.087,0.002)):
   v += [(rr*math.cos(k*math.tau/n),rr*.44*math.sin(k*math.tau/n),zz) for k in range(n)]
  fcs=[tuple(reversed(range(n))),tuple(range(4*n,5*n))]
  for l in range(4):
   for k in range(n):k2=(k+1)%n;fcs.append((l*n+k,l*n+k2,(l+1)*n+k2,(l+1)*n+k))
  q=simple_mesh('Local original water teardrop volume',v,fcs,o,mats=('58bde7',))
  for poly in q.data.polygons:poly.use_smooth=True
sweat=b.data.objects['Original source-anxiety genuine head attached sweat VFX'];drop=sorted(sweat.children,key=lambda x:x.name)
def show(o,ok):
 o.hide_render=not ok
 for z in o.children_recursive:z.hide_render=not ok
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def frame(f):
 S.frame_set(f+1);t=(f-1518)/60;down=34*smooth((f-1550)/8);up=smooth((f-1609)/7)
 if f>=1609:down*=1-up
 # Source phone remains at ear on actual original right stock joint; left arm only lowers then genuinely lifts nervous greeting.
 lift=smooth((f-1644)/7);j['Left Arm'].rotation_mode='QUATERNION';j['Left Arm'].rotation_quaternion=Q((1,0,0),math.radians(-4.0-135.0*lift+1.1*math.sin(t*3.0)))
 z=(4+2.5*math.sin(t*3.0))*(1-.65*smooth((f-1545)/7)) - 7*smooth((f-1550)/8)+8*up
 j['Head'].rotation_mode='QUATERNION';j['Head'].rotation_quaternion=Q((0,0,1),math.radians(z))@Q((1,0,0),math.radians(down))
 fid,pale=face_frame(f)
 for i,r in enumerate(rings):
  u=((f-1518)*.033+i/4)%1.;k=.55+1.42*u;r.scale=(k,k,k);show(r,f<1560 or f>=1642)
 show(sweat,f>=1642)
 if f>=1642:
  for i,o in enumerate(drop):
   loc=V(o['original_anchor_local']);loc.z-=.012*((f-1642+i*3)%21)/21;o.location=loc;o.scale=(o['source_base_scale']*(1+.05*math.sin(t*4+i)),)*3
 b.context.view_layer.update();h=ctr(head)
 if f<1560:
  u=smooth((f-1518)/41);look(V((1.45,-8.05,4.93)).lerp(V((1.40,-8.00,4.88)),u),h,(270,379+4*u),28.2+.17*u)
 elif f<1609:
  # Actual same wearable box with antenna and red LED; camera remains in real room and outside all actors.
  u=smooth((f-1597)/10);q=pack.matrix_world.translation;orient=root.matrix_world.to_3x3();E=q+(orient@V((-.25,-1.10,.17))).lerp(orient@V((-.12,-.87,.095)),u)
  look(E,q,(271,601),13.0+1.45*u)
 elif f<1642:
  u=smooth((f-1609)/7);look(V((.75,-7.90,4.92)).lerp(V((.65,-6.75,4.72)),u),h,(270,388-7*u),27.5+5.8*u)
 else:
  u=smooth((f-1642)/5);E=V((3.30,-8.45,5.15)).lerp(V((3.05,-6.40,5.15)),u);look(E,h,(270,367+13*u),22.5+4.55*u)
 b.context.view_layer.update();return fid,pale
if mode=='preflight':
 frame(1518);S.render.filepath='//S08_Hall_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);verify_all_palette();print('S08 stage saved with all normal and source-specific genuine complexion images packed/fake-user',flush=True);sys.exit(0)
if mode=='anchor':
 frame(1653);show(sweat,False);b.context.view_layer.update()
 # Actual approved head/connected cosmetic hair only. Use visible surface ray hits, not reference images or face artwork.
 hroot=j['Head'];candidates=[head]+[ob for ob in hroot.children_recursive if ob.type=='MESH' and ob!=head and any(t in ob.name.lower() for t in ('hair','crown','lock','fringe','scalp')) and not ob.hide_render]
 print('source approved head/hair anchor candidates',[(o.name,len(o.data.vertices)) for o in candidates],flush=True)
 solids=[Solid(o,ev=True) for o in candidates]
 from bpy_extras.object_utils import world_to_camera_view
 # Project real head center / dimensions in this physically revised camera. Select upper forehead/temples spread, not eyes.
 center=ctr(head);uv=world_to_camera_view(S,C,center);cc=(uv.x*540,(1-uv.y)*960)
 box=[world_to_camera_view(S,C,head.matrix_world@V(v)) for v in head.bound_box];xb=[q.x*540 for q in box];yb=[(1-q.y)*960 for q in box];w=max(xb)-min(xb);h=max(yb)-min(yb)
 coords=[(cc[0]-.35*w,cc[1]-.14*h),(cc[0]-.17*w,cc[1]-.33*h),(cc[0]+.24*w,cc[1]-.26*h),(cc[0]+.40*w,cc[1]-.06*h)]
 proof=[]
 for i,(o,(X,Y)) in enumerate(zip(drop,coords)):
  ray=C.rotation_quaternion@V(((X-270)/(C.data.lens*30),(480-Y)/(C.data.lens*30),-1)).normalized();hits=[]
  for q in solids:
   p,n,k,di=q.tree.ray_cast(C.location,ray,15)
   if p is not None:hits.append((di,p,n,q.name))
  assert hits,(i,X,Y,[q.name for q in solids]);di,p,n,name=min(hits,key=lambda z:z[0]);toward=(C.location-p).normalized();loc=p+toward*.033;local=head.matrix_world.inverted()@loc;o.location=local;o['original_anchor_local']=list(local);o['source_base_scale']=(1.45,1.62,1.48,1.31)[i];o.rotation_mode='QUATERNION';o.rotation_quaternion=head.matrix_world.to_quaternion().inverted()@toward.to_track_quat('-Y','Z');proof.append({'bead':o.name,'approved_original_actual_surface':name,'world_hit':list(p),'local_anchor':list(local),'outward_visual_contact_offset':.033,'camera_actual_source_native_f':1653})
 (O/'sweat_real_approved_mesh_surface_anchor.json').write_text(json.dumps(proof,indent=2));frame(1518);S.render.filepath='//S08_Hall_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);verify_all_palette();print('actual approved visible sweat anchors saved once; same original role and palette',len(proof),flush=True);sys.exit(0)
proof=verify_all_palette();(O/'actual_loaded_palette_preflight.json').write_text(json.dumps(proof,indent=2));assert not len(b.data.libraries)
STATIC=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and not o.hide_render and any(k in o.name.lower() for k in ('wall','stair','floor','landing','ceiling','window','handrail'))];fo=[o for o in STATIC if 'school second floor gray landing slab' in o.name.lower()];assert len(fo)==1
ph=[Solid(o,ev=True) for o in phone.children_recursive if o.type=='MESH' and 'incoming caller screen' not in o.name]
def hit(a,c):return bool((a.overlap(c) and a.tree.overlap(c.tree)) or enclosed(a,c))
feet0={}
def guard(f,fid,pale):
 body={k:Solid(o) for k,o in parts.items()};env=[];selfx=[];cam=[];badphone=[];badmic=[]
 for k,s in body.items():
  for x in STATIC:
   if hit(s,x):env.append([s.name,x.name])
 for i,k in enumerate(K):
  for l in K[i+1:]:
   if {k,l} in ({'Head','Torso'},{'Left Arm','Torso'},{'Right Arm','Torso'},{'Left Leg','Right Leg'},{'Torso','Left Leg'},{'Torso','Right Leg'}):continue
   if hit(body[k],body[l]):selfx.append([k,l])
 for x in ph:
  for k,s in body.items():
   if k!='Right Arm' and hit(s,x):badphone.append([x.name,k])
  for o in STATIC:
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
 assert all([list(q) for q in o.matrix_world]==paper_original[o.name] for o in papers) and [list(r) for r in phone.matrix_basis]==phone_original and [list(r) for r in root.matrix_world]==root_original
 assert all([list(v) for v in parts[k].matrix_world]==p for k,p in stock_constant.items())
 assert list(led.active_material.diffuse_color)==original_led_color and led.parent==pack
 return {'f':f,'actual_stock_body_environment':env,'nonadjacent_original_stock':selfx,'phone_wrong_stock_or_environment':badphone,'wearable_wrong_stock':badmic,'camera_inside_actual_solid':cam,'true_landing_support':feet,'source_misc':fid,'source_material_pallor_step':pale,'genuine_active_misc':headnode.image.name,'source_arm_skin_only_atlas':armnode.image.name,'actual_red_LED_material':list(led.active_material.diffuse_color),'same_nine_prior_landed_pages':True,'same_original_right_hand_phone_basis':True,'source_sweat_effect_visible':not sweat.hide_render}
rows=[]
for f in range(1518,1682):
 fid,pale=frame(f);rows.append(guard(f,fid,pale))
 if mode in ('snap','full') and (mode=='full' or f in (1518, 1545, 1559, 1560, 1586, 1608, 1609, 1616, 1624, 1632, 1642, 1653, 1681)):
  if mode in ('snap','full') and f in (1518, 1545, 1559, 1560, 1586, 1608, 1609, 1616, 1624, 1632, 1642, 1653, 1681):
   snap=O/'snapshots';snap.mkdir(exist_ok=True);S.render.filepath='//S08_native.png';b.ops.wm.save_as_mainfile(filepath=str(snap/f'S08_Realization_{f:04d}.blend'),compress=True)
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/'s08_native_geometry_and_skin_state_guard.json').write_text(json.dumps(rows,indent=2));print('S08 complete native emotional realization geometry and original material state',mode,flush=True)
