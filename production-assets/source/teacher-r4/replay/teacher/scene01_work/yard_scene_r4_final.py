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
# Original, genuinely animated 3D stylized fire VFX. Shapes rise and taper rather than opaque ellipsoids.
# Model scene only; no practical fire mechanism. Daylight fire remains confined to the source ring.
def flame_mat(name,colors,strength,outer=False):
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*colors[1][1][:3],1);n=m.node_tree.nodes;l=m.node_tree.links;n.clear();o=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');r=n.new('ShaderNodeValToRGB');
 first=r.color_ramp.elements[0];first.position=colors[0][0];first.color=colors[0][1]
 last=r.color_ramp.elements[1];last.position=colors[-1][0];last.color=colors[-1][1]
 for pos,col in colors[1:-1]:r.color_ramp.elements.new(pos).color=col
 attr=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(attr.outputs['UV'],sep.inputs[0]);l.new(sep.outputs['Y'],r.inputs[0]);l.new(r.outputs[0],em.inputs['Color']);em.inputs['Strength'].default_value=strength
 if not outer:l.new(em.outputs[0],o.inputs['Surface'])
 else:
  trans=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');alph=n.new('ShaderNodeValToRGB');alph.color_ramp.elements[0].position=.04;alph.color_ramp.elements[0].color=(.92,.92,.92,1);alph.color_ramp.elements[1].position=1.0;alph.color_ramp.elements[1].color=(.21,.21,.21,1);l.new(sep.outputs['Y'],alph.inputs[0]);l.new(alph.outputs[0],mix.inputs[0]);l.new(trans.outputs[0],mix.inputs[1]);l.new(em.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],o.inputs['Surface']);m.surface_render_method='DITHERED'
 return m
