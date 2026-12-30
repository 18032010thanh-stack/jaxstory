"""S07 complete source-native Dad arrival, consequence, chores and bed.
615 native F1936–2550. Exact approved muscular Tank original stock armature;
actual wide main family entrance, planted support, same S06 sole+red award.
No source pixels/audio, no geometry or pivot change to the actor.
EARLY_DIAGNOSTIC mode is source construction only until the three approved-
candidate specialty props exist; never output incomplete later scene.
"""
from pathlib import Path
import os,sys,json,hashlib,math,importlib.util
BASE=Path(__file__).resolve().parent;args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];MODE=args[0] if args else 'early';FARGS=[int(x) for x in args[1:] if x.isdigit()];OUT=BASE/os.environ.get('SCENE07_OUT','render/S07-early-A');OUT.mkdir(parents=True,exist_ok=True)
lk=json.loads((BASE/'locked/SCENE06_APPROVAL.json').read_text());assert lk['status']=='INDEPENDENT_SCENE_PASS';src=BASE/lk['source_code'];assert hashlib.sha256(src.read_bytes()).hexdigest()==lk['source_code_sha256'];assert hashlib.sha256((BASE/lk['motion_config']).read_bytes()).hexdigest()==lk['motion_config_sha256'];os.environ['SCENE06_OUT']='audit/.S07_prior';p={'__file__':str(src),'__name__':'S06_locked'};exec(compile(src.read_text().split("\nif __name__=='__main__':",1)[0],str(src),'exec'),p)
for n in ('b','st','S','cam','V','Q','M','rad','e','land','setcam','home','A','J','shoe','GRIP','pin_now','sole','strap','real','setmisc','blue','blues','mint','mints','phone','arm','fit_eye','setshoe','hide','geom_sig','catchArm','carryLocal','baseQ','zero','ew','medal','mg','roles'):globals()[n]=p[n]
import numpy as np
from mathutils.bvhtree import BVHTree
# Bundled authored balanced neutral Workbench lamp preset for original sculpt contours plus bright cream set.
SL_FILE=BASE/'lighting/S07_balanced_daylight.sl';SL_NAME='S07_balanced_daylight.sl';b.context.preferences.studio_lights.load(str(SL_FILE),'STUDIO');assert any(q.name==SL_NAME for q in b.context.preferences.studio_lights)
p['pose_scene'](1935);p['camera_scene'](1935);b.context.view_layer.update();prev=json.loads((BASE/lk['outgoing_state']).read_text())['frames'][-1];assert max(abs(shoe.matrix_world[i][j]-prev['sole_world'][i][j]) for i in range(4) for j in range(4))<1e-6;assert max(abs(medal.matrix_world[i][j]-prev['medal_world'][i][j]) for i in range(4) for j in range(4))<1e-5
awardLocal=M(prev['medal_same_sole_local']);oldSoleWorld=shoe.matrix_world.copy();oldMedalWorld=medal.matrix_world.copy()
# One exact approved original Tank actor (source original body, hair, armature).
CAST=BASE/'render/cast-pack-E/Slipper_Cast_Authoring.blend';ap=json.loads((BASE/'locked/CAST_E/APPROVAL.json').read_text());assert hashlib.sha256(CAST.read_bytes()).hexdigest()==ap['sha256'];cast=json.loads((BASE/'render/cast-pack-E/cast_signature.json').read_text())['verified_models']['Dad'];nms=json.loads((BASE/'audit/approved_all_role_names.json').read_text())['SL.CH.DAD_TANK']['all_objects']
assert b.data.objects.get('DAD | R6') is None
with b.data.libraries.load(os.environ['SLIPPER_CAST_RUNTIME'],link=False) as (s,d):d.objects=nms
for o in d.objects:
 if o is not None and o.name not in S.collection.objects:S.collection.objects.link(o)
DAD=b.data.objects['DAD | R6'];assert DAD['SL_actor_id']=='SL.CH.DAD_TANK' and DAD['immutable_rig_mesh_signature']==cast['signature'] and list(DAD.scale)==cast['scale']
def sig(z):return hashlib.sha256(json.dumps(z,separators=(',',':')).encode()).hexdigest()
def trace(r):return [(x.name,x.parent.name if x.parent else None,list(x.head_local),list(x.tail_local),[list(k) for k in x.matrix_local]) for x in sorted(r.data.bones,key=lambda x:x.name)]
assert sig(trace(DAD))==cast['original_rig_rest_signature'];assert all(geom_sig(b.data.objects[n])==h for n,h in cast['original_mesh_part_signature'].items())
DAD.hide_render=False;DAD.hide_viewport=False
DADPART=[o for o in DAD.children_recursive if o.type=='MESH' and (o.name.endswith('| sculpt') or o.name in ('Pal Hair | 63690008','R6 | Head'))]
for o in DAD.children_recursive:
 hide(o,o not in DADPART)
DB={k:DAD.pose.bones[k] for k in DAD.pose.bones.keys()}
for o in DB.values():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0);o.location=(0,0,0);o.scale=(1,1,1)
assert all(not m.show_render and not m.show_viewport for o in DADPART for m in o.modifiers if m.type=='SUBSURF')
DAD.rotation_mode='QUATERNION';b.context.view_layer.update()
# Authentic original MISC only, same original head UV/material; fake-user all inactive too.
required={'Dad':[32,5,24,102,31,135,20],'Son':[134,24]};MISC={}
for role,ids in required.items():
 for k in ids:
  real['url'][k]=str(next((BASE/'Misc').rglob('texture.%04d.png'%k)))
  if role=='Son':node,im=setmisc(role,k)
  else:
   hd=b.data.objects['R6 | Head'];node=hd.active_material.node_tree.nodes.active;skin=np.array(hd.active_material.diffuse_color[:3],dtype=np.float32);raw=b.data.images.load(real['url'][k],check_existing=False);raw.scale(384,384);px=np.empty(384*384*4,dtype=np.float32);raw.pixels.foreach_get(px);b.data.images.remove(raw);rgba=px.reshape(-1,4);a=rgba[:,3:4].copy();rgba[:,:3]=rgba[:,:3]*a+skin*(1-a);rgba[:,3]=1;im=b.data.images.new('Dad Authentic Misc '+str(k),384,384,float_buffer=True);im.pixels.foreach_set(rgba.ravel());im.update();im.pack();node.image=im
  im.use_fake_user=True
  if not im.packed_file:im.pack()
  MISC[role,k]=(node,im)
def face(role,k):n,i=MISC[role,k];n.image=i
# Self-built real large family entrance and separate actual house rooms.
# Previous narrow side-door won't fit exact approved 6.51-wide muscular Dad.
H=st.empty('S07 actual main family home',(38,-30,0),home);b.context.view_layer.update()
FLOOR=-.005;SUP=FLOOR+.002;DX=4.4
def w7(v):return H.matrix_world@V(v)
def box(parent,n,p0,d,c,r=.018,style='box'):
 return st.part(parent,p0,d,c,r,style,n)
def plain(parent,n,p0,d,c):return box(parent,n,p0,d,c,0)
def mapmat(name,file,color):
 m=st.mat(name,color);nd=m.node_tree.nodes.new('ShaderNodeTexImage');nd.image=b.data.images.load(str(BASE/'fabric'/file),check_existing=True);nd.image.pack();m.node_tree.links.new(nd.outputs['Color'],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);m.node_tree.nodes.active=nd;return m
