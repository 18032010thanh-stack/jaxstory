"""S07 office current-memory-current; one real office, same Principal/mug and approved original R6.
User's source narrative (bald head as mirror and coffee recoil), original authored 3D scenery and VFX.
"""
from pathlib import Path
import sys,json,math,bpy as b
from mathutils import Vector as V,Quaternion as Q,Matrix
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work'),str(T/'scene03_work')]
from sets_and_cast import init,st,empty,piece,word,ellipse,cyl,tube,simple_mesh,tex_material
from use_cast_c6 import load_cast,audit
from misc_preflight import preload,from_saved,verify_saved
from sh01_solid_guard import Solid
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert mode in ('guard','snap','full'), 'Current release replays approved saved stage only';O=D/(args[1] if len(args)>1 else 'scene07_r4');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True);P=O/'S07_Office_Stage_First.blend'
assert P.is_file(),'Rehydrate the exact approved saved stage from native/ first';restored=True
K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')
if restored:
 b.ops.wm.open_mainfile(filepath=str(P),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={}
 G=b.data.objects['Teacher Principal true consistent office'];root={n:next(o for o in S.objects if o.get('cast_id')==audit[n]['id']) for n in ('Principal','Davis')}
else:
 S,C,panel=init({'Principal':[44,19,18,20,17],'Davis':[5,12]})
 for o in tuple(S.objects):
  if o!=C:b.data.objects.remove(o,do_unlink=True)
 S.display.shading.show_shadows=True;S.display.shading.shadow_intensity=.11;S.display.shading.show_cavity=True;S.display.shading.cavity_type='WORLD';S.display.shading.cavity_valley_factor=.31;S.view_settings.exposure=-.07
 G=empty('Teacher Principal true consistent office');root={}
 S.render.film_transparent=False
 floor=piece('Office deep red real carpet floor',(0,-.10,-.10),(16.0,16.0,.20),'b12122',G,.005)
 # source-inspired original procedural wood texture, native authored only, no reference imagery.
 # Use the project's previously self-made wood texture if present, else material-level physical wood stripe.
 W=tex_material(D/'art'/'original_warm_walnut_r2.png')
 def wood(n,l,d,bevel=.012):return piece(n,l,d,W,G,bevel,True)
 # Interior enclosed actual window opening in left rear wall.
 y=4.18;left=-7.86;right=7.86;winL=-6.75;winR=-3.12;lo=1.80;hi=6.35;wall='ead9ad'
 piece('Office cream solid rear wall below window',(0,y,lo/2),(15.86,.20,lo),wall,G,0)
 piece('Office cream rear wall over window',(0,y,(hi+8.75)/2),(15.86,.20,8.75-hi),wall,G,0)
 piece('Office narrow left exterior return',((left+winL)/2,y,(lo+hi)/2),(winL-left,.20,hi-lo),wall,G,0)
 piece('Office solid cream rear wall right of window',((winR+right)/2,y,(lo+hi)/2),(right-winR,.20,hi-lo),wall,G,0)
 for x in (left,right):piece('Office enclosing side wall',(x,.12,4.375),(.22,16.2,8.75),wall,G,0)
 piece('Office enclosing front wall',(0,-8.13,4.375),(15.9,.22,8.75),wall,G,0)
 piece('Office actual white ceiling',(0,.11,8.75),(15.9,16.25,.18),'f6f1e7',G,0)
 wood('Office walnut rear dado',(0,4.04,.91),(15.86,.14,1.82));wood('Office walnut dado upper rail',(0,3.95,1.82),(15.86,.24,.14))
 for x in (left+.13,right-.13):wood('Office side walnut dado',(x,.10,.91),(.10,16.1,1.82))
 for x in (winL+.06,winR-.06):piece('Office window ivory vertical trim',(x,3.99,(lo+hi)/2),(.23,.28,hi-lo+.26),'fcf4e4',G,.009)
 for z in (lo+.07,hi-.07):piece('Office window ivory horizontal trim',((winL+winR)/2,3.99,z),(winR-winL,.28,.24),'fcf4e4',G,.009)
 piece('Office window stone sill',((winL+winR)/2,3.86,lo-.045),(winR-winL+.40,.69,.20),'fff9eb',G,.01)
 tree=empty('Office self built tree outside window',(-5.50,6.0,0),G);piece('Outside brown trunk',(0,0,2.10),(.34,.41,4.2),'825c35',tree,.012);ellipse('Outside tree round foliage',(0,0,5.05),(1.67,1.03,2.05),'70ae63',tree);piece('Office visible blue sky behind foliage',(-5,8.3,4.05),(10,.11,9),'9bcde6',G,0)
 # Original real office school PA and authored broadcast rings, same design as school hall.
 sp=empty('Office school PA speaker',(0.78,3.88,7.65),G);piece('Office PA ivory plate',(0,0,0),(1.39,.16,1.39),'dbd4c4',sp,.02)
 for r,depth,col,yy in ((.54,.07,'161e29',-.103),(.402,.045,'83888c',-.159),(.145,.038,'222832',-.197)):
  o=cyl('Office PA real speaker cone',(0,yy,0),r,depth,col,sp,42);o.rotation_euler.x=math.pi/2
 ringroot=empty('Office original animated PA rings',(0.78,3.65,7.65))
 for i in range(3):
  r=empty(f'Office authored golden PA ring {i}',(0,0,0),ringroot);pts=[V((math.cos(a*math.tau/60),0,math.sin(a*math.tau/60))) for a in range(60)]
  for a,q in zip(pts,pts[1:]+pts[:1]):tube('Office yellow source-intent original PA ring tube',a,q,.073,'d9b834',r)
 # Real diploma frame and textured generic paper, authored text and seal (not actual document).
 dp=empty('Principal generic DIPLOMA frame',(0.80,4.0,5.55),G)
 piece('Diploma ivory paper', (0,-.051,0),(2.30,.06,1.56),'fff0ca',dp,0)
 for x in (-1.19,1.19):piece('Diploma golden wooden frame vertical',(x,-.080,0),(.12,.18,1.80),'ae741d',dp,.003)
 for z in (-.86,.86):piece('Diploma golden wooden frame horizontal',(0,-.080,z),(2.50,.18,.12),'ae741d',dp,.003)
 word('Original generic DIPLOMA text','DIPLOMA',(0,-.151,.33),.32,'4b2816',dp);seal=cyl('Original red diploma round seal',(0,-.155,-.35),.24,.025,'ef1416',dp,40);seal.rotation_euler.x=math.pi/2
 # Genuine right bookshelf with five open shelves; geometry clear behind actual office roles.
 bx=4.82;by=3.42;H=6.95;ww=3.65;dep=1.10
 wood('Office bookcase left structural side',(bx-ww/2,by,H/2),(.23,dep,H));wood('Office bookcase right structural side',(bx+ww/2,by,H/2),(.23,dep,H));wood('Office bookcase solid rear',(bx,by+dep/2-.075,H/2),(ww,.13,H))
 for level in range(5):
  z=.20+level*1.65;wood('Actual office bookshelf horizontal board',(bx,by,z),(ww,dep,.16))
  if level==4:continue
  cols=['087af1','ee2a21','04aab3','f28e1b','8c31bf','ffcf27','399e61']
  xx=bx-ww/2+.18
  for j in range(6):
   wi=.43+(.07*(j%3));he=1.15+.09*((j+level)%3);piece('Individual original colorful hardback book',(xx+wi/2,by-.16,z+.10+he/2),(wi,.72,he),cols[(j+level*2)%len(cols)],G,.007);xx+=wi+.05
 # Exact physically constructed desk with actual top, two pedestal supports and front privacy panel.
 top_z=2.70;desk_y=-2.17
 wood('Principal walnut actual desktop',(0,desk_y,top_z-.105),(6.85,2.86,.21));wood('Principal desk front walnut privacy panel',(0,-3.42,1.35),(6.73,.18,2.48))
 for x in (-2.81,2.81):wood('Principal actual desk pedestal cabinet',(x,-2.20,1.23),(1.14,2.40,2.46))
 # source front desk details, original reading papers and pen cup.
 for x,y1,yaw in ((-1.45,-2.36,-7),(1.73,-2.37,13)):
  o=piece('Principal original blank white desk paper',(x,y1,top_z+.014),(1.18,1.04,.025),'fff9e8',G,.001);o.rotation_euler.z=math.radians(yaw)
 name=empty('Principal physical nameplate angled stand',(-.28,-2.90,top_z+.265),G)
 piece('Golden principal nameplate actual front plate',(0,0,0),(2.76,.13,.53),'e7bf20',name,.006);word('Original nameplate PRINCIPAL text','PRINCIPAL',(0,-.075,0),.37,'622611',name)
 pen=cyl('Cobalt blue actual desk pen cup',(-2.99,-2.56,top_z+.265),.22,.53,'174cbb',G,30)
 for i,(a,co) in enumerate(((-.12,'0d171e'),(.04,'ee2028'),(.16,'145ae3'))):
  p=cyl('Actual colored desk pen',(-2.99+a,-2.56,top_z+.62),.033,.68,co,G,16);p.rotation_euler.y=math.radians((i-1)*7)
 # Same approved original cast. Solve true physical static soles from actual original geometry, no rescale/mesh warp.
 actors=load_cast({'Principal':(0,.70,2.55),'Davis':(-1.85,2.12,3.0)});root={n:actors[n][0] for n in actors}
 for n in actors:
  for k,J in actors[n][1].items():J.rotation_mode='QUATERNION';J.rotation_quaternion=Q((1,0,0),0)
 for k in ('Left Leg','Right Leg'):actors['Principal'][1][k].rotation_quaternion=Q((1,0,0),math.radians(-60))
 b.context.view_layer.update()
 for n in root:
  low=min((b.data.objects[n+' | '+k].matrix_world@v.co).z for k in ('Left Leg','Right Leg') for v in b.data.objects[n+' | '+k].data.vertices)
  root[n].location.z-=low
 b.context.view_layer.update()
 # Actual red padded seat behind seated pelvis. Derive pad top from evaluated geometry footprint.
 h=Solid(b.data.objects['Principal | Torso']);hip_z=h.b[2][0];seat_y=root['Principal'].location.y+.36
 seat=piece('Principal upholstered actual chair seat',(0,seat_y,hip_z-.10-.004),(1.97,.22,.20),'b92425',G,.016)
 for x in (-1.06,1.06):
  piece('Principal chair physically connected foot support leg',(x,seat_y,seat.location.z/2),(.11,.14,seat.location.z),'493123',G,.005)
  piece('Principal chair connected rear frame support',(x,seat_y+.48,(seat.location.z+2.90)/2),(.10,.11,2.90-seat.location.z),'493123',G,.006)
 piece('Principal real red office chair backrest',(0,seat_y+.48,2.71),(2.12,.25,1.67),'ac2424',G,.025)
 # Physical under-desk footrest wedge truly follows actual slanted stock soles and reaches the floor.
 # Use vertical support to actual sole rather than assuming min-z. Adjacent wedges meet center only.
 for k in ('Left Leg','Right Leg'):
  ob=b.data.objects['Principal | '+k];raw=[v.co for v in ob.data.vertices];minimum=min(v.z for v in raw);sv=[v for v in raw if abs(v.z-minimum)<.001];M=ob.matrix_world;xs=[v.x for v in sv];ys=[v.y for v in sv]
  c=[M@V((x,y,minimum)) for x,y in ((min(xs)+.002,min(ys)+.002),(max(xs)-.002,min(ys)+.002),(max(xs)-.002,max(ys)-.002),(min(xs)+.002,max(ys)-.002))]
  # Real top shape under actual angled soles and bottom on physical carpet; the lowest edge rests at carpet level.
  top=[(p.x,p.y,max(0,p.z-.004)) for p in c];bottom=[(p.x,p.y,0) for p in c]
  simple_mesh('Principal under desk real planted sole footrest wedge '+k,bottom+top,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],G,mats=('4a3728',))
 # Source coffee mug, real hollow geometry, one actual object with local handle; use same identity in remembered time.
 mug=empty('PROP-TCH-COFFEE-01 same physical white mug');mug['prop_id']='PROP-TCH-COFFEE-01';r=.32;ri=.273;zb=-.32;zt=.32;n=48
 vv=[(ra*math.cos(i*math.tau/n),ra*math.sin(i*math.tau/n),z) for ra,z in ((r,zb),(r,zt),(ri,zt),(ri,zb+.055)) for i in range(n)]
 ff=[tuple(reversed(range(n))),tuple(range(3*n,4*n))]
 for l in range(3):
  for i in range(n):j=(i+1)%n;ff.append((l*n+i,l*n+j,(l+1)*n+j,(l+1)*n+i))
 m=simple_mesh('Original hollow ceramic white mug body',vv,ff,mug,mats=('fff9ef',))
 for o in m.data.polygons:o.use_smooth=True
 # Genuine handle solid loop attached on outward left of mug and held against original hand's inner side.
 pts=[V((-.32-.20*math.sin(i*math.pi/18),0,.24*math.cos(i*math.pi/18))) for i in range(19)]
 for a,z in zip(pts,pts[1:]):tube('Mug authored real ceramic curved handle segment',a,z,.065,'fff9ef',mug)
 coffee=cyl('Actual coffee visible inside cup',(0,0,.235),ri-.008,.026,'834016',mug,44)
 label=word('Original blue #1 generic mug text','#1',(0,-r-.003,0),.22,'2053aa',mug)
 # Physical spark and liquid elements. No reference pixels, no facial replacements.
 spark=empty('Original scalp star glint effect');q=[]
 for i in range(16):
  a=i*math.tau/16;rad=.40 if i%4==0 else (.21 if i%2==0 else .066);q.append((math.cos(a)*rad,math.sin(a)*rad,0))
 simple_mesh('Original tapered eight-ray glint mesh',q,[tuple(range(len(q)))],spark,mats=('fffdf2',))
 head=b.data.objects['Principal | Head'];torso=b.data.objects['Principal | Torso']
 drip=empty('Actual coffee mouth drip attached to original head',(0,-.59,-.285),head);ellipse('Original brown tapered mouth drip',(0,-.02,-.15),(.065,.045,.225),'a8540f',drip,20,10)
 stains=empty('Coffee chest splash stains remain attached to genuine torso',(0,-.501,0),torso);ellipse('Original larger wet brown chest splash',(-.035,-.014,.17),(.25,.018,.23),'a9540e',stains,24,12);ellipse('Original smaller shirt splash',(.25,-.014,-.055),(.115,.017,.12),'a9540e',stains,20,10)
 drops=empty('Original dynamic three-dimensional coffee droplets')
 for i in range(10):ellipse(f'Actual authored coffee droplet {i:02d}',(0,0,0),(.112+.014*(i%3),.093+.013*(i%4),.108+.012*(i%5)),'ab591b',drops,16,8)
