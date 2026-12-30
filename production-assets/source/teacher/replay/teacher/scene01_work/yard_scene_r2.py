"""Scene S01 shared exterior block F109–239. Same C6 identities, locally modeled source school.
No shot-level approval, one narrative scene. Stylized cartoon wordplay only."""
from pathlib import Path
import sys,json,math,random
import bpy as b,bmesh
from mathutils import Vector as V,Quaternion as Q,Matrix
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;T=D.parent;sys.path.insert(0,str(T));sys.path.insert(0,str(D))
import sets_and_cast as kit
from sets_and_cast import init,face,st,empty,piece,word,ellipse,cyl,tube,simple_mesh,tex_material
from use_cast_c6 import load_cast,authentic_faces
from sh01_solid_guard import Solid
from containment import enclosed
args=sys.argv[sys.argv.index('--')+1:];mode=args[0] if args else 'keys';variant=args[1] if len(args)>1 else 'scene01_v1'
O=D/variant; O.mkdir(exist_ok=True); native=O/'native';native.mkdir(exist_ok=True)
S,C,panel=init({'Davis':[24,118,27]})
# Purge old hidden donor animation drivers and all their proxies as in corrected interior.
for o in tuple(b.context.scene.objects):
 if o!=C:b.data.objects.remove(o,do_unlink=True)
S.frame_start=110;S.frame_end=240
stl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO')
S.display.shading.studio_light=stl.name; S.view_settings.exposure=-.07
S.display.shading.background_type='WORLD';S.world.color=(.41,.65,.84)
S.display.shading.show_shadows=True;S.display.shading.shadow_intensity=.095
S.display.shading.show_cavity=True;S.display.shading.cavity_type='WORLD';S.display.shading.cavity_valley_factor=.26
G=empty('S01 Westview hand-built exterior')
art=T/'exterior_art_r2';rng=random.Random(8973)
M=json.loads((D/'yard_fit_solution_level.json').read_text())['physical']; optics=json.loads((D/'yard_fit_native_camera_level.json').read_text())
BX,BY,DW,DT,SW,SH,ST,ROOF=(M[k] for k in ('school_x','school_y','door_w','door_top','sign_w','sign_h','sign_top','roof'))
PAT=.36; FRONT=M['front_y']+2.25; OFF=M['crowd_x_offset']+.07; AP=FRONT-.90; wallfront=BY+.46; rolls=json.loads((D/'yard_roll_fit_native_r2.json').read_text())

# UV grid in world metres, texture images authored locally. Separate school patio, front walk and lawn.
def plane(n,xb,yb,z,c,tile=.34):
 x0,x1=xb;y0,y1=yb
 o=simple_mesh(n,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],G,mats=(tex_material(art/(c+'.jpg')),))
 uv=o.data.uv_layers.new(name='Exterior metre scale')
 for i,p in enumerate(o.data.vertices):uv.data[i].uv=(p.co.x*tile,p.co.y*tile)
 return o
# A level source-like green schoolyard. The low physical apron starts behind the source tableau, not a large gray ramp.
plane('Mixed green grass',(-45,45),(-60,23),.006,'lawn',.52)
px=M['fire_x'];walk=plane('Main pathway pale warm concrete',(px-2.85,px+2.85),(-56,AP),.024,'walk',.33)
piece('School low apron with connected surface',(0,(AP+BY+.6)/2,PAT/2),(60,BY+.6-AP,PAT),'d0cdcb',G,.006)
# A narrow slight rise against school apron, source gray band, no forecourt wall blocking grass.
simple_mesh('Narrow flush apron transition',[(-30,AP-.24,.025),(30,AP-.24,.025),(30,AP,PAT),(-30,AP,PAT)],[(0,1,2,3)],G,mats=('c3c1bd',))
piece('School concrete perimeter band',(0,BY+.08,PAT+.34),(62,.40,.68),'b9b6ae',G,.006)
piece('Mortar academy backing',(0,wallfront+.32,ROOF/2),(64,.40,ROOF),'cda996',G,0)
# Exact source optical fit uses a single coherent physical doorway and two courses of windows.
w_open=[]
for off in (-20.7,-11.05,11.05,20.7,30.25):
 x=BX+off; ww=3.80 if abs(off)<13 else 3.72
 w_open.append((x-ww/2,x+ww/2,PAT+2.55,DT-1.15))
 w_open.append((x-ww/2,x+ww/2,ST+.42,ST+5.65))