oak=mapmat('S07 existing warm oak authored surface','oak.jpg',(.52,.24,.08));redwood=mapmat('S07 matching original red painted wood','red_wood.jpg',(.55,.025,.01));grassmat=mapmat('S07 authored sunny lawn texture','school_grass.png',(.29,.62,.18));cream=st.color('f6eedb');mintwall=st.color('c6ead6');framecream=st.color('fff8e5')
def tiled(parent,n,p0,d,ma,rep=(4,4),r=0):
 o=box(parent,n,p0,d,ma,r);o.data=o.data.copy();uv=o.data.uv_layers.active or o.data.uv_layers.new()
 for poly in o.data.polygons:
  nd=max(range(3),key=lambda i:abs(poly.normal[i]));a,z=(0,1) if nd==2 else ((0,2) if nd==1 else (1,2))
  for li in poly.loop_indices:
   x=o.data.vertices[o.data.loops[li].vertex_index].co;uv.data[li].uv=(x[a]/rep[0]+.5,x[z]/rep[1]+.5)
 return o
def wall(parent,n,x0,x1,z0,z1):
 o=plain(parent,n,((x0+x1)/2,0,(z0+z1)/2),(x1-x0,.36,z1-z0),mintwall);o.data=o.data.copy();o.data.materials.append(cream)
 for poly in o.data.polygons:
  if poly.normal.y<-.8:poly.material_index=1
 return o
# Physically continuous adjacent porch / threshold / main interior, no overlap.
entry_floor=tiled(H,'S07 original style oak main entry floor',(3.5,-7.5,-.10),(41,15,.19),oak,(3.2,5.2));porch=plain(H,'S07 actual broad pale porch',(DX,4.2,-.10),(9.0,8.4,.19),'ddd9c8')
grass=[]
for x0,x1 in [(-17,DX-4.5),(DX+4.5,24)]:
 grass.append(tiled(H,'S07 self-built grassy verge '+str(x0),((x0+x1)/2,4.2,-.10),(x1-x0,8.4,.19),grassmat,(2.2,2.2)))
grass.append(tiled(H,'S07 actual front lawn',(3.5,15.2,-.10),(41,13.6,.19),grassmat,(2.2,2.2)))
# Neighbor blue home only clear right of future physical flight, outside doorway.
box(H,'S07 neighboring blue actual facade',(-11.1,13.8,5.0),(11.8,.32,10),'57aaca',.018)
for x in (-14,-8):
 box(H,'S07 neighbor window blue panes '+str(x),(x,13.59,5.6),(3.1,.10,4.0),'8ed2e8',.02);box(H,'S07 neighbor visible lintel '+str(x),(x,13.55,7.72),(3.5,.28,.36),'70503c',.02)
# Door opening x .3..8.5; breakable source wall left, actual removable physical tiles.
left=DX-4.10;right=DX+4.10;bx0=9.10;bx1=19.64;doorH=10.40;breakH=11.20
for n,a,z in [('left of door',-17,left),('between',right,bx0),('far right',bx1,24)]:
 wall(H,'S07 exact front solid '+n,a,z,0,12.60)
wall(H,'S07 front actual header over right wall opening',bx0,bx1,breakH,12.60);wall(H,'S07 front actual header over red door',left,right,doorH,12.60)
for x in (left-.16,right+.16):
 box(H,'S07 actual door white jamb '+str(x),(x,0,doorH*.5),(.32,.62,doorH),'fff6e0',.018)
box(H,'S07 real wide door upper jamb',(DX,0,doorH+.18),(8.84,.62,.36),'fff6e0',.018)
hinge=st.empty('S07 original wide main door actual inward hinge',(left,-.23,.012),H);hinge.rotation_mode='QUATERNION'
door=tiled(hinge,'S07 real red hinged left door leaf',(2.16,0,doorH*.5),(4.26,.24,doorH-.12),redwood,(2.65,4.2),.018);knob=box(hinge,'S07 actual gold round door handle front',(3.83,-.22,4.58),(.39,.30,.39),'e8b745',0,'ball');box(hinge,'S07 actual outside knob same leaf',(3.83,.22,4.58),(.39,.30,.39),'e8b745',0,'ball')
hingeR=st.empty('S07 exact right inward hinge of broad family entrance',(right,-.23,.012),H);hingeR.rotation_mode='QUATERNION';doorR=tiled(hingeR,'S07 real red hinged right door leaf',(-1.93,0,doorH*.5),(3.80,.24,doorH-.12),redwood,(2.65,4.2),.018)
for y in (-15.16,):
 box(H,'S07 real interior rear wall',(3.5,y,6.30),(41,.32,12.6),'f3eadb',.012)
for x in (-17.16,24.16):box(H,'S07 real interior side wall '+str(x),(x,-7.5,6.3),(.32,15,12.6),'f3eadb',.012)
box(H,'S07 actual main home ceiling',(3.5,-7.5,12.64),(41.4,15.4,.18),'ffffff',0)
box(H,'S07 physical white upper exterior fascia',(3.5,.34,12.55),(41.4,1.70,.58),'fff9ed',.02)
# Low true fence separated from source flying hull: only right lawn boundary.
for x in (16.3,18.8,21.3,23.8):box(H,'S07 true white lawn fence post '+str(x),(x,20.1,.88),(.18,.18,1.80),'ffffff',.01)
for z in (.55,1.35):box(H,'S07 real fence rail '+str(z),(20.05,20.1,z),(7.68,.14,.13),'ffffff',.012)
# Source stair background, actual treads/riser/rail, far from physical actor route.
stairs=[]
for i in range(11):
 x=-6.4-i*.64;z=.31+i*.61
 stairs.append(box(H,'S07 actual white stair riser '+str(i),(x,-11.5,z*.5),(.66,3.8,z),'f9f0e0',.012));stairs.append(tiled(H,'S07 actual warm stair tread '+str(i),(x,-11.5,z+.07),(.74,4.08,.14),oak,(2.0,3.0),.012))
 for y in (-9.61,-13.4):box(H,'S07 white baluster '+str(i)+str(y),(x,y,z+.80),(.12,.12,1.46),'fff7e7',.012)
for y in (-9.61,-13.4):
 rail=st.rod(H,(-6.4,y,1.73),(-12.8,y,7.83),.23,oak,'box');rail.name='S07 real warm handrail '+str(y)
# Simple authored landscape picture on far wall.
pic=box(H,'S07 small frame actual wood',(-9,-14.97,6.0),(2.1,.12,1.50),'70462f',.02);box(H,'S07 authored landscape blue',(-9,-14.89,6.0),(1.84,.022,1.24),'8bc8e8',0);box(H,'S07 authored landscape grass',(-9,-14.875,5.70),(1.84,.022,.62),'86c56c',0);box(H,'S07 authored landscape sun',(-8.52,-14.86,6.23),(.30,.025,.30),'efca48',0,'ball')
# Real modular wall tiles. No hidden intact wall. Each physically exits prior
# opening before muscular Dad crosses plane. Later offscreen / settled debris.
panels=[]
for iz in range(6):
 for ix in range(6):
  a=bx0+(bx1-bx0)*ix/6;z=bx0+(bx1-bx0)*(ix+1)/6;lo=breakH*iz/6;hi=breakH*(iz+1)/6
  o=wall(H,f'S07 actual removable wall tile {ix} {iz}',a+.0015,z-.0015,lo+.0015,hi-.0015);panels.append((o,o.location.copy(),ix,iz))
# Generic physically authored kitchen, laundry, bed in distinct home rooms,
# old house context remains, camera far range isolates actual current location.
K=st.empty('S07 self-built kitchen room',(0,-26,0),H);L=st.empty('S07 self-built laundry room',(22,-25,0),H);BED=st.empty('S07 self-built bedtime room isolated from older classroom',(48,-25,0),H)
def room(P0,title,dim=(17,14,12)):
 x,y,z=dim;floor=tiled(P0,title+' actual wood floor',(0,0,-.10),(x,y,.19),oak,(3.2,5.2))
 box(P0,title+' rear real wall',(0,y*.5,z*.5),(x,.30,z),'f3ebdc',.015)
 box(P0,title+' side real wall',(-x*.5,0,z*.5),(.30,y,z),'f6eee0',.015)
 return floor