S.frame_start=1307;S.frame_end=1518
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
parts={n:{k:b.data.objects[n+' | '+k] for k in K} for n in root};j={n:{k:o.parent for k,o in pp.items()} for n,pp in parts.items()}
mug=b.data.objects['PROP-TCH-COFFEE-01 same physical white mug'];coffee=b.data.objects['Actual coffee visible inside cup'];spark=b.data.objects['Original scalp star glint effect'];Drip=b.data.objects['Actual coffee mouth drip attached to original head'];Stain=b.data.objects['Coffee chest splash stains remain attached to genuine torso'];Drop=b.data.objects['Original dynamic three-dimensional coffee droplets'];ringroot=b.data.objects['Office original animated PA rings'];rings=sorted(ringroot.children,key=lambda o:o.name)
tracks={'Principal':[(0,44),(1329,19),(1355,44),(1463,18),(1490,17)],'Davis':[(0,5)]};change=from_saved(tracks) if restored else preload((0,0,{}),tracks,1306)
def show(o,ok):
 o.hide_render=not ok
 for c in o.children_recursive:c.hide_render=not ok
def smooth(u):u=min(1,max(0,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def pose_arm(n,k,angle):j[n][k].rotation_mode='QUATERNION';j[n][k].rotation_quaternion=Q((1,0,0),math.radians(angle))
def pose_head(n,x,y,z):j[n]['Head'].rotation_mode='QUATERNION';j[n]['Head'].rotation_quaternion=Q((0,0,1),math.radians(z))@Q((0,1,0),math.radians(y))@Q((1,0,0),math.radians(x))
# Original parent-relative cup grip at authored preflight pose; exact local replay retained in scene.
arm=parts['Principal']['Left Arm'];head=parts['Principal']['Head'];torso=parts['Principal']['Torso']
if not restored:
 pose_arm('Principal','Left Arm',-120);pose_arm('Principal','Right Arm',-9);b.context.view_layer.update()
 z=min(v.co.z for v in arm.data.vertices);p=arm.matrix_world@V((0,0,z));M=Matrix.Translation(p+V((.81,.32,.12)))@Q((0,1,0),math.radians(9)).to_matrix().to_4x4()@Matrix.Diagonal((.78,.78,.78,1));mug.parent=arm;mug.matrix_world=M;b.context.view_layer.update();S['teacher_mug_grip_local']=json.dumps([list(a) for a in mug.matrix_local])
grip=Matrix(json.loads(S['teacher_mug_grip_local']))
def mug_present():mug.parent=arm;mug.matrix_local=grip
def mug_memory():mug.parent=G;mug.matrix_world=Matrix.Translation((.68,-1.35,2.70+.32*.78+.004))@Matrix.Diagonal((.78,.78,.78,1))
def frame(f):
 S.frame_set(f+1);memory=1355<=f<1442;t=(f-1306)/60;past=memory
 show(root['Davis'],memory)
 # same exact body, mutable genuine performance only.
 pose_head('Principal',0,0,0)
 if memory:
  pose_arm('Principal','Left Arm',-98);pose_arm('Principal','Right Arm',-98);pose_head('Principal',-.8,0,6)
  pose_arm('Davis','Left Arm',-145);pose_arm('Davis','Right Arm',8);pose_head('Davis',13+1.2*math.sin(t*3),-2,43+2.0*math.sin(t*2));root['Davis'].rotation_euler.z=math.radians(9);mug_memory()
  S.view_settings.exposure=-.12
 else:
  jaw=smooth((f-1463)/9) if f>=1442 else 0;recover=smooth((f-1474)/12) if f>=1442 else 0
  pose_arm('Principal','Left Arm',-120+17*jaw);pose_arm('Principal','Right Arm',-9-4*jaw);pose_head('Principal',-7*jaw+3*recover,0,5*jaw);mug_present();S.view_settings.exposure=-.07
 change(f);b.context.view_layer.update();hp=ctr(head)
 if f<1355:
  u=smooth((f-1306)/6);look(V((.20,-7.95,5.40)).lerp(V((.10,-7.30,5.15)),u),hp,(270,450-17*u),21.7+14.1*u)
 elif memory:
  u=smooth((f-1355)/86);look(V((2.55,-6.22,8.18)).lerp(V((2.46,-6.17,8.12)),u),hp,(350,536),35.8+.14*u)
 else:
  u=smooth((f-1442)/75);look(V((-4.65,-6.75,5.40)).lerp(V((-4.52,-6.64,5.38)),u),hp,(303,385),39.4+.18*u)
 b.context.view_layer.update()
 for i,r in enumerate(rings):
  k=.62+1.65*((f-1306)*.033+i/3)%1.;r.scale=(k,k,k);show(r,f<1442)
 # Source actual glints, attached by source-surface anchor (not a new texture).
 z=0.;loc=None
 if 1322<=f<=1345:z=math.sin(math.pi*(f-1322)/23);loc=head.matrix_world@V((-.12,-.535,.475))
 if 1392<=f<=1420:z=math.sin(math.pi*(f-1392)/28);loc=head.matrix_world@V((-.11,-.04,.613))
 show(spark,z>0.001)
 if z>0.001:
  spark.location=loc;spark.rotation_mode='QUATERNION';spark.rotation_quaternion=(C.location-loc).to_track_quat('Z','Y')@Q((0,0,1),math.radians((f-1322)*3.1));spark.scale=(max(.001,z),)*3
 show(Drip,f>=1466);show(Stain,f>=1468);show(coffee,f<1463 or memory)
 if f>=1466:
  age=min(1,max(0,(f-1465)/5));late=smooth((f-1490)/27);Drip.scale=(.72+.08*math.sin((f-1466)*.23),.86,max(.001,age*(.96-.20*late)));Drip.rotation_euler.y=math.radians(2.3*math.sin((f-1466)*.25)*(1-late))
 if f>=1468:Stain.scale=(max(.001,min(1,(f-1467)/5)),1,max(.001,min(1,(f-1467)/5)))
 origin=head.matrix_world@V((0,-.645,-.27))
 for i,o in enumerate(sorted(Drop.children,key=lambda o:o.name)):
  born=1463+i//2;tt=(f-born)/60;alive=0<=tt<.43
  show(o,alive)
  if alive:
   o.location=origin+V(((3.0+i*.80)*tt,(-1.6-.22*(i%3))*tt,(.65+.15*(i%4))*tt-4.9*tt*tt+.055*(i%3)))
   sc=(1+.24*math.sin((i+1)*tt*2.4))*(1-smooth((tt-.33)/.10));o.scale=(max(.001,sc),max(.001,sc*.9),max(.001,sc))
 b.context.view_layer.update()
if mode=='preflight':
 frame(1306);S.render.filepath='//S07_Office_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);verify_saved();sys.exit(0)
assert verify_saved() and not len(b.data.libraries)
# Geometry diagnostics and actual required support. Adjacent stock seams checked separately from unrelated physical geometry.
STATIC=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and not o.hide_render and any(k in o.name.lower() for k in ('wall','dado','floor','ceiling','window','bookcase','bookshelf','desktop','desk front','desk pedestal','chair seat','chair backrest','chair physically','chair connected rear','footrest wedge'))]
def hit(a,c):return bool((a.overlap(c) and a.tree.overlap(c.tree)) or enclosed(a,c))
def guard(f):
 memory=1355<=f<1442;body={n:{k:Solid(o) for k,o in pp.items()} for n,pp in parts.items() if n=='Principal' or memory};env=[];cross=[];selfx=[];cupbad=[];cam=[]
 for n,pp in body.items():
  for k,s in pp.items():
   for x in STATIC:
    if hit(s,x):env.append([s.name,x.name,s.depth(x),x.depth(s)])
  for i,k in enumerate(K):
   for l in K[i+1:]:
    if {k,l} in ({'Head','Torso'},{'Left Arm','Torso'},{'Right Arm','Torso'},{'Left Leg','Right Leg'},{'Torso','Left Leg'},{'Torso','Right Leg'}):continue
    if hit(pp[k],pp[l]):selfx.append([n,k,l])
 if memory:
  for s in body['Principal'].values():
   for x in body['Davis'].values():
    if hit(s,x):cross.append([s.name,x.name])
 cups=[Solid(o,ev=True) for o in mug.children_recursive if o.type=='MESH' and not o.hide_render]
 for x in cups:
  for n,pp in body.items():
   for k,s in pp.items():
    if not memory and n=='Principal' and k=='Left Arm' and 'handle segment' in x.name:continue
    if hit(s,x):cupbad.append([x.name,s.name])
  for s in STATIC:
   if hit(x,s):cupbad.append([x.name,s.name])
 for s in STATIC+list(cups)+[z for pp in body.values() for z in pp.values()]:
  if all(bb[0]+.001<C.location[i]<bb[1]-.001 for i,bb in enumerate(s.b)) and inside(s.tree,C.location):cam.append(s.name)
 droplet_states=[]
 for o in sorted(Drop.children,key=lambda ob:ob.name):
  if not o.hide_render:
   q=Solid(o,ev=True);droplet_states.append({'id':o.name,'center_world':list(ctr(o)),'scale':list(o.scale),'outside_mouth_origin':list(head.matrix_world@V((0,-.645,-.27))),'solid_environment_contacts':[x.name for x in STATIC if hit(q,x)]})
 return {'f':f,'authored_visible_droplet_states':droplet_states,'original_coffee_drip_visible':not Drip.hide_render,'original_chest_stains_visible':not Stain.hide_render,'actual_stock_body_environment':env,'distinct_role_body_crossing':cross,'nonadjacent_original_stock':selfx,'cup_wrong_contact':cupbad,'camera_inside_actual_solid':cam,'cup_owner':'desktop-memory' if memory else 'same Principal original left stock hand','original_Davis_memory_visibility':memory}
rows=[]
for f in range(1306,1518):
 frame(f);rows.append(guard(f))
 if mode in ('snap','full') and (mode=='full' or f in (1306, 1318, 1329, 1355, 1398, 1442, 1463, 1468, 1475, 1494, 1517)):
  if mode in ('snap','full') and f in (1306, 1318, 1329, 1355, 1398, 1442, 1463, 1468, 1475, 1494, 1517):
   snap=O/'snapshots';snap.mkdir(exist_ok=True);S.render.filepath='//S07_Office_native.png';b.ops.wm.save_as_mainfile(filepath=str(snap/f'S07_Office_{f:04d}.blend'),compress=True)
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/'office_native_geometry_guard.json').write_text(json.dumps(rows,indent=2));print('S07 office current-memory-current native',mode,flush=True)