w_open.append((BX-DW/2,BX+DW/2,PAT+.43,DT))
BR_V=[];BR_F=[];BR_I=[]
for j in range(math.ceil((ROOF-.45)/.45)):
 z=.45+j*.45
 for i in range(-35,36):
  x=i*.93+(.465 if j%2 else 0)
  if any(a-.10<x<bb+.10 and zz-.17<z<ww+.10 for a,bb,zz,ww in w_open):continue
  k=len(BR_V);ry=wallfront+rng.uniform(-.004,.004);h=rng.uniform(.416,.426);w=rng.uniform(.889,.904)
  BR_V.extend([(x-w/2,ry,z),(x+w/2,ry,z),(x+w/2,ry,z+h),(x-w/2,ry,z+h)])
  BR_F.append((k,k+1,k+2,k+3));BR_I.append(rng.randrange(6))
wall=simple_mesh('Westview authored clean horizontal brick courses',BR_V,BR_F,G,mats=tuple(tex_material(art/f'brick{i}.jpg') for i in range(6)),ids=BR_I)
uv=wall.data.uv_layers.new(name='Brick faces')
for p in wall.data.polygons:
 for n,l in enumerate(p.loop_indices):uv.data[l].uv=((0,0),(1,0),(1,1),(0,1))[n]
for xa,xb,za,zb in w_open:
 x=(xa+xb)/2;z=(za+zb)/2;w=xb-xa;h=zb-za;entry=abs(x-BX)<.1
 piece('White entry surround' if entry else 'Window ivory jamb',(x,BY+.04,z),(w,.31,h),'f6f4eb',G,.018)
 innerw=w-(1.38 if entry else .24);innerh=h-(1.31 if entry else .26)
 piece('Dark blue doorway reveal' if entry else 'Window glazing reveal',(x,BY-.154,z-.08 if entry else z),(innerw,.14,innerh),'122439' if entry else 'b8c6c9',G,.009)
 for i in (-1,1):
  piece('Blue entry pane' if entry else 'Pale blue window pane',(x+i*.244*innerw,BY-.24,z-.08 if entry else z),(innerw*.447,.05,innerh-.15),'a7cbdc' if entry else 'c5dce1',G,.003)
  if entry:piece('Door silver vertical pull',(x+i*.28,BY-.289,z-.22),(.11,.08,innerh*.14),'cdd2d0',G,.01)
 if not entry:piece('White stone sill',(x,BY-.14,za+.035),(w+.3,.40,.13),'eee8df',G,.005)
# Source sign and warm yellow legible letters, actual 3D text, no reference bitmap.
piece('Westview cream separator band',(0,BY+.08,ST-SH-.42),(63,.42,.26),'f6f2e8',G,.008)
piece('Westview upper fascia band',(0,BY+.06,ROOF-1.67),(63,.40,.52),'e8e6df',G,.008)
piece('Westview blue marquee',(BX,BY,ST-SH/2),(SW,.32,SH),'17358e',G,.023)
typeob=word('School name','WESTVIEW HIGH SCHOOL',(BX,BY-.18,ST-SH/2-.015),SH*.59,'ffed4c',G)
b.context.view_layer.update();typeob.scale.x*=SW*.89/max(typeob.dimensions.x,.1)
for xx in (BX-SW/2+.1,BX+SW/2-.1):
 for c,rr,depth,y in [('ecebe1',.91,.14,BY-.12),('172632',.79,.075,BY-.232)]:
  p=cyl('School round dark emblem', (xx,y,ST+.63),rr,depth,c,G,40);p.rotation_euler.x=math.pi/2