kfloor=room(K,'S07 kitchen',(18,15,12));lfloor=room(L,'S07 laundry',(17,14,12));bfloor=room(BED,'S07 bed',(18,16,11))
# Actual open sink depression and physically supporting cabinetry.
# Dad stands local y+1.0 facing −Y, countertop front y−1.3 (actual later fit).
counterZ=3.22;frontY=-2.10;backY=-5.70;sinkX=-.05
for x in (-4.60,4.45):
 box(K,'S07 actual kitchen lower cupboard '+str(x),(x,-3.9,1.55),(5.0,3.55,3.10),'f7f5ec',.03)
 box(K,'S07 source cream cupboard panel '+str(x),(x,frontY+.02,1.55),(4.82,.12,2.90),'e5e0cf',.015)
 for xx in (x-1.25,x+1.25):box(K,'S07 actual cupboard handle '+str(xx),(xx,frontY+.12,1.7),(.26,.13,.10),'745138',.02)
 for z in [3.30]:box(K,'S07 real stone countertop wing '+str(x),(x,-3.9,z),(5.10,3.65,.20),'a69e90',.025)
# Sink has real open gap; front/back rim and actual deep bottom.
box(K,'S07 sink actual front rim',(sinkX,frontY+.04,3.30),(4.35,.32,.20),'aeb2b3',.02)
box(K,'S07 sink actual back rim',(sinkX,backY-.04,3.30),(4.35,.34,.20),'aeb2b3',.02)
box(K,'S07 actual steel sink basin base',(sinkX,-3.9,2.50),(4.23,3.24,.18),'939b9f',.03)
for x in (-2.13,2.04):box(K,'S07 actual basin side '+str(x),(x,-3.9,2.93),(.18,3.20,.72),'9ca7aa',.025)
for y in (-2.25,-5.56):box(K,'S07 actual basin end '+str(y),(sinkX,y,2.93),(4.15,.13,.72),'9ca7aa',.025)
for a,z in [((.2,-5.45,3.38),(.2,-5.45,4.36)),((.2,-5.45,4.36),(.2,-4.80,4.36)),((.2,-4.80,4.36),(.2,-4.80,4.03))]:st.rod(K,a,z,.19,'b4bec2')
# Actual source windows: simple blue outside/pale cream frames, not images.
for x in (-4,3.1):
 box(K,'S07 kitchen actual window '+str(x),(x,7.28,6.45),(4.7,.18,4.5),'9dd2e4',.015);box(K,'S07 kitchen sill '+str(x),(x,7.08,4.13),(5.0,.45,.23),'fff9eb',.025)
 box(K,'S07 kitchen glass center mullion '+str(x),(x,7.08,6.42),(.17,.14,4.53),'fff8eb',0)
# Source washed pale-blue plate, actual rigid shallow shape; no downloaded furniture.
def shallow_plate(P0,n,radius,color):
 vv=[];ff=[];N=40;R=[(0.0,.03),(.52,.045),(.78,.10),(1.0,.20),(.99,.04),(.72,-.035),(0,-.04)]
 for rad0,h in R:
  for i in range(N):a=i*math.tau/N;vv.append((radius*rad0*math.cos(a),radius*rad0*math.sin(a),radius*h))
 for k in range(len(R)-1):
  for i in range(N):ff.append((k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i))
 o=st.mesh(n,vv,ff);o.parent=P0;o.data.materials.append(st.color(color));o.rotation_mode='QUATERNION'
 for ff in o.data.polygons:ff.use_smooth=True
 return o
plate=shallow_plate(K,'S07 unique physical pale blue plate',0.88,'a8d6ef');plate.location=(-.75,-3.85,2.627)
foam=[]
for ii,(x,y,z,diam) in enumerate([(-1.2,-3.55,2.90,.68),(-1.6,-4.16,3.01,.75),(-.65,-3.75,2.94,.55),(.40,-4.8,3.0,.64),(-1.7,-3.8,3.07,.40),(.8,-4.5,3.08,.42),(-.88,-4.65,3.1,.38)]):
 o=box(K,'S07 original authored soap foam bubble '+str(ii),(x,y,z),(diam,diam,diam*.85),'fffff8',0,'ball');o['VFX_only']=True;foam.append(o)
dishes=[]
for i in range(3):
 o=shallow_plate(K,'S07 actual small white dish '+str(i),.52,'fafafa');o.location=(1.24,-4.30,2.615+i*.126);dishes.append(o)
# Real generic wooden laundry table and folded item. Basket later licensed.
ltop=tiled(L,'S07 actual laundry wood tabletop',(0,-3.05,2.78),(10.5,4.2,.20),oak,(3,5),.03)
for x in (-4.6,4.6):
 for y in (-4.66,-1.54):box(L,'S07 actual laundry table support '+str(x)+str(y),(x,y,1.34),(.42,.42,2.68),'8d552b',.025)
box(L,'S07 folded purple cloth actual layers',(3.8,-2.7,2.96),(2.10,1.45,.15),'8061b8',.035)
box(L,'S07 actual laundry rear blue window',(-4.1,6.79,6.15),(4.4,.18,3.7),'a2cfdf',.02)
for zz in (4.40,8.0):box(L,'S07 real laundry window horizontal frame '+str(zz),(-4.1,6.64,zz),(4.60,.22,.18),'fffaf0',.015)
for xx in (-6.30,-1.90):box(L,'S07 real laundry window upright '+str(xx),(xx,6.64,6.20),(.18,.22,3.92),'fffaf0',.015)
for zz in (5.45,7.15):box(L,'S07 real wall shelf '+str(zz),(3.6,6.5,zz),(3.8,.55,.14),'8f552b',.018)
# True physical bed support for original muscular actor. Blanket source later
# sampled from actual body shape, not arbitrary screen overlay.
bedbase=tiled(BED,'S07 actual bed wood frame',(0,0,.60),(8.50,12.4,.80),oak,(3.2,4.5),.04)
for x in (-3.9,3.9):
 for y in (-5.7,5.7):box(BED,'S07 real wooden bed foot '+str(x)+str(y),(x,y,.28),(.40,.48,.56),'70462f',.035)
mattress=box(BED,'S07 actual supported mattress',(0,0,1.24),(8.25,12.15,.50),'fffdf3',.09)
headboard=tiled(BED,'S07 actual wooden head board',(0,6.15,2.1),(8.4,.28,2.60),oak,(4,4),.04)
pillow=box(BED,'S07 real soft white pillow',(0,4.65,1.78),(3.3,2.0,.56),'fffff5',.18)
# Real decorative white curtain folded above headboard in actual bed scene.
for i in range(7):box(BED,'S07 physical white curtain fold '+str(i),(-3.2+i*.28,6.42,4.30),(.40,.25,3.25),'fffef6',.13)
# Licensed actual specialized assets are REQUIRED for full scene, no proxies.
ASSETS={'pink':BASE/'assets/special/pink-soap/pink-bar-of-soap.glb','shoes':BASE/'assets/special/removed-shoes/brown-leather-loafer.glb','basket':BASE/'assets/special/laundry-basket/shopping-basket.glb'}
licensed_assets_available=all(p.exists() for p in ASSETS.values())
PROVISIONAL=bool(os.environ.get('S07_PROVISIONAL_ORIGINAL')) and not licensed_assets_available
props_available=licensed_assets_available or PROVISIONAL
if MODE not in ('early','inspect') and not props_available:raise RuntimeError('Specialty original source assets absent; full scene disabled, only early source construction permitted.')
# Grounded original Tank using actual evaluated original stock sole surfaces.
sp=importlib.util.spec_from_file_location('tankplant',BASE/'audit/tank_plant_solver.py');md=importlib.util.module_from_spec(sp);sp.loader.exec_module(md)
TG=md.TankGroundedPath(b,DAD,SUP);start=w7((DX,3.05,0));TPLAN=TG.plan((start.x,start.y),[(1954,1961,'Left Leg',-42,42,0,0),(1962,1970,'Right Leg',-42,42,0,0),(1971,1980,'Left Leg',-42,30,0,0),(1981,1990,'Right Leg',-30,0,0,rad(-75))])
dadEnd=TG.apply(1990,False);dadBase=V(dadEnd['root']);dadYaw=dadEnd['yaw']
def dreset():
 for o in DB.values():o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
