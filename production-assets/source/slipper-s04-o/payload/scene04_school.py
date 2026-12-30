"""S04 coherent source story scene, F810–1282: classroom teasing then one magical
slipper ricochets three physical desks, comic cap lift (same actual approved cap).
No new per-cut scene release. Original E cast and stock R6 rigid joints only."""
from pathlib import Path
import os,sys,json,hashlib,math
BASE=Path(__file__).resolve().parent;args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];MODE=args[0] if args else 'keys';FARGS=[int(x) for x in args[1:] if x.isdigit()];OUT=BASE/os.environ.get('SCENE04_OUT','render/S04-full-O');OUT.mkdir(exist_ok=True,parents=True)
lock=json.loads((BASE/'locked/SCENE03_APPROVAL.json').read_text());src=BASE/'scene03_full.py';assert lock['status']=='INDEPENDENT_SCENE_PASS' and hashlib.sha256(src.read_bytes()).hexdigest()==lock['source_code_sha256'];os.environ['SCENE03_OUT']='audit/.S04_prior';p={'__file__':str(src),'__name__':'scene03_locked'};exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
for n in ('b','st','S','cam','V','Q','M','e','rad','land','setcam','np','home','pivot','A','B','P','J','Jm','JB','shoe','GRIP','pin_now','sole','strap','real','setmisc','blue','blues','mint','mints','drink','drink_geometry','brush','brush_geometry'):globals()[n]=p[n]
p['pose_scene'](809);p['camera_scene'](809);b.context.view_layer.update()
prev_prop=shoe.matrix_world.copy();prev_son=A.matrix_world.copy()
for o in p['fx']+p['stars']+[p['bang'],p['dot']]:o.hide_render=True;o.hide_viewport=True
# Actual school complex at another authored world location; original home/spa
# remains a distinct set and named actual actors still there, not deleted to hide intersections.
school=st.empty('S04 Self-built Maple Street classroom',(0,-52,0),home)
def ws(v):return school.matrix_world@V(v)
def local(v):return school.matrix_world.inverted_safe()@V(v)
def box(n,p0,d,c,r=.012):return st.part(school,p0,d,c,r,name=n)
oak=b.data.materials.get('Authored amber oak');assert oak
def wood(n,p0,d,r=.01):
 o=box(n,p0,d,oak,r);o.data=o.data.copy();uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for po in o.data.polygons:
  nd=max(range(3),key=lambda i:abs(po.normal[i]));ii,jj=(0,1) if nd==2 else ((0,2) if nd==1 else (1,2))
  for i in po.loop_indices:
   q=o.data.vertices[o.data.loops[i].vertex_index].co;uv.data[i].uv=(q[ii]/5.6+.5,q[jj]/3.8+.5)
 return o
wood('School native wood floor',(0,0,-.13),(16,13.4,.25))
for n,loc,dim in [('front',(0,6.55,4.5),(16,.26,9.0)),('back',(0,-6.55,4.5),(16,.26,9.0)),('left',(-7.9,0,4.5),(.26,13.1,9.0)),('right',(7.9,0,4.5),(.26,13.1,9.0))]:box('School solid '+n+' wall',loc,dim,'f2e9d2',0)
box('School actual ceiling',(0,0,9.06),(15.8,13.1,.22),'fbfaf1',0)
# Separate real lower painted panels/white trim, shallow raised surfaces in fixed room.
for n,lc,di,trim in [('front',(0,6.397,.82),(15.5,.035,1.64),(15.5,.09,.12)),('back',(0,-6.397,.82),(15.5,.035,1.64),(15.5,.09,.12)),('left',(-7.747,0,.82),(.035,12.8,1.64),(.09,12.8,.12)),('right',(7.747,0,.82),(.035,12.8,1.64),(.09,12.8,.12))]:
 box('School green panel '+n,lc,di,'56a783',0);box('School ivory rail '+n,(lc[0],lc[1],1.66),trim,'fafaf3',0)
# Source front chalkboard and window blocks inside room, all physical.
wood('School green chalkboard timber border',(-3.65,6.31,4.25),(6.4,.16,3.62),.018)
box('School actual green chalkboard',(-3.65,6.205,4.25),(6.17,.05,3.39),'146644',.006)
for x in (1.55,3.75,5.95):
 box('School white window frame '+str(x),(x,6.26,4.55),(1.83,.14,3.15),'f9f9ee',.012);box('School green-blue translucent-looking pane '+str(x),(x,6.17,4.55),(1.66,.026,2.95),'78ab9b',0)
# Authentic poster labels generated, not source raster.
def label(n,t,p0,h,c,rz=0):
 st.text(school,p0,t,h,c);o=b.data.objects.get(t) or school.children[-1];o.name=n;o.rotation_euler.z=rad(rz);return o
box('School science fair blue poster',(7.70,-4.60,4.52),(.055,2.75,1.68),'b7ddf2',0)
label('School own Science label','SCIENCE',(7.662,-4.60,4.83),.42,'164e97',-90)
label('School own Fair label','FAIR',(7.662,-4.60,4.29),.44,'164e97',-90)
box('School yellow reading poster',(4.7,6.08,3.15),(1.3,.05,1.32),'f0df72',0)
label('School own Read label','READ!', (4.7,6.035,3.15),.26,'bf3525',0)
label('School chalk written math','2 + 2 = 4',(-3.3,6.159,4.56),.47,'f5f5e9',0)
for x in (-4.7,-2.35,0):
 box('School rear white window frame '+str(x),(x,-6.24,4.5),(1.89,.13,2.84),'f9f9ee',.012);box('School rear green pane '+str(x),(x,-6.155,4.5),(1.71,.025,2.66),'77a89c',0)