piece('Roof bright parapet top',(0,BY+.45,ROOF),(64,.92,.23),'e6e7dd',G,.012)
# Tiny source roof bird decorations are locally authored, no new assets.
for i,x in enumerate((BX-11.0,BX-8.1,BX-5.2,BX+5.6,BX+8.5,BX+11.4)):
 h=empty('School roof bird graphic',(x,BY+.10,ROOF+.10),G)
 ellipse('Bird round body',(0,0,.29),(.33,.19,.24),'788c9d',h,12,8)
 ellipse('Bird head',(0,-.17,.56),(.17,.16,.17),'97a5ab',h,12,8)
 ellipse('Bird tiny golden beak',(0,-.31,.55),(.081,.124,.046),'d7a338',h,8,5)
 for a in (-1,1):ellipse('Bird wing',(a*.23,0,.30),(.43,.12,.08),'667d8b',h,12,8)
def convex_ellipse(*args,**kw):
 ob=ellipse(*args,**kw);bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update();return ob
# Prerendered theatrical cartoon shape, no dynamic or realistic combustion.
FX=empty('Source comic yellow shape',(M['fire_x'],M['fire_y'],.023),G);FX.scale=(M['fire_scale'],)*3
for i in range(10):
 a=i/10*math.tau
 if i==0:a+=.06
 x,y=.85*math.sin(a),.66*math.cos(a)
 co=rng.choice(['807065','938074','9d887c','8b7b73','a99a90'])
 e=convex_ellipse('Cartoon pebbled ring',(x,y,.110),(rng.uniform(.221,.253),rng.uniform(.185,.243),rng.uniform(.121,.153)),co,FX,28,15)
 e.rotation_euler.z=a
for j in range(6):
 a=j/6*math.tau+.13
 lg=tube('Cartoon decorative wood shape',(.61*math.sin(a),.45*math.cos(a),.13),(.16*math.sin(a),.12*math.cos(a),.65),.088,'994521',FX)
 lg.data.materials.append(st.color('6c3b1a'))
 for k,p in enumerate(lg.data.polygons):
  p.material_index=1 if k%3==0 else 0
fls=[]
for j,(x,y,z,r,w,h,cy,rot) in enumerate([
 (-.31,-.074,.407,.225,.166,.328,'ffc612',-18),(.327,.02,.410,.224,.175,.328,'ffb909',14),
 (-.06,.093,.474,.289,.194,.409,'ffe306',-7),(.113,-.184,.382,.253,.138,.329,'fff009',5),
 (-.145,-.153,.416,.188,.110,.281,'fff600',-22),(-.077,.05,.612,.131,.115,.292,'fff113',-18),
 (.316,.07,.494,.146,.120,.239,'ffdb09',15)]):
 ob=convex_ellipse('Solid paperlike flame lobe',(x,y,z),(r,w,h),cy,FX,16,10)
 ob.rotation_euler.y=math.radians(rot)
 fls.append((ob,z,rot))
# Use mock A silhouette as an existing cartoon object/cutaway; non-functional.
obj=empty('Cartoon silhouette group',(0,0,0),G)
def beam(n,a,e,th,w,c,par):
 a,e=V(a),V(e); p=piece(n,(a+e)/2,(w,th,(e-a).length),c,par,.018)
 p.rotation_euler=(e-a).to_track_quat('Z','Y').to_euler()
 return p
for x in (-5.47,2.53):
 for sign in (-1,1):
  yy=.27+1.05*sign
  support=.035 if yy<AP-.24 else PAT+.01
  beam('Flat painted A panel',(x-.49*sign,yy,support),(x,.27,4.22),.163,.22,'211b25',obj)
 beam('A mid brace',(x+.22,-.21,2.37),(x-.22,.75,2.37),.127,.157,'28212a',obj)
rail=tube('Graphic dark long beam',(-5.93,.267,4.20),(3.04,.267,4.20),.087,'292327',obj)
piece('Source red graphic beam-end accent',(-5.80,.267,4.20),(.40,.34,.42),'ed1e25',obj,.01)