def droot(pos,yaw,pitch=0,roll=0):
 DAD.location=pos;DAD.rotation_mode='QUATERNION';DAD.rotation_quaternion=Q((0,0,1),yaw)@Q((1,0,0),rad(pitch))@Q((0,1,0),rad(roll));b.context.view_layer.update()
def stand_dad(pos,yaw):
 dreset();droot(V(pos),yaw);zmin=min((b.data.objects[k+' | sculpt'].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects[k+' | sculpt'].data.vertices);DAD.location.z+=SUP-zmin;b.context.view_layer.update()
def dpose(k,q):DB[k].rotation_mode='QUATERNION';DB[k].rotation_quaternion=q
def head_pose(yaw=0,pitch=0):dpose('Head',Q((0,1,0),rad(yaw))@Q((1,0,0),rad(pitch)))
def headworld():return DAD.matrix_world@DB['Head'].matrix
def handworld(k):return DAD.matrix_world@DB[k+' Hand'].matrix
def palmD(k):return handworld(k)@V((-.261 if k=='Right' else .261,.270,-.027))
def wrist_raise(k,pitch,inward=0,hand=0):
 # Right inward means local +Z, left inward local −Z; original stock Hand
 # independent q only, no arm length/geometry change.
 sg=1 if k=='Right' else -1;dpose(k+' Arm',Q((0,0,1),rad(sg*inward))@Q((1,0,0),rad(pitch)));dpose(k+' Hand',Q((1,0,0),rad(hand)))
def ground_son(loc,yaw):
 for o in J.values():arm(o,zero)
 A.location=w7((*loc,3));A.rotation_mode='QUATERNION';A.rotation_quaternion=Q((0,0,1),yaw);b.context.view_layer.update();z=min((b.data.objects['Son | '+k].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects['Son | '+k].data.vertices);A.location.z+=SUP-z;b.context.view_layer.update()
sonLoc=(-3.8,-8.45);sonYaw=math.pi/2
def hold_same():
 p['set_held']();b.context.view_layer.update();medal.matrix_world=shoe.matrix_world@awardLocal;medal['carrier']='same unique sole rigid red-gold medal link';b.context.view_layer.update()
def set_same(pos,q,carrier):
 setshoe(pos,q);shoe['carrier']=carrier;b.context.view_layer.update();medal.matrix_world=shoe.matrix_world@awardLocal;medal['carrier']='same unique sole rigid red-gold medal link';b.context.view_layer.update()
def son_hold(f):
 ground_son(sonLoc,sonYaw);face('Son',134 if f>=2089 else 24)
 t=e(f,2089,2099);arm(J['Left Arm'],catchArm);arm(J['Head'],Q((0,0,1),rad(-10))@Q((1,0,0),rad(-7+4*t)));b.context.view_layer.update();hold_same()
# Source actual physical muddy footprints from true planted material points.
marks=[];seen_stances=set();removedMud=[]
for i in range(2):
 o=box(H,'S07 real brown mud oval under removed shoe '+str(i),(DX+(-.83 if i==0 else .83),-5.47,FLOOR+.002),(1.56,1.40,.005),'704327',0,'ball');o['VFX_only']=True;removedMud.append(o)
for ii,r in enumerate(TPLAN.values()):
 if not r['handoff'] or r['stance_id'] in seen_stances:continue
 seen_stances.add(r['stance_id'])
 v=V(r['planned_anchor']);loc=H.matrix_world.inverted_safe()@v
 if loc.y<-.12:
  o=box(H,'S07 actual muddy footprint from true support '+str(ii),(loc.x,loc.y,FLOOR+.001),(1.42,1.75,.003),'704327',0,'ball');o['VFX_only']=True;o['contact_frame']=int(r['frame']);marks.append(o)
# Source comic mark physically follows exact original Head bone; stars nonsolid.
redmark=st.empty('S07 one actual comic forehead accent');redmark.rotation_mode='QUATERNION'
for off,d in [((-.16,.44,.58),(.36,.50,.095)),((-.10,.62,.58),(.27,.40,.09))]:
 o=box(redmark,'S07 non-graphic red source accent',off,d,'f14d57',0,'ball');o['VFX_only']=True
stars=[]
for i in range(4):
 o=box(None,'S07 yellow comic original head orbit '+str(i),(0,0,0),(.32,.12,.52),'ffe52d',0);o['VFX_only']=True;stars.append(o)
mudFX=[]
for i in range(6):
 o=box(None,'S07 white mud emphasis streak '+str(i),(0,0,0),(.10,.10,.72),'ffffff',0);o['VFX_only']=True;mudFX.append(o)
trail=[]
for i in range(4):
 o=box(None,'S07 actual same sole velocity streak '+str(i),(0,0,0),(.10,.10,1.0),'ffffff',0);o['VFX_only']=True;trail.append(o)
# Exact physical source door hinge and true tile release.
def house_pose(f):
 t=e(f,1938,1953);angle=94*t*(1-e(f,1986,1991));hinge.rotation_quaternion=Q((0,0,1),rad(-angle));hingeR.rotation_quaternion=Q((0,0,1),rad(angle))
 for o,rest,ix,iz in panels:
  # Real broken wall pieces first leave facade normal; then move sideways
  # clear of the actual flight opening before any original body crosses.
  if f<=2308:o.location=rest;o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0);continue
  t=e(f,2308,2316);u=e(f,2312,2320);v=e(f,2320,2352);sg=-1 if ix<3 else 1
  targetX=(7.8-.34*(2-ix)-.18*iz) if sg<0 else (21.1+.40*(ix-3)+.19*iz)
  endY=3.1+.7*(iz%3)+.22*ix;endZ=.38
  x=rest.x+(targetX-rest.x)*u;y=(1.65+.17*iz)*t+(endY-(1.65+.17*iz))*v;z=rest.z+(.45+.10*ix)*t+(endZ-rest.z-.45-.10*ix)*v
  o.location=(x,y,z);o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((0,0,1),rad(sg*15*u))@Q((1,0,0),rad((66+4*iz)*v))@Q((0,1,0),rad(sg*12*u))
  if f>=2352:
   b.context.view_layer.update();zz=min((o.matrix_world@vv.co).z for vv in o.data.vertices);o.location.z+=SUP-zz
 for o in marks:hide(o,f<int(o['contact_frame']))
 for o in removedMud:hide(o,f<2365)
 b.context.view_layer.update()
def gait_pose(f):
 dreset();rec=TG.apply(min(max(f,1954),1990),False);phase=rec['stance'];v=rec['stance_pitch'];sw=rec['swing_pitch']
 wrist_raise('Left',8-v*.42,-5,0);wrist_raise('Right',-8+v*.42,-5,0)
 head_pose(3*math.sin((f-1954)*.35),-1)
 face('Dad',32);b.context.view_layer.update();return rec
def dad_boil(f):
 dreset();droot(dadBase,dadYaw);head_pose(0,-3);face('Dad',5)
 # Two original stock joints and genuine head lead. Root remains planted.
 if f<2046:
  t=e(f,1999,2005);g=e(f,2006,2013);wrist_raise('Right',-78*t,26*t,21*t+4*g);wrist_raise('Left',-6, -4,0);head_pose(-7*t+17*g,-3-3*t)
 elif f<2089:
  t=e(f,2067,2076);head_pose(-8*e(f,2046,2056),-5);wrist_raise('Right',-83*t,8*t,-12*t);wrist_raise('Left',-4,-3,0);face('Dad',24)
 elif f<2137:
  t=1-e(f,2091,2100);wrist_raise('Right',-83*t,8*t,-12*t);wrist_raise('Left',-4,-3,0);head_pose(-8,-5);face('Dad',24)
 elif f<2245:
  wrist_raise('Right',-3,-5,0);wrist_raise('Left',-3,-5,0);face('Dad',24)
 else:
  head_pose(-2,3*e(f,2245,2250)-7*e(f,2265,2270));wrist_raise('Left',-6*e(f,2245,2252),-7,0);wrist_raise('Right',-6*e(f,2245,2252),-7,0);face('Dad',102 if f<2266 else 31)
 b.context.view_layer.update()
def son_throw(f):
 son_hold(f);u=e(f,2241,2248);arm(J['Left Arm'],catchArm.slerp(Q((0,0,1),rad(-18))@catchArm,u));b.context.view_layer.update();hold_same()
son_throw(2248);relP=shoe.location.copy();relQ=shoe.matrix_world.to_quaternion().copy();relArm=J['Left Arm'].rotation_quaternion.copy()
# Actual same combined sole/strap/red award geometry moves together.
relVertices=[shoe.matrix_world.inverted_safe()@(o.matrix_world@v.co) for o in (sole,strap,mg) for v in o.data.vertices]
dad_boil(2265);dc=b.data.objects['R6 | Head'];hair=b.data.objects['Pal Hair | 63690008'];hbody=[dc.matrix_world@v.co for v in dc.data.vertices];hv=[o.matrix_world@v.co for o in (dc,hair) for v in o.data.vertices];hc=sum(hbody,V())/len(hbody);hfront=DAD.matrix_world.to_quaternion()@V((0,-1,0));hfront.z=0;hfront.normalize()
hitQbase=Q(hfront,rad(-90))@Q((0,0,1),rad(-75))@Q((1,0,0),rad(95));target=hc+V((0,0,.20))
def _ptree(o):
 vv=[o.matrix_world@v.co for v in o.data.vertices];return vv,BVHTree.FromPolygons(vv,[tuple(p.vertices) for p in o.data.polygons])
hitTargets=[(o,*_ptree(o)) for o in (dc,hair)]
def _hit_probe(p0,q0):
 set_same(p0,q0,'FREE_FLIGHT');ss=[(o,*_ptree(o)) for o in (sole,strap,mg)];best=(1e6,None,None,None,None);allbest=best;cts=0
 for o,a,at in ss:
  for q,z,zt in hitTargets:
   cts+=len(at.overlap(zt))
   for v in a:
    x,n,i,d=zt.find_nearest(v)
    if d is not None:
     y=(d,x-v,o.name,q.name,list(v))
     if d<allbest[0]:allbest=y
     if o in (sole,strap) and d<best[0]:best=y
   for v in z:
    x,n,i,d=at.find_nearest(v)
    if d is not None:
     y=(d,v-x,o.name,q.name,list(x))
     if d<allbest[0]:allbest=y
     if o in (sole,strap) and d<best[0]:best=y
 return best,allbest,cts
chosen=None;hitvariants=[]
for angle in (0,8,-8,16,-16,25,-25):
 q0=Q(hfront,rad(angle))@hitQbase;rvs=[q0@v for v in relVertices];origin=target+hfront*(max(v.dot(hfront) for v in hv)-min(v.dot(hfront) for v in rvs)+.035-target.dot(hfront))
 raw,ab,cts=_hit_probe(origin,q0);assert cts==0
 delta=raw[1]*max(0,1-.008/max(raw[0],.000001));best,allbest,cts=_hit_probe(origin+delta,q0);fraction=1.0
 if cts:
  lo,hi=0.,1.
  for _ in range(11):
   mid=(lo+hi)*.5;p0,q1,n=_hit_probe(origin+delta*mid,q0)
   if n:hi=mid
   else:lo=mid
  fraction=lo;best,allbest,cts=_hit_probe(origin+delta*lo,q0)
 pp=origin+delta*fraction;hitvariants.append(dict(angle=angle,actual_sole_gap=best[0],actual_combined_gap=allbest[0],actual_intersections=cts))
 if cts==0 and (chosen is None or best[0]<chosen[0]):chosen=(best[0],pp,q0,best,allbest,origin,angle)
 if cts==0 and best[0]<=.018:break
assert chosen and chosen[0]<.06,('safe actual sole target fit unavailable',hitvariants)
_,hitP,hitQ,best,ab,origin,angle=chosen;best,ab,cts=_hit_probe(hitP,hitQ);assert cts==0
hitProof=dict(frame=2265,actual_true_sole_surface_gap=best[0],actual_combined_surface_gap=ab[0],actual_intersection_triangles=cts,target=best[3],same_prop=best[2],world_nudge=list(hitP-origin),selected_orientation_delta=angle,actual_tried_variants=hitvariants,actual_source_head_original_rig=cast['original_rig_rest_signature'])
# Same physical award-linked slipper returns continuously to the same
# stationary Son's genuine existing raised stock palm offscreen after hit.
# The source ending shows this same object in his palm; no invented floor
# teleport or alternate prop. During chores the exact hand/award lock holds.
son_hold(2311);returnP=shoe.matrix_world.translation.copy();returnQ=shoe.matrix_world.to_quaternion().copy();returnPin=(shoe.matrix_world@GRIP-pin_now()).length
def cubic(a,b0,c,d,t):return a*(1-t)**3+3*b0*(1-t)**2*t+3*c*(1-t)*t*t+d*t**3
def projectile(f):
 nearP=hitP+hfront*2.4+V((0,0,-.85));reboundQ=Q((0,0,1),rad(40))@Q((0,1,0),rad(75));rbEnd=hitP+hfront*3.3+V((0,0,1.05));nearReturn=returnP+V((1.70,0,1.00))
 if f<=2259:
  t=max(0,min(1,(f-2248)/11));pos=cubic(relP,relP+V((1.65,-.55,3.3)),nearP+hfront*.5+V((0,0,-1.3)),nearP,t);q=relQ.slerp(hitQ,t)@Q((0,1,0),rad(180*math.sin(math.pi*t)))
 elif f<=2265:
  t=(f-2259)/6;pos=cubic(nearP,nearP-hfront*.85,hitP+hfront*.68+V((0,0,-.40)),hitP,t);q=hitQ.copy()
 elif f<=2271:
  t=(f-2265)/6;pos=hitP.lerp(rbEnd,t);q=hitQ.slerp(reboundQ,t)
 elif f<=2295:
  t=(f-2271)/24;pos=cubic(rbEnd,rbEnd+hfront*.8+V((0,0,1.65)),nearReturn+V((1.35,0,1.15)),nearReturn,t);q=reboundQ.slerp(returnQ,t)
 else:
  t=max(0,min(1,(f-2295)/16));pos=cubic(nearReturn,nearReturn+V((-.65,0,-.45)),returnP+V((.45,0,.12)),returnP,t);q=returnQ.copy()
 return pos,q
def headFX(f,spin=True):
 mat=headworld();redmark.matrix_world=mat;hide(redmark,False)
 for o in redmark.children:hide(o,False)
 if spin:
  for i,o in enumerate(stars):
   a=rad(30+90*i)+.17*(f-2266);o.location=mat@V((.82*math.cos(a),.46+.11*math.sin(a),.82*math.sin(a)));o.rotation_mode='QUATERNION';o.rotation_quaternion=mat.to_quaternion()@Q((0,0,1),rad(45)+a*.3);hide(o,False)
# Whole same original Tank source-intended airborne cartoon exit through
# actual cleared wall. Source flight only: no walking float.
dadBaseLocal=H.matrix_world.inverted_safe()@dadBase
flykeys=[(2312,list(dadBaseLocal),dadYaw,0.),(2320,[14.4,-4.50,2.30],0.,0.),(2324,[14.4,-2.40,3.05],0.,-30.),(2333,[14.0,2.20,4.00],rad(35),-82.),(2343,[12.1,7.1,4.55],rad(60),-95.),(2354,[9.8,12.0,3.70],rad(65),-108.),(2364,[7.0,17.7,3.20],rad(65),-122.)]
def flight_dad(f):
 dreset();v=flykeys[0];q=flykeys[-1]
 for a,z in zip(flykeys,flykeys[1:]):
  if a[0]<=f<=z[0]:v=a;q=z;break
 t=e(f,v[0],q[0]);pos=V(v[1]).lerp(V(q[1]),t);yaw=v[2]+(q[2]-v[2])*t;pitch=v[3]+(q[3]-v[3])*t;droot(w7(pos),yaw,pitch)
 u=e(f,2320,2330);wrist_raise('Left',-98*u,-25*u,8*u);wrist_raise('Right',-101*u,-25*u,-8*u);head_pose(0,0);face('Dad',31);b.context.view_layer.update()
 # Exact original body actual lower hull above real lawn/floor during
 # explicit source flight; no walking float or fake actor-scale fix.
 low=min((o.matrix_world@x.co).z for o in DADPART for x in o.data.vertices)
 if low<SUP+.10:DAD.location.z+=SUP+.10-low;b.context.view_layer.update()
 return dict(airborne=True,actual_min_world_z=low,source_world_root=list(DAD.location))
# Reversible source socks use only material indices on exact integrated
# original leg sculpt. No shape cut, deformation or rig edit.
sock=st.color('faf8ef');sockOld={};sockIDs={}
stand_dad(w7((DX,-3.58,.9)),0)
for nm in ('Left Leg | sculpt','Right Leg | sculpt'):
 o=b.data.objects[nm];lo=min((o.matrix_world@v.co).z for v in o.data.vertices);sockOld[nm]=[f.material_index for f in o.data.polygons];o.data.materials.append(sock);ix=len(o.data.materials)-1
 ids=[f.index for f in o.data.polygons if (o.matrix_world@f.center).z<lo+.48];sockIDs[nm]=(ix,ids)
def socks(on):
 for n,(ix,ids) in sockIDs.items():
  o=b.data.objects[n];old=sockOld[n]
  for i in ids:o.data.polygons[i].material_index=ix if on else old[i]
# Physical generic kitchen/cloth/bed detailed actual sources. Specialized
# licensed actual donor mesh attachments are built only if authorized files
# have been downloaded, verified, and present (not proxy geometry).
soap=None;shoes=[];basket=None;cloth=None;blanket=None
if props_available:
 def import_meshes(path,n):
  before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(path));added=set(b.data.objects)-before;mes=[]
  for o in added:
   if o.type=='MESH':mes.append((o.name,o.data.copy(),o.matrix_world.copy()))
  for o in added:b.data.objects.remove(o,do_unlink=True)
  assert mes,(path,n)
  return mes
 def normalized_donor(path,parent,n,ext,material=None,exclude=()):
  if PROVISIONAL:
   ps=importlib.util.spec_from_file_location('provisional_s07',BASE/'audit/provisional_s07_special.py');pm=importlib.util.module_from_spec(ps);ps.loader.exec_module(pm);kind=next(k for k,v in ASSETS.items() if v==path);vv,ff=pm.source_fitted_mesh(kind);lo=[min(v[i] for v in vv) for i in range(3)];hi=[max(v[i] for v in vv) for i in range(3)];vv=[tuple((v[i]-(lo[i]+hi[i])*.5)*ext[i]/(hi[i]-lo[i]) for i in range(3)) for v in vv];root=st.empty(n,(0,0,0),parent);root.rotation_mode='QUATERNION';root['asset_provenance']='PROVISIONAL original procedural source-fitted review only; no donor downloaded';o=st.mesh(n+' | provisional original source-fitted mesh',vv,ff);o.parent=root;o.data.materials.append(material);
   for po in o.data.polygons:po.use_smooth=True
   return root,[o]
  arr=import_meshes(path,n);arr=[x for x in arr if not any(k in x[0].lower() for k in exclude)];assert arr
  vals=[m@v.co for _,me,m in arr for v in me.vertices];lo=[min(v[i] for v in vals) for i in range(3)];hi=[max(v[i] for v in vals) for i in range(3)];ctr=V([(a+b)/2 for a,b in zip(lo,hi)]);scale=[ext[i]/max(.0001,hi[i]-lo[i]) for i in range(3)]
  root=st.empty(n,(0,0,0),parent);root.rotation_mode='QUATERNION';mes=[]
  for name,me,m in arr:
   for v in me.vertices:
    q=m@v.co-ctr;v.co=V(q[i]*scale[i] for i in range(3))
   me.update();o=b.data.objects.new(n+' | '+name,me);S.collection.objects.link(o);o.parent=root
   if material is not None:o.data.materials.clear();o.data.materials.append(material)
   for ma in o.data.materials:
    if ma.use_nodes:
     for nd in ma.node_tree.nodes:
      if nd.type=='TEX_IMAGE' and nd.image and not nd.image.packed_file:nd.image.pack()
   mes.append(o)
  return root,mes
 soap,soapGeo=normalized_donor(ASSETS['pink'],None,'SL.PROP.DAD_PINK_WASH',(.79,.77,.60),st.color('f451b4'));soap['SL_prop_id']='SL.PROP.DAD_PINK_WASH'
 shoeL,shoeLGeo=normalized_donor(ASSETS['shoes'],H,'SL.PROP.REMOVED_DAD_SHOE_L',(.64,1.12,.42),st.color('0e0d0f'));shoeL['SL_prop_id']='SL.PROP.REMOVED_DAD_SHOE_L'
 shoeR=st.empty('SL.PROP.REMOVED_DAD_SHOE_R',(0,0,0),H);shoeR.rotation_mode='QUATERNION';shoeR['SL_prop_id']='SL.PROP.REMOVED_DAD_SHOE_R';shoeRGeo=[]
 for o in shoeLGeo:
  q=b.data.objects.new('SL.PROP.REMOVED_DAD_SHOE_R | mirrored',o.data.copy());S.collection.objects.link(q);q.parent=shoeR;q.scale.x=-1;shoeRGeo.append(q)
 shoes=[(shoeL,shoeLGeo),(shoeR,shoeRGeo)]
 basket,basketGeo=normalized_donor(ASSETS['basket'],L,'S07 actual white open lattice laundry basket',(2.60,1.72,1.05),st.color('f8faf6'),exclude=('handle',))
 basket.location=(-2.75,-2.95,3.40)
 # Physical foldable actual blue cloth mesh; 2 palm boundary vertices
 # pinned to exact stock Hand surfaces during source process.
 vv=[];ff=[];NX=17;NY=11
 for j in range(NY):
  for i in range(NX):vv.append(((i/(NX-1)-.5)*2.1,0,-1.5*j/(NY-1)))
 for j in range(NY-1):
  for i in range(NX-1):
   a=j*NX+i;ff.append((a,a+1,a+NX+1,a+NX))
 cloth=st.mesh('S07 original authored physical blue folding cloth',vv,ff);cloth.data.materials.append(st.color('63b9e4'));cloth['dynamic_cloth']=True
 for vv0 in cloth.data.polygons:vv0.use_smooth=True
 # Bed cover grid actual body surface sampling later per source pose, no
 # full model substitution. Actual near arm stays visible beside cover.
 vv=[];ff=[];BX=19;BY=25
 for j in range(BY):
  for i in range(BX):vv.append(((i/(BX-1)-.5)*7.3,-5.6+j/(BY-1)*9,1.6))
 for j in range(BY-1):
  for i in range(BX-1):
   a=j*BX+i;ff.append((a,a+1,a+BX+1,a+BX))
 blanket=st.mesh('S07 authored physical blue blanket over actual body',vv,ff);blanket.parent=BED;blanket.data.materials.append(st.color('85c4e9'));blanket['dynamic_cloth']=True
 for q in blanket.data.polygons:q.use_smooth=True