for x in (-4.8,0,4.8):
 for y in (-2.5,3.0):
  box('School ceiling fixture '+str(x)+' '+str(y),(x,y,8.84),(2.7,.45,.12),'fffdf1',.015)
# Role-specific original actor objects loaded from owner E immutable source.
CAST=BASE/'render/cast-pack-E/Slipper_Cast_Authoring.blend';ap=json.loads((BASE/'locked/CAST_E/APPROVAL.json').read_text());assert hashlib.sha256(CAST.read_bytes()).hexdigest()==ap['sha256'];names=json.loads((BASE/'audit/approved_all_role_names.json').read_text());expected=json.loads((BASE/'render/cast-pack-E/cast_signature.json').read_text())['verified_models']
rolespec={'Bully':'SL.CH.BULLY','Student Red':'SL.CH.STUDENT_RED','Student Gray':'SL.CH.STUDENT_GRAY','Student Blond':'SL.CH.STUDENT_BLOND','Student White':'SL.CH.STUDENT_WHITE'}
want=[o for rid in rolespec.values() for o in names[rid]['all_objects']]
with b.data.libraries.load(os.environ['SLIPPER_CAST_RUNTIME'],link=False) as (s,d):d.objects=want
for o in d.objects:
 if o is not None and o.name not in S.collection.objects:S.collection.objects.link(o)
roles={n:b.data.objects[n] for n in rolespec};joints={n:{k:b.data.objects[n+' '+k] for k in J} for n in roles}
def geom_sig(o):
 return hashlib.sha256(json.dumps([o.name,o.parent.name if o.parent else '',o.parent_bone,[list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],list(o.location),list(o.scale)],separators=(',',':')).encode()).hexdigest()
for name,r in roles.items():
 assert r['SL_actor_id']==rolespec[name] and r['immutable_rig_mesh_signature']==expected[name]['signature'] and list(r.scale)==expected[name]['scale']
 for k,sh in expected[name]['body_objects'].items():assert geom_sig(b.data.objects[name+' | '+k])==sh,(name,k)
 for o in [r]+list(r.children_recursive):o.hide_render=False;o.hide_viewport=False
 U=joints[name]
 for o in U.values():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
# Actual chair seats and matching desk top geometry; original seat posture not
# compressed body. All tabletop solids and chair/floor remain physical.
places={'Bully':(4.65,-1.85),'Student Red':(-2.85,1.40),'Student Gray':(1.10,-1.30),'Student Blond':(.70,3.60),'Student White':(4.32,2.35)}
chair_col={'Bully':'755ab4','Student Red':'d65542','Student Gray':'468fc3','Student Blond':'6ea273','Student White':'e16f91'}
seatTop=1.16;deskTop=2.43;desks={};seatobj={}
def desk(n,x,y,top=deskTop,wd=2.55,dep=1.45):
 t=wood('School desk '+n+' real tabletop',(x,y,top-.075),(wd,dep,.15),.025)
 for dx in (-wd*.43,wd*.43):
  for dy in (-dep*.40,dep*.40):box('School desk '+n+' steel leg '+str(dx)+' '+str(dy),(x+dx,y+dy,(top-.15)/2),(.13,.13,top-.15),'232a35',.008)
 return t
def chair(n,x,y,c):
 o=box('School chair '+n+' real seat',(x,y+.13,seatTop-.07),(1.79,1.68,.14),c,.05)
 box('School chair '+n+' rear upright panel',(x,y-1.01,2.05),(1.72,.16,1.65),c,.045)
 for dx in (-.71,.71):
  for dy in (-.61,.68):box('School chair '+n+' steel leg '+str(dx)+' '+str(dy),(x+dx,y+dy+.1,.52),(.115,.115,1.04),'202834',.006)
 return o
for n,(x,y) in places.items():
 seatobj[n]=chair(n,x,y,chair_col[n]);desks[n]=desk(n,x,y+1.86)
 r=roles[n];U=joints[n];r.rotation_mode='QUATERNION';r.rotation_quaternion=Q((0,0,1),math.pi);r.location=ws((x,y,2.54))
 for k,sg in (('Left Leg',-1),('Right Leg',1)):U[k].rotation_quaternion=Q((0,0,1),rad(2*sg))@Q((1,0,0),rad(-91))
 for k in ('Left Arm','Right Arm'):U[k].rotation_quaternion=Q((1,0,0),rad(-88))
 b.context.view_layer.update();legs=[b.data.objects[n+' | '+k] for k in ('Left Leg','Right Leg')];z=min((o.matrix_world@v.co).z for o in legs for v in o.data.vertices);r.location.z+=seatTop+.002-z