# The literal-roast cutaway places Davis sideways, as comic imagery, not a new cast model.
Roll=empty('Davis cartoon cutaway roll',(-.99,-.10,4.22),G)
Turn=empty('Davis original stock body turned sideways',(0,0,0),Roll);Turn.rotation_euler.y=math.pi/2
front=['LeftStudent','BlondDark','CatBlack','Lead','Nerd','Sport']
rear=['Redhead','Brunette','BlondWhite','AuburnPlaid','Orange','SkyBlue']
locations={'Davis':(0,0,0)}
scale={'LeftStudent':.87,'BlondDark':.88,'CatBlack':.91,'Lead':.91,'Nerd':.95,'Sport':.95,
       'Redhead':.87,'Brunette':.86,'BlondWhite':.88,'AuburnPlaid':.90,'Orange':.87,'SkyBlue':.90}
for i,n in enumerate(front):locations[n]=((i-2.5)*3.88-1.8+OFF,FRONT,3*scale[n]+PAT)
for i,n in enumerate(rear):locations[n]=((i-2.5)*3.88+.21+OFF,FRONT+1.77,3*scale[n]+PAT)
roles=load_cast(locations);Davis,j=roles['Davis'];Davis.parent=Turn
# Source only shows light gold accents crossing the illustration; simple flat decorative strips.
for z in (.55,-1.96):
 piece('Gold illustration band front',(0,-.565,z),(3.19 if z>0 else 2.03,.037,.092),'bd8c3f',Turn,.011)
 for a in (-1,1):
  w=1.596 if z>0 else 1.017
  piece('Gold illustration band side',(a*w,-.045,z),(.057,1.069,.092),'bd8c3f',Turn,.009)
# Source keeps every student identity and different expression; only the reverse reveal shows entire crowd.
states={'Davis':[(0,24),(142,118),(152,27)],
 'Lead':[(0,133),(194,18)],'Orange':[(0,77),(193,18)],'Redhead':[(0,77),(191,18)],
 'Brunette':[(0,133),(197,102)],'LeftStudent':[(0,75),(192,102)],
 'Sport':[(0,133),(198,102)],'BlondDark':[(0,31),(202,25)],'BlondWhite':[(0,31),(203,25)],
 'Nerd':[(0,77),(201,18)],'CatBlack':[(0,98)],'AuburnPlaid':[(0,25)],'SkyBlue':[(0,25)]}
c6=authentic_faces(panel,states)
def interp(keys,f):
 if f<=keys[0][0]:return keys[0][1]
 if f>=keys[-1][0]:return keys[-1][1]
 for (a,va),(n,vn) in zip(keys,keys[1:]):
  if a<=f<=n:
   u=(f-a)/(n-a);u=u*u*(3-2*u)
   return va*(1-u)+vn*u
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens*(1-.052*(1-interp([(179,0),(190,.40),(198,1)],f))) if f>=179 else lens;C.rotation_mode='QUATERNION'
 q=(P-E).to_track_quat('-Z','Y');d=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized()
 C.rotation_quaternion=q@d.rotation_difference(V((0,0,-1)))