# Source time cuts: same Dad exact original object, supported rooms and
# unique authored/authorized small physical objects retained between chores.
def stagepos(P0,q):return P0.matrix_world@V(q)
def place_rest(o,geo,parent,loc,rz=0,top=SUP):
 o.parent=parent;o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((0,0,1),rz);o.location=loc;b.context.view_layer.update();mn=min((m.matrix_world@v.co).z for m in geo for v in m.data.vertices);o.location.z+=top-mn;b.context.view_layer.update()
def keep_prop_rest(f):
 if not props_available:return
 # Physical two removed shoes revealed only in source after-time state.
 # They were integrated black feet in original Tank prior to source cut.
 for i,(o,geo) in enumerate(shoes):
  show=f>=2365
  for m in (o,*geo):hide(m,not show)
  if show:place_rest(o,geo,H,(DX+(-.83 if i==0 else .83),-5.6,.45),rad((-5 if i==0 else 7)),SUP)
 # Real basket + clothes at the self-built laundry table, source room offscreen.
 b.context.view_layer.update();mn=min((o.matrix_world@v.co).z for o in basketGeo for v in o.data.vertices);basket.location.z+=(2.882-mn);b.context.view_layer.update()
 if f<2419 or f>2452:
  place_rest(soap,soapGeo,K,(-4.30,-3.05,3.70),rad(13),3.402)
  plate.rotation_quaternion=Q((1,0,0),0);plate.location=(-.75,-3.85,2.627);b.context.view_layer.update()
 for o in (cloth,blanket):hide(o,True)