# Source empty yellow desk is the third rebound surface.
empty=(5.35,-4.15);seatobj['Yellow']=chair('empty yellow',empty[0],empty[1]-.95,'e6c64e');desks['Yellow']=desk('empty yellow',*empty)
# Real study books with gray open page and red binding, source shirt insert.
for n,(x,y) in places.items():
 z=deskTop+.048;box('School red notebook binding '+n,(x,y+1.60,z),(1.22,.83,.07),'bd5d49',.013)
 for dx in (-.27,.27):
  o=box('School cream open book page '+n+str(dx),(x+dx,y+1.6,z+.054),(.53,.78,.044),'e7e1d2',.008);o.rotation_euler.y=rad(3 if dx<0 else -3)
  for j in range(6):
   line=box('School book own thin print '+n+str(dx)+' '+str(j),(x+dx,y+1.6-.25+j*.10,z+.080),(.34-.035*(j%3),.011,.003),'a69d8a',0)
# Reorient each physically supported seating station as one fixed spatial arrangement.
# Body mesh, rig pivots, chair support and desk-arm clearance are invariant.
b.context.view_layer.update()
for n,(x,y) in places.items():
 anchor=ws((x,y,0));rot=M.Translation(anchor)@Q((0,0,1),rad(90)).to_matrix().to_4x4()@M.Translation(-anchor)
 npre=('School desk '+n+' ','School chair '+n+' ','School red notebook binding '+n,'School cream open book page '+n,'School book own thin print '+n+' ')
 for o in list(school.children):
  if o.name.startswith(npre):o.matrix_world=rot@o.matrix_world
 roles[n].matrix_world=rot@roles[n].matrix_world
b.context.view_layer.update()
# Original Son school entrance time cut, same transformed state.
A.rotation_mode='QUATERNION';A.rotation_quaternion=Q((0,0,1),rad(4));A.location=ws((-5.50,-1.45,3*A.scale.x))
for o in J.values():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
b.context.view_layer.update();z=min((b.data.objects['Son | '+k].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects['Son | '+k].data.vertices);A.location.z+=-.003-z
restL=Q((0,0,1),rad(20))@Q((1,0,0),rad(-80));raised=p['raised'].copy();restR=Q((1,0,0),rad(22))@Q((0,0,1),rad(-8));J['Left Arm'].rotation_quaternion=restL
base_shoe_q=Q((0,0,1),rad(30))@Q((1,0,0),rad(20))
# Actual imported phone donor, normalize black thin slab, no fake shape.
PHONE=BASE/'assets/special/phone/smallbigsquare-phone.glb';assert hashlib.sha256(PHONE.read_bytes()).hexdigest()=='868e2d7b191defae7b7c8e2908d3cd41d1c7be1a940945737010590e89b35e90'
before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(PHONE));added=set(b.data.objects)-before;source=next(o for o in added if o.type=='MESH');me=source.data.copy();mw=source.matrix_world.copy();vv=[mw@v.co for v in me.vertices];mn=[min(v[i] for v in vv) for i in range(3)];mx=[max(v[i] for v in vv) for i in range(3)];SCALE=2.05/(mx[1]-mn[1]);cy=(mx[1]+mn[1])*.5;cx=(mx[0]+mn[0])*.5

for v,w in zip(me.vertices,vv):v.co=V(((w.x-cx)*SCALE,-(w.z-mn[2])*SCALE,-(w.y-cy)*SCALE))
me.update();phone=st.empty('SL.PROP.SON_PHONE unique smallbigsquare CC0');phone['SL_prop_id']='SL.PROP.SON_PHONE';phone.rotation_mode='QUATERNION';pm=b.data.objects.new('School licensed narrow-black-bezel phone',me);S.collection.objects.link(pm);pm.parent=phone;pm.location=(0,0,0)
for o in added:b.data.objects.remove(o,do_unlink=True)
for ma in pm.data.materials:
 if ma and ma.use_nodes:
  im=next((n for n in ma.node_tree.nodes if n.type=='TEX_IMAGE'),None)
  if im:
   ma.node_tree.nodes.active=im
   if im.image and not im.image.packed_file:im.image.pack()
# Actual same original screen front with tiny black bezel. Authored UI texture only.
xx=max(abs(v.co.x) for v in me.vertices)*.90;zz=max(abs(v.co.z) for v in me.vertices)*.94;yy=min(v.co.y for v in me.vertices)-.003
screen=st.mesh('School authored actual incoming call screen',[(-xx,yy,-zz),(xx,yy,-zz),(xx,yy,zz),(-xx,yy,zz)],[(0,1,2,3)]);screen.parent=phone
ma=st.mat('School original authored generic call UI',(.0,.36,.12));tx=ma.node_tree.nodes.new('ShaderNodeTexImage');tx.image=b.data.images.load(str(BASE/'assets/special/phone/incoming_call_ui.png'),check_existing=True);tx.image.pack();ma.node_tree.nodes.active=tx;ma.node_tree.links.new(tx.outputs['Color'],ma.node_tree.nodes['Principled BSDF'].inputs['Base Color']);screen.data.materials.append(ma);uv=screen.data.uv_layers.new(name='Screen front UV')
for po in screen.data.polygons:
 for li in po.loop_indices:
  q=screen.data.vertices[screen.data.loops[li].vertex_index].co;uv.data[li].uv=(q.x/(2*xx)+.5,q.z/(2*zz)+.5)