def set_frame(f):
 S.frame_set(f+1)
 # Same literal cutaway, separate deliberate reaction reveal at f179.
 roll=rolls[str(f)]
 Roll.rotation_euler.x=math.radians(roll)
 j['Head'].rotation_euler.z=math.radians(interp([(109,8),(125,3),(137,-4),(143,-1),(153,3),(178,5),(239,2)],f))
 j['Head'].rotation_euler.x=math.radians(interp([(109,-10),(121,-8),(138,-1),(151,2),(178,7),(239,3)],f))
 for k,(o,z,rot) in enumerate(fls):
  u=(f-109)*.23+k*.8
  o.scale.z=1+.052*math.sin(u);o.scale.x=1+.03*math.cos(u)
  o.location.z=z+.017*math.sin(u);o.rotation_euler.y=math.radians(rot+4.9*math.sin(u))
 for i,n in enumerate(front+rear):
  root,p=roles[n]; visible=f>=179
  root.hide_render=not visible
  for ob in root.children_recursive:ob.hide_render=not visible
  root.rotation_euler.z=math.radians(-3.5+((i*5)%9)-4)
  if visible:
   phase=interp([(179,0),(185+i%5,0),(194+i%7,1),(214,1),(239,.8)],f)
   p['Head'].rotation_euler.x=math.radians((-5+(i%3)*2)*phase)
   p['Head'].rotation_euler.z=math.radians(((-1)**i)*(3+i%4)*phase)
   for k,side in enumerate(('Left Arm','Right Arm')):
    p[side].rotation_euler.x=math.radians(-3-(i*7+k*3)%9*phase)
 else:pass
 b.context.view_layer.update()
 # Native camera fits use actual source PTS keys and a smooth non-overshooting spline in each camera segment.
 x,y,z,yaw,pitch,roll,lens=optics[str(f)]
 cp=math.cos(pitch);sp=math.sin(pitch);cy=math.cos(yaw);sy=math.sin(yaw)
 right=V((cy,-sy,0));forw=V((sy*cp,cy*cp,sp));up=right.cross(forw)
 r=right*math.cos(roll)+up*math.sin(roll);u=up*math.cos(roll)-right*math.sin(roll)
 C.location=(x,y,z);C.data.lens=lens*(1-.052*(1-interp([(179,0),(190,.40),(198,1)],f))) if f>=179 else lens;C.rotation_mode='QUATERNION';C.rotation_quaternion=Matrix((r,u,-forw)).transposed().to_quaternion()
 c6(f)
 b.context.view_layer.update()
 return roll
# Exterior physical guard: source crowd must not interpenetrate other roles or school,
# school hard surfaces/floor and deliberate decorative cartoon contacts are differentiated.
def guard_frame(f):
 vis=['Davis']+((front+rear) if f>=179 else [])
 parts={n:[Solid(b.data.objects[n+' | '+k]) for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')] for n in vis}
 cross=[];env=[];floor={};contained=[]
 for i,n in enumerate(vis):
  for nn in vis[i+1:]:
   for a in parts[n]:
    for c in parts[nn]:
     if a.overlap(c) and a.tree.overlap(c.tree):cross.append([a.name,c.name])
     elif enclosed(a,c):contained.append([a.name,c.name])
  floor[n]=min(p.b[2][0] for p in parts[n])
  for a in parts[n]:
   # Real school wall's front face y=5.9; all source pupils and Davis remain safely exterior.
   if a.b[1][1]>BY-.3:env.append([a.name,'school wall clearance',a.b[1][1]])
   if a.b[2][0]<(-.003 if n=='Davis' else PAT-.003):env.append([a.name,'below assigned ground/patio',a.b[2][0]])
 return {'f':f,'cross_roles':cross,'fully_enclosed':contained,'environment':env,'minimum_mesh_z':floor,'cartoon_band_prop_contact':'intentional source illustration, no environment invasion'}
frames=range(109,240) if mode in ('full','guard') else [109,117,152,178,179,189,198,209,218,239] if mode!='snap' else [109,152,179,239]
rec=[];gg=[]
for f in frames:
 roll=set_frame(f)
 rec.append({'f':f,'pts':f/60,'camera':list(C.location),'lens':C.data.lens,'roll':roll,'visible_cast':13 if f>=179 else 1})
 if mode=='guard':gg.append(guard_frame(f))
 elif mode=='snap':
  for im in b.data.images:
   if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
    try:im.pack()
    except RuntimeError:pass
  out=O/'snapshots';out.mkdir(exist_ok=True);S.render.filepath='//S01_native.png'
  b.ops.wm.save_as_mainfile(filepath=str(out/f'S01_Yard_{f:04d}.blend'),compress=True)
 else:
  S.render.filepath=str(native/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
if mode=='guard':(O/'yard_geometry_guard.json').write_text(json.dumps(gg,indent=2))
(O/f'yard_{mode}_poses.json').write_text(json.dumps(rec,indent=2))
print('Scene S01 yard',mode,list(frames))