def kitchen_pose(f):
 stand_dad(stagepos(K,(0,.65,.9)),0);face('Dad',135);head_pose(2,-6)
 t=math.sin((f-2419)/33*math.tau*1.3);wrist_raise('Left',-42+1.7*t,27,10);wrist_raise('Right',-46+4*t,26,-12+5*t);dpose('Right Hand',Q((0,1,0),rad(-82))@Q((1,0,0),rad(-12+5*t)));b.context.view_layer.update()
 assert soap is not None
 soap.parent=None;hm=handworld('Right');soap.location=hm@V((-.44,.43,-.065));soap.rotation_quaternion=hm.to_quaternion()@Q((0,1,0),rad(18));soap['carrier']='SL.CH.DAD_TANK original Right Hand'
 # Real dish orientation along two distinct physical hands, true left palm
 # anchor/projected contact; preserve actual small pink source silhouette.
 a=palmD('Left');z=palmD('Right');d=V((.72,-.65,.24)).normalized();away=V((-.30,-.95,0));ax=(away-d*away.dot(d)).normalized();u=d.cross(ax).normalized();q=M((ax,u,d)).transposed().to_quaternion();plate.rotation_quaternion=q;plate.location=K.matrix_world.inverted_safe()@(a+ax*.73);plate['carrier']='SL.CH.DAD_TANK original Left Hand'
 b.context.view_layer.update()
 # True stock hand physically holds source pink item; plate support left.
 return dict(pink_carrier='SL.CH.DAD_TANK original Right Hand',pink_local_anchor=list(hm.inverted_safe()@soap.matrix_world.translation),left_plate_pin=((plate.matrix_world@V((-.73,0,0)))-a).length)