core=flame_mat('Original bright warm flame core',[(0,(1,.23,.015,1)),(.19,(1,.85,.30,1)),(.42,(1,.58,.06,1)),(.75,(1,.19,.012,1)),(1,(.75,.035,.003,1))],2.15)
outer=flame_mat('Original hot orange flickering outer lobe',[(0,(.85,.035,.002,1)),(.16,(1,.31,.012,1)),(.45,(1,.13,.004,1)),(.83,(.7,.029,.003,1)),(1,(.22,.006,.001,1))],1.15,True)
# Tongue mesh in FX local coordinates; tapered physically 3D lobes, animated coherently with native time.
NT=15;NS=16;flames=[]
for k,(x,y,h,r,kind) in enumerate([(-.31,-.06,.95,.20,1),(.30,.04,1.03,.20,1),(-.04,.24,1.14,.23,1),(-.12,-.20,1.14,.25,1),(.10,.03,1.20,.245,0),(-.26,.10,.90,.17,0),(.23,-.12,.89,.17,0),(.01,-.07,.76,.17,0)]):
 vv=[(0,0,0) for _ in range(NT*NS)];ff=[(i*NS+j,i*NS+(j+1)%NS,(i+1)*NS+(j+1)%NS,(i+1)*NS+j) for i in range(NT-1) for j in range(NS)];ff.extend([tuple(range(NS-1,-1,-1)),tuple((NT-1)*NS+j for j in range(NS))]);ob=simple_mesh('Animated 3D tapered flame tongue',vv,ff,FX,mats=(outer if kind else core,));uv=ob.data.uv_layers.new(name='Original flame height gradient')
 for p in ob.data.polygons:
  p.use_smooth=True
  for i in p.loop_indices:
   vi=ob.data.loops[i].vertex_index;uv.data[i].uv=((vi%NS)/NS,(vi//NS)/(NT-1))
 flames.append((ob,x,y,h,r,kind,k*.81))
embermat=flame_mat('Tiny warm ember emission',[(0,(1,.14,.015,1)),(1,(1,.55,.04,1))],2.1)
embers=[]
for i in range(8):
 ob=convex_ellipse('Rising warm spark', (0,0,0),(.014,.014,.024),embermat,FX,10,7);embers.append(ob)
def light(name,type,loc,energy,col,size=1,aim=None):
 d=b.data.lights.new(name,type);o=b.data.objects.new(name,d);S.collection.objects.link(o);o.location=loc;d.energy=energy;d.color=col
 if type=='AREA':d.shape='DISK';d.size=size
 elif type=='POINT':d.shadow_soft_size=size
 elif type=='SUN':d.angle=size
 if aim is not None:o.rotation_euler=(V(aim)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
firelight=light('Local animated warm fire bounce','POINT',(M['fire_x'],M['fire_y'],.77),90,(1.0,.26,.035),.45)
# Actual lit 3D scene; color/texture inputs stay on original materials.
S.render.engine='CYCLES'
S.cycles.device='CPU';S.cycles.samples=8;S.cycles.use_denoising=False;S.cycles.max_bounces=2;S.cycles.diffuse_bounces=0;S.cycles.glossy_bounces=0;S.cycles.transparent_max_bounces=8;S.cycles.use_adaptive_sampling=False;S.cycles.seed=718
S.view_settings.exposure=-.25
S.world.use_nodes=True
w=S.world.node_tree.nodes.get('Background');w.inputs['Color'].default_value=(.53,.72,.95,1);w.inputs['Strength'].default_value=.38
sun=light('Soft daylight key','SUN',(-8,-12,15),1.35,(1.0,.90,.75),.07,(0,0,1.6))
fill=light('Broad sky fill from camera side','AREA',(2,-12,11),1700,(.78,.86,1.0),16,(0,0,2.2))
S.use_nodes=True
tree=S.node_tree;tree.nodes.clear();render=tree.nodes.new('CompositorNodeRLayers');g=tree.nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.quality='MEDIUM';g.threshold=1.6;g.mix=-.88;g.size=7;out=tree.nodes.new('CompositorNodeComposite');tree.links.new(render.outputs['Image'],g.inputs['Image']);tree.links.new(g.outputs['Image'],out.inputs['Image'])
def animate_fire(f):
 t=(f-109)/60
 for ob,x,y,h,r,kind,k in flames:
  # Smooth evolving tongues: varying tips, radial pulsing, coherent left/right wind and height.
  hh=h*(1+.15*math.sin(2*math.pi*2.2*t+k)+.06*math.sin(2*math.pi*4.1*t+1.6*k));rr=r*(1+.09*math.sin(t*10+k))
  for i in range(NT):
   u=i/(NT-1);swell=(.27+.95*math.sin(math.pi*min(.999,u)*.92))*(1-u)**.62 if u<.995 else .014
   xc=x*(1-.45*u)+(.10*math.sin(t*6+k+u*3.5)+.045*math.sin(t*12+k*1.3+u*6))*u**1.5
   yc=y*(1-.40*u)+(.065*math.sin(t*7+k*.7+u*5))*u**1.5
   for j in range(NS):
    a=math.tau*j/NS;noise=1+.12*math.sin(a*3+u*10+t*10+k)+.065*math.sin(a*5-u*9+t*7)
    rad=max(.002,rr*swell*noise);ob.data.vertices[i*NS+j].co=(xc+rad*math.cos(a),yc+rad*(.72 if kind else .90)*math.sin(a),.16+u*hh)
  ob.data.update()
 for i,ob in enumerate(embers):
  u=(t*.82+i*.137)%1.;a=i*2.4+t*.35;ob.location=(.14*math.cos(a)+.19*u*math.sin(a+u),.13*math.sin(a)+.14*u*math.cos(a-u),.48+u*1.03);k=math.sin(math.pi*u)**.63;ob.scale=(k,k,k*(1+u*.5));ob.hide_render=(u<.08 or u>.91)
 firelight.data.energy=75+24*math.sin(t*13.2)+15*math.sin(t*23.4+1.2);firelight.location.z=.77+.045*math.sin(t*11)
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
# Cosmetic woven cord loops are fitted around the outer silhouette; never penetrate the stock actor.
b.context.view_layer.update()
def section_bounds(z0):
 inv=Turn.matrix_world.inverted();points=[]
 for k in ('Torso','Left Arm','Right Arm','Left Leg','Right Leg'):
  o=b.data.objects['Davis | '+k];v=[inv@(o.matrix_world@q.co) for q in o.data.vertices]
  for p in o.data.polygons:
   vv=[v[i] for i in p.vertices]
   for a,c in zip(vv,vv[1:]+vv[:1]):
    if (a.z<=z0<=c.z or c.z<=z0<=a.z) and abs(c.z-a.z)>1e-8:points.append(a.lerp(c,(z0-a.z)/(c.z-a.z)))
 return min(p.x for p in points),max(p.x for p in points),min(p.y for p in points),max(p.y for p in points)
cords=[];cordmat=tex_material(D/'vfx_art/warm_woven_cord.jpg')
def braided_loop(z0,label):
 x0,x1,y0,y1=section_bounds(z0);rad=.066;clear=.021;rr=rad+clear+.010
 # Rounded closed silhouette path, local XY plane around actual visual mesh; camera sees real continuous tube and weave.
 pts=[]
 for x,y,start in [(x1,y1,0),(x0,y1,math.pi/2),(x0,y0,math.pi),(x1,y0,3*math.pi/2)]:
  for i in range(7):
   a=start+(math.pi/2)*i/6;pts.append(V((x+rr*math.cos(a),y+rr*math.sin(a),z0)))
 # Subdivide long spans for visible woven texture; no fake flat billboard.
 path=[]
 for a,c in zip(pts,pts[1:]+pts[:1]):
  count=max(1,math.ceil((c-a).length/.075));path.extend(a.lerp(c,i/count) for i in range(count))
 vv=[];ff=[];ns=12;distance=[0.]
 for i in range(1,len(path)):distance.append(distance[-1]+(path[i]-path[i-1]).length)
 length=distance[-1]+(path[0]-path[-1]).length
 for i,p in enumerate(path):
  tangent=(path[(i+1)%len(path)]-path[(i-1)%len(path)]).normalized();outward=V((tangent.y,-tangent.x,0)).normalized()
  for j in range(ns):
   a=math.tau*j/ns;small=.005*math.sin(a*3-distance[i]*33);r=rad+small;vv.append(p+outward*(r*math.cos(a))+V((0,0,r*math.sin(a))))
 for i in range(len(path)):
  for j in range(ns):ff.append((i*ns+j,((i+1)%len(path))*ns+j,((i+1)%len(path))*ns+(j+1)%ns,i*ns+(j+1)%ns))
 ob=simple_mesh(label,vv,ff,Turn,mats=(cordmat,));u=ob.data.uv_layers.new(name='Original woven decorative cord UV')
 for p in ob.data.polygons:
  p.use_smooth=True
  for li in p.loop_indices:
   vi=ob.data.loops[li].vertex_index;u.data[li].uv=(distance[vi//ns]*.9,(vi%ns)/ns)
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update();cords.append(ob)
for z,label in ((.55,'Gold woven front body illustration cord'),(-1.96,'Gold woven lower body illustration cord')):braided_loop(z,label)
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
 animate_fire(f)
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
 rope_cross=[];rope_gap=[]
 for co in cords:
  cc=Solid(co,ev=True)
  for part in parts['Davis']:
   pairs=cc.tree.overlap(part.tree) if cc.overlap(part) else []
   if pairs or enclosed(cc,part):rope_cross.append([co.name,part.name,len(pairs)])
   # Actual rope tube surface nearest stock body mesh, independent of camera projection.
   ds=[]
   for v in cc.v[::3]:
    q,n,k,d=part.tree.find_nearest(v,10)
    if q is not None:ds.append(d)
   if ds:rope_gap.append([co.name,part.name,min(ds)])
 return {'f':f,'cross_roles':cross,'fully_enclosed':contained,'environment':env,'minimum_mesh_z':floor,'rope_body_surface_intersections':rope_cross,'rope_nearest_actual_body_gap':min(x[2] for x in rope_gap),'stylized_fire_local_light_energy':firelight.data.energy,'fire_local_visual_extent_only':True}
frames=range(109,240) if mode in ('full','guard') else [152] if mode=='cycleprobe' else [109,152,179,239] if mode!='snap' else [109,152,179,239]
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
  S.render.engine='CYCLES';S.use_nodes=True;S.view_settings.exposure=-.25;S.render.filepath=str(native/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
  guides=O/'guides';guides.mkdir(exist_ok=True);S.render.engine='BLENDER_WORKBENCH';S.use_nodes=False;S.view_settings.exposure=-.07;S.render.filepath=str(guides/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
  S.render.engine='CYCLES';S.use_nodes=True;S.view_settings.exposure=-.25
if mode=='guard':(O/'yard_geometry_guard.json').write_text(json.dumps(gg,indent=2))
(O/f'yard_{mode}_poses.json').write_text(json.dumps(rec,indent=2))
print('Scene S01 yard',mode,list(frames))