phone_geometry=[pm,screen];PGRIP=V((0,.035,-.82));right_tip=V((.5,0,-1.43));pra=J['Right Arm'];phonePick=Q((0.5470295548439026,-0.7812392115592957,-0.17247779667377472,-0.24632380902767181));phoneShow=Q((1,0,0),rad(-82))@Q((0,0,1),rad(12));phoneFlat=Q((0,0,1),rad(45))@Q((1,0,0),rad(90));phoneReachMid=Q((0.9537169337272644,0.0,0.30070585012435913,0.0));phoneLift=Q((0.31081900000572205,-0.8333303928375244,-0.44187748432159424,0.11703100055456161));phoneUp=Q((0,0,1),rad(8));phoneCarry=Q((0.9848077297210693,0.1736481487751007,0.0,0.0));phoneCarryQ=Q((-3.0908619663705394e-08,0.7071067690849304,-0.7071067690849304,-3.0908619663705394e-08))
def phone_pin():return pra.matrix_world@right_tip
pra.rotation_quaternion=phonePick;b.context.view_layer.update();phoneRest=phone_pin()-phoneFlat@PGRIP;phone.rotation_quaternion=phoneFlat;phone.location=phoneRest;b.context.view_layer.update();phonebottom=min((o.matrix_world@v.co).z for o in phone_geometry for v in o.data.vertices);pr=local(phoneRest);teacherDesk=box('School actual phone stand support',(pr.x,pr.y-.05,phonebottom-.002-.035),(.34,.36,.07),oak,.01);box('School actual phone stand upright',(pr.x,pr.y-.18,(phonebottom-.072)/2),(.095,.095,phonebottom-.072),'32323a',.009);box('School actual phone stand grounded base',(pr.x,pr.y-.22,.035),(.63,.60,.07),'32323a',.014);pra.rotation_quaternion=restR
# Real licensed source sneaker pair from preexisting authorized kit, distinct props.
SNK=BASE/'assets/special/sneakers/sneakers.glb';assert hashlib.sha256(SNK.read_bytes()).hexdigest()=='301886165f4de69be5895c8957c16c1cc6bf2fd2a6911e2f562cc30742c93604'
bef=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(SNK));imp=[o for o in set(b.data.objects)-bef if o.type=='MESH'];snroots=[];sneaker_geometry=[]
for i,(group,center) in enumerate([([o for o in imp if 'rConv' in o.name],(5.84,-.75)),([o for o in imp if 'lConv' in o.name],(6.74,-.94))]):
 assert group;root=st.empty('SL.PROP.BULLY_SNEAKER_'+('R' if i==0 else 'L'),(*center,-.003),school);root['SL_prop_id']='SL.PROP.BULLY_SNEAKER_'+str(i);snroots.append(root)
 vvv=[o.matrix_world@v.co for o in group for v in o.data.vertices];mn=[min(v[j] for v in vvv) for j in range(3)];mx=[max(v[j] for v in vvv) for j in range(3)];sc=.96/max(mx[0]-mn[0],mx[1]-mn[1]);ctr=V(((mn[0]+mx[0])/2,(mn[1]+mx[1])/2,mn[2]))
 for old in group:
  mm=old.data.copy();wm=old.matrix_world.copy()
  for v in mm.vertices:
   q=(wm@v.co-ctr)*sc;q.z*=.62;v.co=q
  mm.update()
  for k,ma0 in enumerate(mm.materials):
   if ma0 and 'Mat.3' in ma0.name:mm.materials[k]=st.color('438fca')
   else:mm.materials[k]=st.color('ece9df')
  ob=b.data.objects.new('School licensed blue sneaker '+str(i)+' '+old.name,mm);S.collection.objects.link(ob);ob.parent=root;ob.location=(0,0,0);sneaker_geometry.append(ob)
 # Two visible white lace tails connected to actual shoe upper, then floor.
 for ll in (0,1):
  pts=[V((-.11+.19*ll,.02,.23)),V((-.05+.30*ll,-.23,.17)),V((.12+.28*ll,-.53,.03)),V((.53+.28*ll,-.75,.03)),V((.91+.16*ll,-1.03,.03))]
  for k,(a,z0) in enumerate(zip(pts,pts[1:])):
   o=st.rod(root,a,z0,.043,'e9e7df');o.name='School white loose lace '+str(i)+' '+str(ll)+' '+str(k);sneaker_geometry.append(o)
 root.rotation_euler.z=rad(-20 if i==0 else -42)
for o in imp:b.data.objects.remove(o,do_unlink=True)
# Exact Misc choices from original authorized panel, no detached faces.
face_indices={'Son':[16,17,24],'Bully':[121,94,137,135,77,51,115],'Student Red':[47,39,102],'Student Gray':[47,137,26],'Student Blond':[47,39,102],'Student White':[47,39,102]}
sheets={}
for role,nums in face_indices.items():
 for n in nums:
  real['url'][n]=str(next((BASE/'Misc').rglob('texture.%04d.png'%n)));sheets[(role,n)]=setmisc(role,n)