def laundry_pose(f):
 stand_dad(stagepos(L,(0,.74,.9)),0);face('Dad',135);head_pose(0,-9);t=math.sin((f-2453)/42*math.tau)
 wrist_raise('Left',-37+2*t,18+1.5*t,12+2*t);wrist_raise('Right',-37-2*t,18-1.5*t,-10-2*t);b.context.view_layer.update()
 a=palmD('Left');z=palmD('Right');iv=L.matrix_world.inverted();al=iv@a;zl=iv@z;NX=17;NY=11;hide(cloth,False)
 for j in range(NY):
  v=j/(NY-1)
  for i in range(NX):
   u=i/(NX-1);p=al.lerp(zl,u);p.y-=.68*v+.18*math.sin(math.pi*v)*math.sin(math.pi*u);p.z-=1.18*v*(.70+.30*math.sin(math.pi*u));p.z+=.12*math.sin(math.pi*u)*math.sin(math.pi*v)*t
   if p.y<-.95:p.z=max(p.z,2.905)
   cloth.data.vertices[j*NX+i].co=L.matrix_world@p
 cloth.data.update();b.context.view_layer.update()
 return dict(cloth_two_palm_pins=[(cloth.matrix_world@cloth.data.vertices[0].co-a).length,(cloth.matrix_world@cloth.data.vertices[NX-1].co-z).length])
bedCache=None
def bed_pose(f):
 global bedCache
 dreset();droot(stagepos(BED,(0,-3.90,2.2)),0,-90);face('Dad',20);head_pose(0,20);wrist_raise('Left',-6,-23,0);wrist_raise('Right',-7,-24,0);b.context.view_layer.update()
 low=min((o.matrix_world@v.co).z for o in DADPART for v in o.data.vertices);DAD.location.z+=1.492-low;b.context.view_layer.update()
 hd=b.data.objects['R6 | Head'];hair=b.data.objects['Pal Hair | 63690008'];headlow=min((o.matrix_world@v.co).z for o in (hd,hair) for v in o.data.vertices);h=max(.01,headlow-1.492);pillow.scale.z=h/.56;pillow.location.z=1.49+h*.5;b.context.view_layer.update()
 hide(blanket,False)
 if bedCache is None:
  # Real body heights queried from all actual current visible sculpt meshes.
  # No hidden dummy actor or cover-over-penetration.
  trees=[]
  for o in DADPART:
   vv=[o.matrix_world@v.co for v in o.data.vertices];trees.append(BVHTree.FromPolygons(vv,[tuple(p.vertices) for p in o.data.polygons]))
  NX=19;NY=25;bedCache=[]
  for j in range(NY):
   y=-5.55+j/(NY-1)*6.60
   for i in range(NX):
    x=(i/(NX-1)-.5)*3.85;hits=[]
    for ox in (-.36,0,.36):
     for oy in (-.36,0,.36):
      p0=stagepos(BED,(x+ox,y+oy,10.0))
      for t in trees:
       p1,n,ix,d=t.ray_cast(p0,V((0,0,-1)),12)
       if p1 is not None:hits.append(p1.z)
    z=max([1.56]+[v+.19 for v in hits]);bedCache.append((x,y,z))
  # Conservative 3x3 upper envelope eliminates torn through-body blanket interpolation.
  old=bedCache;bedCache=[]
  for j in range(NY):
   for i in range(NX):
    xx,yy,zz=old[j*NX+i];adj=[old[jj*NX+ii][2] for jj in range(max(0,j-1),min(NY,j+2)) for ii in range(max(0,i-1),min(NX,i+2))];bedCache.append((xx,yy,max(adj)))
 for v,q in zip(blanket.data.vertices,bedCache):v.co=V(q)
 blanket.data.update();b.context.view_layer.update()
 return dict(actual_mattress_support_min=min((o.matrix_world@v.co).z for o in DADPART for v in o.data.vertices),actual_mattress_top=1.49,actual_head_to_pillow_gap=headlow-(pillow.location.z+.28*pillow.scale.z),actual_torso_mattress_min=min((b.data.objects['Torso | sculpt'].matrix_world@v.co).z for v in b.data.objects['Torso | sculpt'].data.vertices))