def face(role,n):a=sheets[(role,n)];a[0].image=a[1]
baseJ={k:o.matrix_basis.copy() for k,o in J.items()};baseA=A.matrix_basis.copy();baseU={n:{k:o.matrix_basis.copy() for k,o in U.items()} for n,U in joints.items()};baseRoots={n:r.matrix_basis.copy() for n,r in roles.items()}
T=roles['Bully'];JT=joints['Bully'];cap=b.data.objects['Bully | red reverse baseball cap'];cap_parent=cap.parent
# Same approved real cap, source-correct seating only: head/rig/geometry are
# untouched; the original cap overlaps its head crown and sits above real eyes.
cap.location.z+=.155;cap_basis=cap.matrix_basis.copy();cap_geometry=[o for o in cap.children_recursive if o.type=='MESH'];assert cap_geometry
# Source explicit untucked shirt hem is an exterior garment fold, never an
# actor reshaping. Same approved jacket, body, joints and white inner shirt.
# Thin cloth shell bends from the existing torso front to the true lap surface;
# ends before the actual desk solid (negative local Y).
rows=[(-.507,-.61,.33),(-.60,-.47,.40),(-.76,-.435,.56),(-.94,-.432,.62),(-1.08,-.442,.60),(-1.11,-.22,.61),(-1.17,.058,.61),(-1.36,.071,.63),(-1.55,.074,.58)]
vs=[];nc=7
for i,(yy,zz,ww) in enumerate(rows):
 for j in range(nc):
  t=j/(nc-1)*2-1;vs.append((ww*t,yy+.012*(1-t*t)*math.sin(i*.9),zz+.018*math.cos(t*math.pi)*math.sin(i*.7)))
fs=[(i*nc+j,(i+1)*nc+j,(i+1)*nc+j+1,i*nc+j+1) for i in range(len(rows)-1) for j in range(nc-1)]
hem=st.mesh('Bully source-outfit visible untucked shirt hem',vs,fs);hem.parent=JT['Torso'];hem.location=(0,0,0);hem['source_plot_costume_state']='same approved shirt untucked over lap';hem['nonstructural_cloth']=True
mh=st.mat('Authored gray-white cotton shirt hem',(.76,.77,.78));tx=mh.node_tree.nodes.new('ShaderNodeTexImage');tx.image=b.data.images.load(str(BASE/'fabric/bully_shirt_hem.png'),check_existing=True);tx.image.pack();mh.node_tree.nodes.active=tx;mh.node_tree.links.new(tx.outputs['Color'],mh.node_tree.nodes['Principled BSDF'].inputs['Base Color']);hem.data.materials.append(mh);uv=hem.data.uv_layers.new(name='authored shirt fold UV')
for po in hem.data.polygons:
 for ii in po.loop_indices:
  vi=hem.data.loops[ii].vertex_index;uv.data[ii].uv=((vi%nc)/(nc-1),(vi//nc)/(len(rows)-1))
b.context.view_layer.update()

# All gestures use original rigid joints; no local shape deformation.
def arm(o,q):o.rotation_mode='QUATERNION';o.rotation_quaternion=q
def restore():
 A.matrix_basis=baseA
 for k,o in J.items():o.matrix_basis=baseJ[k]
 for n,U in joints.items():
  roles[n].matrix_basis=baseRoots[n]
  for k,o in U.items():o.matrix_basis=baseU[n][k]
 if cap.parent!=cap_parent:cap.parent=cap_parent
 cap.matrix_basis=cap_basis;b.context.view_layer.update()
def setshoe(pos,q):shoe.location=pos;shoe.rotation_euler=q.to_euler()
def setphone(pos,q):phone.location=pos;phone.rotation_quaternion=q
def pose_son_head(f):
 if f<986:arm(J['Head'],Q((0,0,1),rad(12*e(f,949,963)))@Q((1,0,0),rad(4*e(f,949,965))))
 elif f<1153:arm(J['Head'],Q((0,0,1),rad(10-18*e(f,1082,1092)))@Q((1,0,0),rad(-3)))
 else:arm(J['Head'],Q((0,0,1),rad(10+32*e(f,1165,1208)))@Q((1,0,0),rad(-8*e(f,1161,1169)+9*e(f,1180,1213))))
def bully_head(f):
 if f<880:return Q((0,0,1),rad(3+5*e(f,810,830)))@Q((1,0,0),rad(-2*e(f,837,855)))
 if f<986:return Q((0,0,1),rad(5+7*e(f,880,910)))
 if f<1112:return Q((0,0,1),rad(7))
 if f<1153:
  spin=150*e(f,1130,1134)*(1-e(f,1134,1140));return Q((0,0,1),rad(7+spin))@Q((1,0,0),rad(6*e(f,1138,1142)))
 t=e(f,1254,1260);u=e(f,1260,1264);v=e(f,1264,1273);return Q((0,0,1),rad(12+15*t-24*u))@Q((1,0,0),rad(4-29*u+11*v))
def phone_pose(f):
 if f<949:arm(pra,restR);setphone(phoneRest,phoneFlat);phone['carrier']='SCHOOL_SIDE_TABLE'
 elif f<1048:arm(pra,restR.slerp(Q((1,0,0),rad(-85))@Q((0,0,1),rad(-8)),e(f,952,963)).slerp(restR,e(f,986,1010)));setphone(phoneRest,phoneFlat);phone['carrier']='SCHOOL_SIDE_TABLE'
 elif f<1064:
  q=restR.slerp(phoneReachMid,e(f,1048,1056)) if f<=1056 else phoneReachMid.slerp(phonePick,e(f,1056,1064));arm(pra,q);setphone(phoneRest,phoneFlat);phone['carrier']='SCHOOL_SIDE_TABLE'
 elif f<=1148:
  if f<=1070:qarm=phonePick.slerp(phoneLift,e(f,1064,1070));rot=phoneFlat
  elif f<=1118:qarm=phoneLift.slerp(phoneShow,e(f,1070,1084));rot=phoneFlat.slerp(phoneUp,e(f,1070,1084))
  elif f<=1132:qarm=phoneShow.slerp(phoneLift,e(f,1118,1132));rot=phoneUp.slerp(phoneFlat,e(f,1118,1132))
  else:qarm=phoneLift.slerp(phoneCarry,e(f,1132,1148));rot=phoneFlat.slerp(phoneCarryQ,e(f,1132,1148))
  arm(pra,qarm);b.context.view_layer.update();setphone(phone_pin()-rot@PGRIP,rot);phone['carrier']='SL.CH.SON original Right Arm'
 else:
  arm(pra,phoneCarry);b.context.view_layer.update();setphone(phone_pin()-phoneCarryQ@PGRIP,phoneCarryQ);phone['carrier']='SL.CH.SON original Right Arm'
release=1166;contacts=[1187,1214,1235];impact=1260
# Same physical shoe, exact stock original sleeve raises then releases at f1166.
def windup(f):
 arm(J['Left Arm'],restL.slerp(raised,e(f,1153,1164)));b.context.view_layer.update();q=base_shoe_q.slerp(p['oldq'],e(f,1153,1164));return pin_now()-q@GRIP,q
restore();relP,relQ=windup(release);setshoe(relP,relQ);b.context.view_layer.update()
sole.data.materials.append(blue)
bottomfaces=[po.index for po in sole.data.polygons if po.normal.z<-.6]
relvs=[shoe.matrix_world.inverted_safe()@o.matrix_world@v.co for o in (sole,strap) for v in o.data.vertices]
# Every impact point is on the actual named desk, bounded away from seated body.
def touch(x,y,angle):
 q=Q((0,0,1),rad(angle))@Q((1,0,0),rad(2));pos=ws((x,y,deskTop+.003-min((q@v).z for v in relvs)));return pos,q
bounces=[touch(-4.96,2.39,0),touch(-1.42,4.63,0),touch(5.35,-4.15,-12)]
restore();arm(JT['Head'],bully_head(impact));b.context.view_layer.update();capP=cap.matrix_world.copy();capTop=max((o.matrix_world@v.co).z for o in cap_geometry for v in o.data.vertices)
hitQ=Q((0,0,1),rad(12))@Q((1,0,0),rad(-32));hitP=JT['Head'].matrix_world.translation.copy();hitP.x-=.10;hitP.y+=.10;hitP.z=capTop+.005-min((hitQ@v).z for v in relvs)
# Source after cap knock sole rebounds offscreen left, continues state for S05.
endP=ws((.5,2.1,6.0));endQ=Q((0,0,1),rad(-50))@Q((1,0,0),rad(45))
segments=[(release,contacts[0],relP,relQ,*bounces[0],1.0,1),(contacts[0],contacts[1],*bounces[0],*bounces[1],2.30,1),(contacts[1],contacts[2],*bounces[1],*bounces[2],2.65,1),(contacts[2],impact,*bounces[2],hitP,hitQ,1.65,1),(impact,1282,hitP,hitQ,endP,endQ,1.50,1)]
def cubic(a,b0,c,d,t):
 return (1-t)**3*a+3*(1-t)**2*t*b0+3*(1-t)*t*t*c+t**3*d
def flight(f):
 for i,(a,z,x,q,y,r,ap,n) in enumerate(segments):
  if f<=z:
   t=max(0,min(1,(f-a)/(z-a)))
   if i==0:pos=cubic(x,x+V((-1.00,-.15,1.55)),ws((-6.55,1.30,5.45)),y,t)
   elif i==1:pos=cubic(x,x+V((-.45,.45,2.45)),y+V((-.42,.05,2.60)),y,t)
   elif i==2:pos=cubic(x,ws((-1.55,1.60,6.60)),ws((2.15,-5.25,5.70)),y,t)
   else:pos=x.lerp(y,t);pos.z+=4*ap*t*(1-t)
   qq=q.slerp(r,t)@Q((.86,.44,.24),math.tau*n*t);return pos,qq
 return endP,endQ
# Actual cap accessory detaches from same approved head at source plot beat.
def cap_pose(f):
 if f<1261:
  if cap.parent!=cap_parent:cap.parent=cap_parent
  cap.matrix_basis=cap_basis
 else:
  cap.parent=None;t=(f-1260)/22;v=capP.translation+V((.85*t,.16*t,1.55*t+.85*math.sin(math.pi*t*.8)+.35*e(f,1260,1262)*(1-e(f,1262,1269))));q=capP.to_quaternion()@Q((.4,1,.2),math.radians(165)*e(f,1262,1282));cap.matrix_world=M.LocRotScale(v,q,capP.to_scale())
# Source cartoon rain-cloud and action trails: explicitly nonsolid, no scene/style spread.
cloud=[];rain=[];trail=[];stars=[]
for i,(x,z,d0) in enumerate([(-.64,.06,.83),(-.14,.19,1.07),(.45,.08,.91),(.78,-.02,.66)]):
 o=st.oval(None,(0,0,0),(d0,.55,d0*.69),'a9b4c2');o.name='School cartoon cloud lobule '+str(i);o['VFX_only']=True;cloud.append((o,x,z))
for i in range(6):
 o=st.part(None,(0,0,0),(.038,.04,.27),'72c7ed',0,name='School comic rain '+str(i));o['VFX_only']=True;rain.append(o)
for i in range(4):
 o=st.part(None,(0,0,0),(.044,.044,1),'ffffff',0,name='School causal ricochet streak '+str(i));o['VFX_only']=True;trail.append(o)
for i in range(3):
 o=st.part(None,(0,0,0),(.28,.09,.48),'ffe820',.015,name='School comic orbit diamond '+str(i));o['VFX_only']=True;stars.append(o)
bang=st.part(None,(0,0,0),(.19,.10,.48),'ed4038',.04,name='School comic warning stem');dot=st.part(None,(0,0,0),(.18,.10,.18),'ed4038',.04,name='School comic warning dot')
hitmark=st.oval(None,(0,0,0),(.25,.065,.30),'eb443c');hitmark.name='School original cartoon impact accent';hitmark.rotation_mode='QUATERNION'
for o in (bang,dot,hitmark):o['VFX_only']=True
def hide(o,h):o.hide_render=h;o.hide_viewport=h
def fx(f):
 for o in [a[0] for a in cloud]+rain+trail+stars+[bang,dot,hitmark]:hide(o,True)
 h=JT['Head'].matrix_world.translation
 if 1119<=f<=1152:
  t=e(f,1119,1127)
  for o,x,z in cloud:hide(o,False);o.scale=(max(.01,t),)*3;o.location=h+V((x*t,0,1.55+z*t))
  for i,o in enumerate(rain):hide(o,False);o.location=h+V((-.72+i*.25,.09,.83-((f-1119+i*3)%12)*.024));o.scale.z=max(.01,t)
 if 1161<=f<=1271:
  pos=shoe.location;old=flight(max(release,f-4))[0] if f>release else pos+V((0,0,-.6));v=pos-old
  if v.length>.01:
   for i,o in enumerate(trail):hide(o,False);length=min(1.30,max(.38,v.length*.73));o.location=pos-v.normalized()*(.46+i*.16+length/2)+V((0,(i-1.5)*.10,0));o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.scale.z=length
 if f>=1261:
  for i,o in enumerate(stars):
   t=rad(40+120*i)+(f-1261)*.10;hide(o,False);o.location=h+V((.88*math.cos(t),.55*math.sin(t),.98+.09*math.sin(2*t)));o.rotation_euler.y=rad(45)
  for o in (bang,dot,hitmark):hide(o,False)
  hitmark.location=JT['Head'].matrix_world@V((-.28,-.645,.82));hitmark.rotation_quaternion=JT['Head'].matrix_world.to_quaternion()@Q((0,1,0),rad(-18))
  bang.location=h+V((-.10,.64,.98));dot.location=bang.location+V((0,0,-.34))
def pose_scene(f):
 restore()
 # Source exact face changes and causal listener response.
 face('Son',16 if f<1084 else 24 if f<=1111 else 17)
 face('Bully',121 if f<880 else 94 if f<986 else 137 if f<1112 else 135 if f<1140 else 77 if f<1261 else 51 if f<1267 else 115)
 arm(JT['Head'],bully_head(f));pose_son_head(f);phone_pose(f)
 for n,react in [('Student Red',1183),('Student Blond',1210),('Student Gray',1225),('Student White',1230)]:
  u=e(f,react-4,react+3);v=e(f,react+12,react+22);U=joints[n];sg={'Student Red':-1,'Student Blond':1,'Student Gray':1,'Student White':1}[n];amp={'Student Red':33,'Student Blond':52,'Student Gray':100,'Student White':61}[n]
  arm(U['Head'],Q((0,0,1),rad(sg*(amp*u-14*v)))@Q((1,0,0),rad(-6*u)))
  if n=='Student Gray':face(n,47 if f<1229 else 137 if f<1240 else 26)
  else:face(n,47 if f<react else 39 if f<react+8 else 102)
 if f<=release:
  pos,q=windup(f);setshoe(pos,q);shoe['carrier']='SL.CH.SON original Left Arm'
 else:
  arm(J['Left Arm'],raised.slerp(Q((1,0,0),rad(-12)),e(f,release,1172)));pos,q=flight(f);setshoe(pos,q);shoe['carrier']='FREE_FLIGHT'
 sole.data.materials[0]=mint if f>=1164 else blue;strap.data.materials[0]=mints if f>=1164 else blues
 for pi in bottomfaces:sole.data.polygons[pi].material_index=1 if f>=1164 else 0
 b.context.view_layer.update();cap_pose(f);fx(f);b.context.view_layer.update()
# Coherent physically staged camera routes; hard source cuts are internal.
def fit_eye(point,x=.52,y=.41):
 b.context.view_layer.update();a,z,_=land(point);cam.data.shift_x=(a-x)*.5625;cam.data.shift_y=y-z;b.context.view_layer.update()
def camera_scene(f):
 if f<880:
  t=e(f,810,824);setcam(ws((1.60,-2.75,4.73-.12*t)),ws((4.64,-1.73,3.40)),12.8+1.0*t);fit_eye(JT['Head'].matrix_world@V((0,-.54,.44)),.51,.43)
 elif f<949:
  t=e(f,880,897);setcam(ws((1.90,-2.65,4.48)),ws((4.65,-1.76,3.35)),15.5+1.05*t);fit_eye(JT['Head'].matrix_world@V((0,-.54,.44)),.51,.42)
 elif f<986:
  t=e(f,949,966);setcam(ws((-6.65,-5.9,4.45)),ws((-5.40,-1.45,3.35)),16.9+.5*t);fit_eye(J['Head'].matrix_world@V((0,-.54,.44)),.53,.37)
 elif f<1031:
  target=JT['Torso'].matrix_world@V((0,-1.05,-.20));setcam(ws((1.15,-.75,5.25)),target,30.1);fit_eye(target,.51,.58)
 elif f<1084:
  t=e(f,1031,1050);setcam(ws((7.22,-3.10,1.55)),ws((6.27,-.90,.51)),15.0+.5*t)
 elif f<1112:
  t=e(f,1084,1101);setcam(ws((-4.95,-3.70,2.90)),phone.location,12.5+.25*t);fit_eye(phone.location,.73,.51)
 elif f<1153:
  setcam(ws((1.60,-2.75,4.73)),ws((4.65,-1.7,3.41)),13.7);fit_eye(JT['Head'].matrix_world@V((0,-.54,.44)),.51,.45)
 elif f<1252:
  if f<=1187:
   t=e(f,1153,1187);eye=V((-4.4,-5.88,7.73)).lerp(V((-3.8,-5.65,7.75)),t);aim=V((-2.70,1.22,3.02)).lerp(V((-3.10,2.38,2.82)),t);lens=12.4+.7*t
  elif f<=1214:
   t=e(f,1187,1214);eye=V((-3.8,-5.65,7.75)).lerp(V((-2.7,-5.60,7.64)),t);aim=V((-3.1,2.38,2.82)).lerp(V((-.90,2.9,2.80)),t);lens=13.1+.35*t
  elif f<=1237:
   t=e(f,1214,1237);eye=V((-2.7,-5.60,7.64)).lerp(V((2.35,-5.38,7.42)),t);aim=V((-.90,2.9,2.80)).lerp(V((4.00,-1.80,2.70)),t);lens=13.45-.25*t
  else:
   t=e(f,1237,1251);eye=V((2.35,-5.38,7.42)).lerp(V((2.65,-5.20,7.37)),t);aim=V((4.0,-1.8,2.7)).lerp(V((4.12,-1.18,2.84)),t);lens=13.20
  setcam(ws(eye),ws(aim),lens);b.context.view_layer.update()
  if f>release:
   x,y,_=land(shoe.location);w=e(f,release,release+4);dx=max(-.12,min(.12,(x-max(.19,min(.81,x)))*.5625))*w;dy=max(-.10,min(.10,max(.15,min(.78,y))-y))*w;cam.data.shift_x=dx;cam.data.shift_y=dy
 else:setcam(ws((1.80,-4.80,4.70)),ws((4.65,-1.75,3.68)),20.1);fit_eye(JT['Head'].matrix_world@V((0,-.54,.44)),.52,.46)
 b.context.view_layer.update()
def meta(f):
 return dict(f=f,pts=f/60,source_scene='S04',actor_ids=[A['SL_actor_id']]+[r['SL_actor_id'] for r in roles.values()],shoe_carrier=shoe.get('carrier'),shoe_world=list(shoe.location),shoe_q=list(shoe.matrix_world.to_quaternion()),shoe_screen=land(shoe.location),sole_pin=(shoe.matrix_world@GRIP-pin_now()).length if f<=release else None,phone_carrier=phone.get('carrier'),phone_world=list(phone.location),phone_pin=(phone.matrix_world@PGRIP-phone_pin()).length if f>=1064 else None,cap_world=[list(row) for row in cap.matrix_world],cap_parent=cap.parent.name if cap.parent else None,bully_eye=land(JT['Head'].matrix_world@V((0,-.54,.48))),son_eye=land(J['Head'].matrix_world@V((0,-.54,.48))))
if __name__=='__main__':
 ff=list(range(810,1283)) if MODE=='motion' else FARGS or [810,850,880,945,949,963,986,1016,1031,1078,1084,1100,1112,1127,1142,1153,1164,1170,1187,1200,1214,1235,1245,1252,1259,1261,1270,1282];rr=[]
 for f in ff:
  pose_scene(f);camera_scene(f);rr.append(meta(f));S.render.filepath=str(OUT/f'f{f:05d}.png');b.ops.render.render(write_still=True)
  if f in (850,963,1045,1100,1214,1265) and MODE=='motion':
   for im in b.data.images:
    if im.users and not im.packed_file and im.size[0]>0 and im.name not in ('Render Result','Viewer Node'):
     try:im.pack()
     except RuntimeError:pass
   S.render.filepath='//diagnostic.png';b.ops.wm.save_as_mainfile(filepath=str(OUT/f'S04_F{f}_reopen.blend'),compress=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(scene='S04',native_range=[810,1282],release=release,bounce_frames=contacts,cap_impact=impact,frames=rr),indent=2))