state={}
def pose_scene(f):
 assert 1936<=f<=2550;house_pose(f);socks(f>=2365);keep_prop_rest(f)
 for o in stars+mudFX+trail+[redmark,*redmark.children]:hide(o,True)
 state.clear()
 # Exact same Son+linked sole persistent throughout house scene.
 son_hold(f)
 if f<1991:state['gait']=gait_pose(f)
 elif f<2312:dad_boil(f)
 elif f<2365:state['flight']=flight_dad(f)
 elif f<2419:
  assert props_available,'source actual removed shoes required'
  stand_dad(w7((DX,-3.58,.75)),0);face('Dad',135);head_pose(-2,-6)
 elif f<2453:
  assert props_available,'source actual pink washing item required';state['kitchen']=kitchen_pose(f)
 elif f<2496:
  assert props_available,'source actual lattice laundry basket required';state['laundry']=laundry_pose(f)
 else:
  assert props_available,'source actual complete chores required';state['bed']=bed_pose(f)
 # Source same award-linked projectile, no duplicate or hand fake.
 if 2241<=f<=2248:son_throw(f)
 elif f>2248:
  arm(J['Left Arm'],relArm.slerp(zero,e(f,2248,2260)).slerp(catchArm,e(f,2292,2308)));b.context.view_layer.update();pos,q=projectile(min(f,2311));
  if f>=2311:hold_same()
  else:set_same(pos,q,'FREE_FLIGHT')
  if 2250<=f<=2285:
   prev0,_=projectile(max(2248,f-1));v=pos-prev0
   if v.length>.003:
    vv=v.normalized();side=V((-vv.y,vv.x,0));side=side.normalized() if side.length>.001 else V((1,0,0))
    for i,o in enumerate(trail):o.location=pos-vv*(.7+.26*i)+side*((i-1.5)*.28);o.rotation_mode='QUATERNION';o.rotation_quaternion=vv.to_track_quat('Z','Y');o.scale.z=1.8+.14*i;hide(o,False)
 sole.data.materials[0]=mint if 2250<=f<2311 else blue;strap.data.materials[0]=blues if 2249<=f<=2270 or f>=2311 or f<2250 else mints
 if f>=2266:headFX(f,spin=f<=2311)
 if 2141<=f<=2190:
  for i,o in enumerate(mudFX):
   if not marks:continue
   base=marks[i%len(marks)].matrix_world.translation;u=(i%2)*.24;o.location=base+V((-.24+u,.30+.18*(i%3),.43));o.rotation_euler=(rad(25),rad(-26),rad(18));hide(o,False)
 b.context.view_layer.update()
def cv(parent,eye,aim,lens,clip=30,shadows=False,color=(.78,.73,.62)):
 cam.data.clip_end=clip;S.display.shading.light='STUDIO';S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.curvature_ridge_factor=.68;S.display.shading.curvature_valley_factor=.62;S.display.shading.studio_light=SL_NAME;S.display.shading.show_shadows=shadows;S.world.color=color;setcam(stagepos(parent,eye),stagepos(parent,aim),lens);b.context.view_layer.update()
def camera_scene(f):
 d=H.matrix_world.inverted_safe()@DAD.location
 if f<1954:cv(H,(DX+1.25,-13.0,6.35),(DX,0,6.05),18.0,30)
 elif f<1976:cv(H,(DX,-13.5-1.0*e(f,1954,1975),6.25),(d.x,d.y,5.6),21.5,30)
 elif f<1991:
  t=e(f,1976,1990);eye=V((DX,-14.5,6.25)).lerp(V((d.x+5.8,d.y-3.3,6.05)),t);aim=V((d.x,d.y,5.6)).lerp(V((d.x,d.y,6.1)),t);cv(H,eye,aim,20.1+1.8*t,30)
 elif f<2046:
  t=e(f,1991,2045);cv(H,(d.x-6.6,d.y-3.1,5.7),(d.x,d.y,5.85),21.5+1.0*t,30)
 elif f<2089:cv(H,(.35,-14.4,5.9),(.6,-8.2,4.8),12.9,28)
 elif f<2137:
  cv(H,(-.75,-9.05,4.85),(-3.85,-8.45,4.45),23.2+1.0*e(f,2089,2136),25);fit_eye(J['Head'].matrix_world@V((0,-.54,.44)),.52,.39)
 elif f<2191:cv(H,(-1.5,-12.2,3.0),(DX-1.5,-5.7,.22),17.0,24)
 elif f<2245:cv(H,(d.x-4.4,d.y-3.0,2.0),(d.x,d.y,.64),23.6,25)
 elif f<2312:
  cv(H,(d.x-7.0,d.y-3.3,6.7),(d.x,d.y,6.75),21.5+1.1*e(f,2245,2267),27)
 elif f<2365:cv(H,(18.5,24.0,9.0),(11.2,0,6.65),24.0,49,False,(.30,.63,.94))
 elif f<2419:cv(H,(DX,-12.0,5.8),(DX,-3.6,4.65),19.0+2.1*e(f,2365,2418),28)
 elif f<2453:cv(K,(6.3,-3.1,6.8),(0,-.75,5.05),18.2,23)
 elif f<2496:cv(L,(.1,-7.2,6.9),(-.30,.35,5.18),20.8,24)
 else:cv(BED,(-7.6,-2.2,9.1),(0,1.0,1.9),20.5,25)
 b.context.view_layer.update()
def meta(f):
 def mat(o):return [list(r) for r in o.matrix_world]
 return dict(f=f,pts=f/60,actor_ids=['SL.CH.DAD_TANK','SL.CH.SON'],dad_world=mat(DAD),dad_rig_rest_signature=cast['original_rig_rest_signature'],dad_scale=list(DAD.scale),dad_joints={k:[list(r) for r in p0.matrix_basis] for k,p0 in DB.items()},son_world=mat(A),son_joints={k:[list(r) for r in o.matrix_basis] for k,o in J.items()},sole_world=mat(shoe),same_sole_carrier=shoe.get('carrier'),same_sole_palm_pin=(shoe.matrix_world@GRIP-pin_now()).length if str(shoe.get('carrier')).startswith('SL.CH.SON') else None,medal_world=mat(medal),actual_comic_contact_proof=hitProof if f==2265 else None,same_medal_local_delta=max(abs((shoe.matrix_world.inverted_safe()@medal.matrix_world)[i][j]-awardLocal[i][j]) for i in range(4) for j in range(4)),door_world=mat(hinge),door_right_world=mat(hingeR),studio_light_sha256=hashlib.sha256(SL_FILE.read_bytes()).hexdigest(),camera_world=mat(cam),camera_lens=cam.data.lens,source_state=state.copy())
if __name__=='__main__':
 ff=(list(range(1936,2551)) if MODE=='motion' else FARGS or [1936,1947,1953,1954,1961,1970,1980,1990,1991,2006,2021,2045,2046,2075,2089,2096,2101,2137,2160,2191,2245,2251,2264,2265,2266,2278,2307,2312,2318,2324,2333,2343,2354,2364])
 assert props_available or max(ff)<2365,'Early diagnostic only. Licensed source props missing.'
 assert not (PROVISIONAL and MODE=='motion'),'Provisional original prop diagnostic only; no full scene release without asset decision.'
 rr=[]
 for f in ff:
  pose_scene(f);camera_scene(f);rr.append(meta(f));S.render.filepath=str(OUT/f'f{f:05}.png');b.ops.render.render(write_still=True)
 (OUT/'camera_contact.json').write_text(json.dumps(dict(scene='S07',scope='actual current early diagnostic only' if not props_available else ('PROVISIONAL original asset look diagnostics; not licensed or release' if PROVISIONAL else 'current actual native scene'),native_range=[min(ff),max(ff)],frames=rr),indent=2)+'\n')
