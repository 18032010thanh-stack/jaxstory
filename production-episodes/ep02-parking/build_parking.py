"""Parking: new native geometry, direction and animation. Author/verify only; no render here.
blender -b -t 4 --python-exit-code 1 --python build_parking.py -- UPSTREAM REDHEAD_DONOR DAD_DONOR MISC_DIR v11|v12 OUT.blend
"""
import bpy as b, bmesh
from mathutils import Vector as V, Quaternion as Q, Matrix as M
import math, json, sys, random, importlib.util, shutil, hashlib
from pathlib import Path
from math import sin, cos, pi, radians as rad
P,RED,DAD,FACE,VERSION,OUT=sys.argv[sys.argv.index('--')+1:]
P,RED,DAD,FACE,OUT=map(lambda p:Path(p).resolve(),(P,RED,DAD,FACE,OUT))
assert VERSION in ('v11','v12')
ART=VERSION=='v12'
assert all(v.exists() for v in [P,RED,DAD,FACE])
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
S=b.context.scene; S.name='Jax Family · Same Spot'; ROOT=S.collection
S.frame_start=1;S.frame_end=1386;S.render.fps=30;S.render.fps_base=1
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.image_settings.color_depth='8';S.render.image_settings.compression=45
S.render.engine='CYCLES';S.cycles.samples=8 if ART else 5;S.cycles.use_denoising=True
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2
S.cycles.transparent_max_bounces=5;S.render.use_persistent_data=True
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=.26 if not ART else .18
S.world=b.data.worlds.new('Free sky; parking lot');S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.48,.67,1,1)
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.71 if ART else .80
# Camera sees a crisp authored daylight sky while indirect/ambient stays gentle.
wn=S.world.node_tree;lit_sky=wn.nodes.get('Background');worldout=wn.nodes.get('World Output')
cam_sky=wn.nodes.new('ShaderNodeBackground');cam_sky.name='Clear authored sky seen by camera'
cam_sky.inputs[0].default_value=(.085,.367,.66,1);cam_sky.inputs[1].default_value=.78
lp=wn.nodes.new('ShaderNodeLightPath');mix_sky=wn.nodes.new('ShaderNodeMixShader')
wn.links.new(lp.outputs['Is Camera Ray'],mix_sky.inputs[0]);wn.links.new(lit_sky.outputs[0],mix_sky.inputs[1]);wn.links.new(cam_sky.outputs[0],mix_sky.inputs[2]);wn.links.new(mix_sky.outputs[0],worldout.inputs['Surface'])
S['project']='jax-family';S['production_stage']=VERSION;S['source_frames_60fps']=2771
S['source_actor_mapping']='older_black_hair_son→Redhead; BabySister, Driver and DadTank remain distinct'
rng=random.Random(761541)
MAT={};MESH={};sem={}
def linear(h): return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def mat(h,rough=.68,metal=0,em=0):
 key=h,rough,metal,em
 if key not in MAT:
  m=b.data.materials.new(h);m.use_nodes=True;c=(*linear(h),1);m.diffuse_color=c
  p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
  if em:p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=em
  MAT[key]=m
 return MAT[key]
def material(x):return mat(x) if isinstance(x,str) else x
def use(o,m):
 if m:o.data.materials.append(material(m))
 return o
def empty(n,loc=(0,0,0),pa=None):
 o=b.data.objects.new(n,None);ROOT.objects.link(o);o.parent=pa;o.location=loc;o.empty_display_size=.19;return o
def geom(n,key,verts,faces,loc,m,pa=None):
 if key not in MESH:
  mesh=b.data.meshes.new(n+' | mesh');mesh.from_pydata(verts,[],faces);mesh.update();mesh.materials.append(material(m));MESH[key]=mesh
 o=b.data.objects.new(n,MESH[key]);ROOT.objects.link(o);o.parent=pa;o.location=loc;return o
def box(n,loc,d,m,pa=None,bev=0):
 x,y,z=[q*.5 for q in d];key=('box',tuple(d),material(m).name)
 o=geom(n,key,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],loc,m,pa)
 if bev:
  mod=o.modifiers.new('Soft edges','BEVEL');mod.width=bev;mod.segments=3 if ART else 2
  o.modifiers.new('Weighted shading','WEIGHTED_NORMAL')
 return o
def oval(n,loc,d,m,pa=None,seg=20,rings=10):
 x,y,z=d;key=('oval',tuple(d),material(m).name,seg,rings)
 ve=[(0,0,z)];fa=[]
 for i in range(1,rings):
  p=pi*i/rings
  for j in range(seg):
   a=2*pi*j/seg;ve.append((x*sin(p)*cos(a),y*sin(p)*sin(a),z*cos(p)))
 ve+=[(0,0,-z)]
 for j in range(seg):fa.append((0,1+j,1+(j+1)%seg))
 for i in range(rings-2):
  for j in range(seg):
   a=1+i*seg+j;d0=1+i*seg+(j+1)%seg;fa.append((a,a+seg,d0+seg,d0))
 for j in range(seg):fa.append((len(ve)-1,len(ve)-1-seg+(j+1)%seg,len(ve)-1-seg+j))
 o=geom(n,key,ve,fa,loc,m,pa)
 for f in o.data.polygons:f.use_smooth=True
 return o
def tube(n,a,d,r,m,pa=None,seg=10):
 a,d=V(a),V(d);d=(d-a); h=d.length*.5;verts=[(r*cos(2*pi*j/seg),r*sin(2*pi*j/seg),side*h) for side in (-1,1) for j in range(seg)]
 faces=[tuple(reversed(range(seg))),tuple(range(seg,2*seg))]+[(j,(j+1)%seg,(j+1)%seg+seg,j+seg) for j in range(seg)]
 o=geom(n,('tube',round(h,7),r,material(m).name,seg),verts,faces,a+d*.5,m,pa);o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
 for i,f in enumerate(o.data.polygons):f.use_smooth=i>1
 return o
FONT_PATH=P/'fonts/DejaVuSans-Bold.ttf'
if not FONT_PATH.exists():
 f=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
 if f.is_file():FONT_PATH.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,FONT_PATH)
FONT=b.data.fonts.load(str(FONT_PATH)) if FONT_PATH.exists() else None
if FONT:FONT.pack()
def words(n,body,p,size,m,pa=None,floor=False):
 d=b.data.curves.new(n,'FONT');d.body=body;d.align_x='CENTER';d.align_y='CENTER';d.size=size
 if FONT:d.font=FONT
 o=b.data.objects.new(n,d);ROOT.objects.link(o);o.parent=pa;o.location=p;use(o,m)
 if not floor:o.rotation_euler.x=pi/2
 return o
def ready(o,p,f,value,interp='BEZIER'):
 setattr(o,p,value);o.keyframe_insert(data_path=p,frame=f)
 # Set interpolation after construction; this helper covers boolean constant use.
 if interp=='CONSTANT':
  for fc in o.animation_data.action.fcurves:
   if fc.data_path==p:
    for kp in fc.keyframe_points:
     if abs(kp.co.x-f)<.01:kp.interpolation='CONSTANT'
def fr(t):return min(1386,max(1,round(30*t)+1))
def nice(o,linear_keys=False):
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    if k.interpolation!='CONSTANT':
     if linear_keys:k.interpolation='LINEAR'
     else:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
def track(o,rows,interp=False):
 for t,p,yaw in rows:
  ready(o,'location',fr(t),p);ready(o,'rotation_euler',fr(t),(0,0,yaw))
 nice(o,interp)
def clip_visibility(o,f1,f2):
 for p in ['hide_render','hide_viewport']:
  if f1>1:ready(o,p,1,True,'CONSTANT');ready(o,p,f1-1,True,'CONSTANT')
  ready(o,p,f1,False,'CONSTANT');ready(o,p,f2,False,'CONSTANT')
  if f2<1386:ready(o,p,f2+1,True,'CONSTANT')
def camera_motion(n,t1,t2,p,q,pp,qq,lens):
 d=b.data.cameras.new(n);d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=32;d.clip_end=275;d.clip_start=.03
 o=b.data.objects.new(n,d);ROOT.objects.link(o);o.rotation_mode='QUATERNION'
 end=(fr(t2)-1) if t2<46.2 else 1386
 for f,a,h in ((fr(t1),p,q),(max(fr(t1),end),pp,qq)):
  ready(o,'location',f,a);ready(o,'rotation_quaternion',f,(V(h)-V(a)).to_track_quat('-Z','Y'))
 nice(o)
 S.timeline_markers.new(n,frame=fr(t1)).camera=o
 return o,fr(t1),end
def sun(n,e,col,direction):
 d=b.data.lights.new(n,'SUN');d.energy=e;d.angle=rad(7 if ART else 10);d.color=col
 o=b.data.objects.new(n,d);ROOT.objects.link(o);o.rotation_euler=V(direction).to_track_quat('-Z','Y').to_euler()
sun('Late morning road-side key',2.24 if ART else 2.06,(1,.94,.83),(-.75,.33,-.78))
sun('Broad pale outdoor bounce',.36,(.73,.85,1),(-.36,.52,-.37))
# Original build only. Coherent lot, shop façade, access lanes, curb and far skyline.
asphalt=mat('54616e' if ART else '656d78',.97)
box('Parking asphalt',(0,-4,-.235),(126,83,.47),asphalt)
box('Store walk',(0,17.5,-.015),(93,6.2,.21),'a8a599',bev=.05)
box('Store curb',(0,14.37,.037),(93,.23,.118),'e0caa8',bev=.03)
box('Curb edge reflection',(0,14.24,.039),(93,.025,.077),'ecd7ab')
box('Far planted verge',(3,-29,.035),(115,2.05,.11),'596843')
box('Lot exterior blue falloff',(0,31,-.35),(192,23,.45),'727e69')
white='f5ebd4'
for x in range(-46,50,4):
 box('Store stall divider',(x,10.12,.007),(.095,7.8,.014),white)
 box('Front stall cap',(x,13.98,.007),(.39,.12,.015),white)
for x in range(-46,50,4):
 box('Far row stall divider',(x,-19,.006),(.095,7.9,.014),'d9d2bd')
for i in range(12):
 x=2.8*i-18
 box('Two-way lane dash',(x,-4.02,.007),(1.27,.07,.015),'dfbf66')
for i in range(14):
 box('Pedestrian crosswalk',(-15.5,14.4-i*.62,.011),(3.12,.31,.017),white)
# Hatch the actual striped access bays immediately west of the occupied story
# stall. A hatch reserves access (not an allegedly available normal white bay).
# Marking is thin painted geometry only, preserving all native actor/toy paths.
for x in (-12.,-8.):
 for j in range(7):
  y=7.3+j*.91
  bar=box('Reserved access aisle diagonal hatch',(x,y,.010),(3.55,.133,.019),'dec445')
  bar.rotation_euler.z=.36
 box('Reserved access aisle end line',(x,7.0,.011),(3.90,.10,.02),'dec445')

for x in (-34,-22,15,32):
 box('Concrete island',(x,1,.02),(2.05,4.75,.115),'aaa394',bev=.12)
 box('Planted island',(x,1,.105),(1.82,4.48,.085),'5a6247',bev=.10)
 tube('Parking lamp post',(x,0,.07),(x,0,6),.066,'293a42')
 box('Lamp housing',(x,0,6.04),(.82,.39,.16),'273945',bev=.05)
 box('Glass light diffuser',(x,0,5.947),(.69,.28,.022),'f0dec0')
 if ART:
  for k in range(5):oval('Island low plant grouping',(x+rng.uniform(-.6,.6),1.9+rng.uniform(-.5,1.05),.18),(.2,.37,.14),rng.choice(('558365','78955d','465f4b')),seg=9,rings=5)
for x,w,h,wall,trim,label in [(-32,17,7.3,'b1b0a2','57647e','DAYLIGHT BAKERY'),(-5.5,35,9.15,'e4d2b4','325d59','BASKET MARKET'),(23,20,8,'baa6a2','ab6653','PLAZA CAFE'),(38,10,6.7,'aeb8c4','466b79','PAGES')]:
 box(label+' original built shell',(x,23.1,h/2),(w,4.72,h),wall,bev=.09)
 box('Front fascia '+label,(x,20.66,h-1.55),(w,.30,1.58),trim,bev=.064)
 box('Parapet coping '+label,(x,20.58,h-.14),(w+.19,.47,.215),'dcd8bc',bev=.043)
 box('Store soffit '+label,(x,19.97,h-2.32),(w+.18,1.55,.22),trim,bev=.064)
 words('Independent storefront wording '+label,label,(x,20.47,h-1.53),1.02 if label=='BASKET MARKET' else .69,white)
 for j in range(max(2,round(w/3.1))):
  dx=x-w/2+(j+.5)*w/max(2,round(w/3.1))
  box('Mullion panel',(dx,20.66,2.72),(2.58,.22,4.59),'213743',bev=.026)
  box('Glazed display',(dx,20.52,2.69),(2.42,.11,4.37),mat('6b9399',.24,.16))
  box('Upper glass ribbon',(dx,20.44,3.44),(2.39,.03,.06),'acbdac')
  box('Glass lower kick plate',(dx,20.43,.66),(2.41,.032,.24),'4c5557')
  if ART:
   box('Window diffuse stripe',(dx-.36,20.447,3.66),(.076,.018,1.94),mat('bad6ce',.35,.08))
   for k in range(3):
    box('Inside packaged groceries',(dx+(k-1)*.50,20.449,1.05),(rng.uniform(.18,.34),.026,rng.uniform(.21,.55)),rng.choice(('dba169','c9bd72','bf8554')))
for x in (-3.65,-.5,2.65):
 box('Market doorway',(x,20.42,2.6),(2.7,.15,5.08),'596860',bev=.035)
 box('Market picture glazing',(x,20.32,2.65),(2.46,.045,4.65),'496b72')
 box('Market central mullion',(x,20.27,2.58),(.08,.075,4.95),'acb7a3')
 for d in [-.20,.20]:box('Push bar',(x+d,20.195,2.00),(.055,.16,.59),'d9c2a8',bev=.025)
for x in [-44,-28.5,10,42]:
 tube('Shade tree bark',(x,18.2,.1),(x-.32,18.8,3.95),.245,'705c51')
 for j in range(6 if ART else 4):
  a=2*pi*j/6
  oval('Style-matched crown cluster',(x+1.23*cos(a),18.5+.91*sin(a),4.35+(j%3)*.55),(1.36,1.11,1.18),('61855c','729052','4f7952')[j%3],seg=12,rings=7)
# Cause-and-effect identity: the same painted original bay remains unchanged in both locks.
bay=empty('PARK | original stall center',(-4.03,10.03,.03));sem['semantic original stall']=bay.name
box('Front solitary stall dash',(-4.03,13.69,.015),(1.8,.095,.02),white)
# Distinct store clock; hands remain legal stage props while their finish changes.
clock=empty('MARKET | clock anchor',(-11.2,20.39,5.85));sem['clock']=clock.name
oval('Clock rim',(0,0,0),(.68,.067,.68),'344844',clock)
oval('Clock face',(0,-.041,0),(.593,.04,.593),'f0d3a0',clock)
for n in range(12):
 a=n*pi/6
 o=box('Clock tick',(.48*sin(a),-.079,.48*cos(a)),(.035,.015,.096),'554436',clock);o.rotation_euler.y=a
minute=empty('Clock minute hand anchor',(0,-.092,0),clock)
hour=empty('Clock hour hand anchor',(0,-.098,0),clock)
box('Clock minute hand',(0,0,.187),(.029,.015,.374),'58452f',minute)
box('Clock hour hand',(0,0,.129),(.047,.021,.258),'58452f',hour)
for t,v in [(0,0),(7.57,0),(8.55,pi/6),(46.2,pi/6)]:ready(minute,'rotation_euler',fr(t),(0,v,0))
hour.rotation_euler.y=-pi/3
# Existing license-cleared small specialty chassis/wheels and cart source. Normalize by exact evaluated bounds.
def gltf(filename,n,d,rootz=0):
 pre=set(b.data.objects)
 b.ops.import_scene.gltf(filepath=str(P/'props'/filename))
 created=[o for o in b.data.objects if o not in pre];group=empty(n)
 b.context.view_layer.update()
 for o in created:
  if not o.parent:
   w=o.matrix_world.copy();o.parent=group;o.matrix_world=w
 meshes=[o for o in created if o.type=='MESH']
 vals=[o.matrix_world@V(p) for o in meshes for p in o.bound_box]
 lo=V([min(v[i] for v in vals) for i in range(3)]);hi=V([max(v[i] for v in vals) for i in range(3)])
 size=hi-lo
 sub=empty(n+' model normalization',(0,0,0),group);sub.scale=tuple(d[i]/size[i] for i in range(3))
 sub.location=(-.5*(hi.x+lo.x)*sub.scale.x,-.5*(hi.y+lo.y)*sub.scale.y,-lo.z*sub.scale.z+rootz)
 for o in created:
  if o.parent==group:o.parent=sub
 for o in meshes:o.name=n+' mesh '+o.name
 return group,meshes,sub
blue,blm,_=gltf('sedan.glb','Blue sedan', (2.62,5.43,2.12))
for o in blm:
 if 'body' in o.name.lower():o.data.materials.clear();o.data.materials.append(mat('3f77b4',.36,.25))
def parked_sedans():
 b.context.view_layer.update()
 original_root=blue.matrix_world.inverted()
 originals=[(o,original_root@o.matrix_world) for o in blm]
 paints=('9e4353','41676e','d3d6c8','564877','da9251','6a776d','a2aaa9')
 spots=[(x,9.86,-pi) for x in (-37,-33,-29,-25,-21,4,8,12,16,20,24,28,32,36,40)]
 spots.append((.675,12.18,-pi))
 spots+=[(x,-18.94,0) for x in (-34,-30,-26,-22,-18,-14,-10,-6,-2,2,6,10,14,18,22,26,30,34,38,42)]
 # Additional physically safe west-facing row for the purposeful establishing view.
 # These are original licensed vehicles in marked real bays; no ready environment.
 for x in (-30,-26,-18,-14,-10):
  spots.append((x,.15,0))
  box('Opening near row stall divider',(x-2,.15,.007),(.095,6.2,.014),'f0e5cf')
 for x in (-24,-8):
  box('Opening near row end stall divider',(x,.15,.007),(.095,6.2,.014),'f0e5cf')
 for j,(x,y,angle) in enumerate(spots):
  root=empty('Occupied bay supporting car',(x,y,0));root.rotation_euler.z=angle
  if x==.675 and y==12.18:root.scale.y=.758
  pa=paints[j%len(paints)]
  o_body=next(o for o,_ in originals if 'body' in o.name.lower())
  for old,when in originals:
   o=b.data.objects.new('Parked car body' if old==o_body else 'Parked wheel',old.data)
   ROOT.objects.link(o);o.parent=root;o.matrix_basis=when
   if old==o_body:
    o.material_slots[0].link='OBJECT';o.material_slots[0].material=mat(pa,.37,.18)
  # These proper geometry inserts bring windows and running lights back without replacing the donor's silhouette.
  box('Parked shaded rear glass',(0,.81,1.58),(1.88,.055,.42),mat('324c58',.28,.18),root,bev=.011).rotation_euler.x=rad(-24)
  box('Parked shaded windshield',(0,-.82,1.55),(1.91,.048,.54),mat('3d5963',.24,.22),root,bev=.016).rotation_euler.x=rad(25)
  for s in [-1,1]:
   box('Parked car side glass',(s*1.025,.004,1.58),(.065,1.56,.44),mat('3e565d',.26,.18),root,bev=.03)
   box('Parked colored taillamp',(s*.84,2.62,.89),(.40,.075,.18),'a93c4e',root,bev=.042)
   box('Parked headlight',(s*.84,-2.61,.93),(.42,.09,.16),'cfd8ba',root,bev=.044)
parked_sedans()

truck,trm,trmodel=gltf('pickup.glb','Karen pickup', (3.34,7.47,2.68),.55)
for o in trm:
 if 'body' in o.name.lower():
  o.data.materials.clear();o.data.materials.append(mat('dedbce',.27,.22))
  # The licensed opaque window faces must not cover a real driver. Keep chassis,
  # rear bed, wheel wells and the white lower body; use the separate authored cab frame.
  b.context.view_layer.update()
  cb=truck.matrix_world.inverted()@o.matrix_world
  mesh=bmesh.new();mesh.from_mesh(o.data)
  cut=[]
  for face in mesh.faces:
   pp=[cb@v.co for v in face.verts]
   mid=sum(pp,V())/len(pp)
   if -1.37<mid.y<1.28 and mid.z>2.12:cut.append(face)
  assert cut,'CC0 truck cabin opening requires a real eligible surface'
  bmesh.ops.delete(mesh,geom=cut,context='FACES_ONLY');mesh.to_mesh(o.data);mesh.free()

# Lifted suspension, actual wheels, open cab for Karen eyeline. Tire copies are controls, no actor rig changes.
truck_body=empty('Truck body stage detail',(0,0,.5),truck)
for x in [-1.29,1.29]:
 for y in [-2.23,2.10]:
  ow=empty('Truck lifted wheel physical anchor',(x,y,.794),truck)
  z=oval('Beveled truck tire',(0,0,0),(.42,.79,.79),'202a31',ow,seg=24)
  xsgn=1 if x>0 else -1
  oval('Inset alloy wheel',(xsgn*.335,0,0),(.095,.43,.43),'657781',ow)
  oval('Dark center cap',(xsgn*.388,0,0),(.054,.17,.17),'293f46',ow)
  tube('Exposed suspension link',(x,.99*y,.88),(.57*x,.99*y,1.43),.093,'647481',truck)
for o in trm:
 if 'wheel' in o.name.lower():o.hide_render=True;o.hide_viewport=True
for x in [-1.37,1.37]:
 box('White cab pillar',(x,-.64,3.035),(.14,.14,1.88),'efeadb',truck,bev=.027)
 box('Rear frame pillar',(x,.73,3.035),(.16,.15,1.89),'efeadb',truck,bev=.027)
 box('Pickup running board',(x*1.22,-.41,1.16),(.22,2.41,.11),'293536',truck,bev=.035)
 box('Side mirror',(x*1.24,-.77,2.78),(.32,.37,.25),'d6d9ce',truck,bev=.055)
 box('White truck rear brake',(x,3.51,1.70),(.35,.13,.32),'b63c44',truck,bev=.04)
box('Cab top pearl frame',(0,.065,4.15),(2.95,1.72,.20),'eee8d6',truck,bev=.08)
box('Upper cab windshield trim',(0,-.66,4.00),(2.87,.123,.10),'718488',truck,bev=.025)
box('Cab lower sill',(0,-.66,2.12),(2.87,.12,.20),'c0c1b5',truck,bev=.037)
box('Dark dashboard',(0,-.40,2.29),(2.45,.27,.17),'3b4648',truck,bev=.04)
steering=empty('Truck actual horn-contact control',(-.61,-.50,2.73),truck);sem['truck horn']=steering.name
for j in range(18):
 a=j*2*pi/18;a2=(j+1)*2*pi/18
 tube('Truck wheel ring',(.35*cos(a),.045,.35*sin(a)),(.35*cos(a2),.045,.35*sin(a2)),.042,'293237',steering)
oval('Truck horn button pad',(0,0,0),(.162,.10,.155),'67676b',steering)
for x in [-1.10,1.10]:
 box('Front headlamp housing',(x,-3.53,1.83),(.61,.10,.33),'d9e7d9',truck,bev=.037)
 box('Front inset light',(x,-3.59,1.83),(.48,.038,.23),'bcd5d4',truck,bev=.03)
box('Truck front fascia guard',(0,-3.68,1.17),(3.12,.14,.27),'465457',truck,bev=.06)
for x in [-1.10,1.10]:tube('Dual rear exhaust',(x,2.79,.82),(x,3.66,.82),.115,'576268',truck)
# An accurately matching free licensed toy coupe could not be verified: authored actual shell, not a flat prop.
toy=empty('TOY | bubble coupe root');sem['toy car']=toy.name
# Make an actual hollow cockpit/footwell rather than a solid body block.
box('Toy low pink belly chassis',(0,.03,.254),(1.66,2.56,.125),mat('eb7394',.405),toy,bev=.08)
for x in [-.79,.79]:
 box('Toy rounded pink outer threshold',(x,.035,.676),(.24,2.48,.57),mat('eb7394',.405),toy,bev=.105)
box('Toy blush front beam',(0,-1.29,.692),(1.80,.32,.54),mat('ff91a8',.36),toy,bev=.14)
box('Toy rear bright panel',(0,1.24,.71),(1.73,.29,.55),'d75c80',toy,bev=.09)
box('Toy baby seat',(0,.55,.589),(.92,.46,.138),'954260',toy,bev=.13)
box('Toy baby padded back',(0,.95,1.00),(.96,.16,.42),'a74468',toy,bev=.09)
for x in [-.69,.69]:
 tube('Front warm ivory pillar',(x,-.60,.91),(x,-.60,2.16),.074,'eee1c5',toy)
 tube('Rear warm ivory pillar',(x,.67,.91),(x,.67,2.16),.078,'eee1c5',toy)
 box('Toy side molded shoulder',(x*1.21,.09,.902),(.23,1.45,.285),'e26b8b',toy,bev=.112)
 for y in [-.86,.83]:
  ow=empty('Toy rolling wheel anchor',(x*1.18,y,.324),toy)
  oval('Toy actual rubber wheel',(0,0,0),(.205,.32,.32),'282a39',ow)
  sg=1 if x>0 else -1
  oval('Toy baby pink hub',(sg*.183,0,0),(.04,.177,.177),'f6c4c0',ow)
  oval('Toy cream axle cap',(sg*.219,0,0),(.016,.073,.073),'f4e3ca',ow)
box('Warm ivory molded toy canopy',(0,.045,2.225),(1.70,1.52,.23),mat('f4e4c9',.44),toy,bev=.11)
for x in [-.47,.47]:
 oval('Toy big white face eye',(x,-1.446,.91),(.247,.10,.283),'fff0d9',toy)
 oval('Toy round dark pupil',(x+.037,-1.531,.91),(.110,.026,.139),'252c40',toy)
 oval('Toy eye catchlight',(x-.001,-1.554,.956),(.035,.008,.048),'ffffff',toy)
blinker=empty('Amber blinker contact anchor',(-.675,-1.425,.57),toy);sem['signal blinker']=blinker.name
oval('Amber blinker material base',(0,0,0),(.138,.065,.098),'b77945',blinker)
blink=oval('Amber active emission',(0,-.048,0),(.139,.039,.10),mat('ffad46',.4,0,1.8),blinker)
for p in ('hide_render','hide_viewport'):
 for t,v in [(0,True),(6.02,False),(6.24,True),(6.52,False),(6.74,True),(7.01,False),(7.23,True),(7.55,False),(7.77,True),(8.06,False),(8.29,True),(8.62,False),(8.94,True),(46.2,True)]:
  ready(blink,p,fr(t),v,'CONSTANT')
horn=empty('TOY | genuine press anchor',(-.25,-.268,1.347),toy);sem['baby horn']=horn.name
tube('Toy horn column',(0,.03,0),(0,.24,.13),.048,'584051',horn)
oval('Small red squishy horn button',(0,0,0),(.125,.094,.103),'e44950',horn)
tube('Toy steering column',(0,-.52,1.11),(0,-.42,1.38),.079,'a5435d',toy)
for j in range(16):
 a=j*pi/8;a2=(j+1)*pi/8
 tube('Toy front steering wheel circle',(.23*cos(a),-.42,1.31+.23*sin(a)),(.23*cos(a2),-.42,1.31+.23*sin(a2)),.032,'563744',toy)
toybumper=empty('TOY | front contact point',(0,-1.49,.61),toy);sem['toy front contact']=toybumper.name
# Roles link exact native donor hierarchy. Original Mesh/Joints unchanged, only pose animation and authorized original expressions.
def append_objects(file,names=None):
 with b.data.libraries.load(str(file),link=False) as (src,dst):dst.objects=[n for n in src.objects if names is None or n in names]
 for o in dst.objects:
  if o and o.name not in ROOT.objects:ROOT.objects.link(o)
 return [o for o in dst.objects if o]
reds=append_objects(RED);red=next(o for o in reds if o.name=='Redhead')
dads=append_objects(DAD);dad=next(o for o in dads if o.name=='DAD | R6')
for o in reds+dads:o.animation_data_clear()
red['canonical_actor_id']='Redhead';red['source_role']='older_black_hair_son'
dad['canonical_actor_id']='DadTank';dad['source_role']='muscular_dad'
sp=importlib.util.spec_from_file_location('parking_canonical_stage',P/'scripts/stage.py');st=importlib.util.module_from_spec(sp);sp.loader.exec_module(st)
st.S=S;st.C=ROOT;st.cache={};st.mc={};st.B=st.color('110c17');st.W=st.color('ffffff')
def minor(n,h,hd,skin,cl,sz,par):
 st.cache={}
 r=st.actor(n,(0,0,sz*3),sz,'normal',h,None,cl,hd)
 r.parent=par
 head=b.data.objects[n+' | Head']; panel=next(i for i in head.parent.children if i.name.startswith('Face'))
 for ob in list(panel.children):
  if ob.name!=n+' hair':b.data.objects.remove(ob,do_unlink=True)
 canon=b.data.objects['Redhead | Head'].data.uv_layers.active
 target=head.data.uv_layers.active
 assert len(canon.data)==len(target.data),(n,len(target.data),len(canon.data))
 for dst,src in zip(target.data,canon.data):dst.uv=src.uv.copy()
 r['canonical_actor_id']=n;r['role_native_base']='jax/avatar.json'
 for obj in r.children_recursive:
  if obj.type=='MESH' and obj.name.startswith('Plate'):
   obj.data=obj.data.copy();obj.data.materials.clear();obj.data.materials.append(mat(skin))
 return r,head
baby,baby_face=minor('BabySister','rosa','e6eff7','9cbfda','262337',.403,toy)
karen,karen_face=minor('KarenDriver','mom','ead77d','f1b18d','687fc5',.70,truck)
baby['source_role']='baby_sister';karen['source_role']='other'
baby.location=(0,.29,1.055);karen.location=(-.58,.46,2.19)
def expression(obj,skin,states):
 # Layer native transparent RGBA face drawings; no newly drawn or synthetic expressions.
 original=obj.data.materials[0]; new=original.copy();new.name=obj.name+' authentic stepped Misc'
 obj.data.materials[0]=new;new.use_nodes=True
 nt=new.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 rgb=tuple(bs.inputs['Base Color'].default_value) if skin is None else (*linear(skin),1)
 out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
 surface=out.inputs['Surface'].links
 assert len(surface)==1
 root_shader=surface[0].from_node
 prev_tex=None
 if root_shader.type=='EMISSION':
  # This authorized Redhead face's render surface is a canonical emission/AO/
  # facing network, NOT its disconnected Principled node. Replace only its
  # old Misc image feed, preserving the entire visible original shade chain.
  assert obj.name=='Redhead | Head'
  prev_tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name=='Redhead Misc 18')
  previous=[x for x in prev_tex.outputs['Color'].links if x.to_node.type=='HUE_SAT' and x.to_socket.name=='Color']
  assert len(previous)==1,[(x.to_node.type,x.to_socket.name) for x in prev_tex.outputs['Color'].links]
  sink=previous[0].to_socket
  old_img=prev_tex.image;w,h=tuple(old_img.size)
  corners=[tuple(old_img.pixels[(x+y*w)*4:(x+y*w)*4+4]) for x,y in ((0,0),(w-1,0),(0,h-1),(w-1,h-1))]
  assert all(c==corners[0] for c in corners) and corners[0]==tuple(original.diffuse_color)
  rgb=corners[0]  # exact genuine same stock face-skin matte, no tone swap
 else:
  assert root_shader==bs
  sink=bs.inputs['Base Color']
 for link in list(sink.links):nt.links.remove(link)
 solid=nt.nodes.new('ShaderNodeRGB');solid.outputs[0].default_value=rgb;pix=solid.outputs[0]
 for i in sorted(set(v for _,v in states)):
  f=FACE/('texture.%04d.png'%i)
  assert f.exists(),f
  img=b.data.images.load(str(f),check_existing=True)
  if not img.packed_file:img.pack()
  tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img;tex.label=f'Official Misc {i:04}';tex.extension='EXTEND'
  if prev_tex:
   tex.interpolation=prev_tex.interpolation;tex.projection=prev_tex.projection;tex.extension=prev_tex.extension
   for old_vec in prev_tex.inputs['Vector'].links:nt.links.new(old_vec.from_socket,tex.inputs['Vector'])
  layer=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(tex.outputs['Alpha'],layer.inputs[0]);nt.links.new(tex.outputs['Color'],layer.inputs[2]);layer.inputs[1].default_value=rgb
  switch=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(pix,switch.inputs[1]);nt.links.new(layer.outputs[0],switch.inputs[2]);pix=switch.outputs[0]
  switch.name=f'Misc ID {i:04} selector';nt.nodes.active=tex
  for t,v in states:
   switch.inputs[0].default_value=float(v==i); switch.inputs[0].keyframe_insert(data_path='default_value',frame=fr(t))
 for fc in nt.animation_data.action.fcurves:
  for key in fc.keyframe_points:key.interpolation='CONSTANT'
 nt.links.new(pix,sink);new['authorized_misc_ids']=sorted(set(v for _,v in states))
 obj['face_component']='Misc canonical alpha over native UV, connected to actual render output';new.diffuse_color=rgb
expression(b.data.objects['Redhead | Head'],'ffe0b2',[(0,130),(3.99,5),(6.0,98),(9.0,20),(11.9,99),(13.93,18),(15.55,113),(17.67,20),(20.07,24),(21.4,18),(24.33,39),(26.6,20),(31.32,102),(33.4,52),(35.3,102),(37.9,18),(40.5,47),(41.9,1),(43.45,18),(44.97,47)])
expression(b.data.objects['R6 | Head'],None,[(0,5),(7.0,8),(9.0,23),(11.9,98),(16.3,31),(21.5,18),(26.5,5),(31.4,102),(36.3,32),(39.1,18)])
expression(baby_face,'9cbfda',[(0,47),(3.96,117),(5.8,98),(9.0,20),(11.72,17),(13.26,23),(14.0,20),(17.67,17),(21.25,102),(22.45,47),(26.2,17),(30.1,5),(31.3,52),(34.5,8),(38.5,18),(40.13,47),(41.03,23),(42.0,47),(43.25,1)])
expression(karen_face,'f1b18d',[(0,8),(8.85,5),(11.85,8),(13.3,17),(17.65,5),(20.83,8),(22.72,133),(24.28,121),(25.02,8),(32.4,20),(34.1,102),(36.1,39),(41.9,99)])
# Restrained low angle daylight reflected under the canopy, only on the real
# Baby face. Default lights/real occluders remain; no shell cut, material swap
# or fake self-lit face overlay. R14 native BVH ray check verifies open direction.
rc=b.data.collections.new('Opening daylight reflected onto real baby face');rc.objects.link(baby_face)
ld=b.data.lights.new('Restrained pavement face bounce','SUN');ld.color=(1,.97,.92);ld.angle=rad(10)
fl=b.data.objects.new('Restrained pavement face bounce',ld);ROOT.objects.link(fl)
fl.rotation_euler=V((-1,.17,-.045)).to_track_quat('-Z','Y').to_euler()
fl.light_linking.receiver_collection=rc
for ff,e in ((1,.64),(69,.64),(70,0),(1386,0)):ready(ld,'energy',ff,e,'CONSTANT')

# Vehicle paths use stage width and independently measured contact/clearance anchors.
toy_path=[
 (0,(-15.0,16.3,.086),pi/2),(4.80,(-8.4,16.3,.086),pi/2),(5.34,(-6.95,15.7,.086),.82),
 (5.59,(-6.51,14.62,.069),.58),
 (5.85,(-6.0,13.3,0),.27),(6.3,(-5.35,11.3,0),0),(6.9,(-5.28,8.12,0),-.13),
 (8.95,(-5.28,8.12,0),-.13),(9.39,(-6.42,7.23,0),-.50),(10.42,(-7.14,6.76,0),-.26),
 (21.0,(-7.14,6.76,0),-.26),(26.13,(-7.14,6.76,0),-.26),
 (26.64,(-7.12,5.0,0),.19),(27.5,(-5.15,2.10,0),.56),(28.28,(-1.6,-1.25,0),.74),
 (29.2,(1.37,-5.03,0),1.10),(30.22,(2.60,-5.45,0),pi/2),
 (31.30,(4.36,-5.45,0),pi/2),(31.47,(4.36,-5.45,0),pi/2),(32.30,(3.66,-5.45,0),pi/2),
 (35.20,(3.66,-5.45,0),pi/2),(36.32,(5.43,-4.39,0),2.21),(37.5,(5.56,-1.60,0),3.14),
 (38.10,(4.4,.9,0),3.84),(38.62,(.9,2.92,0),4.17),(39.09,(-2.75,5.11,0),3.78),
 (39.54,(-4.02,7.92,0),3.25),(40.0,(-4.03,10.02,0),pi),(46.2,(-4.03,10.02,0),pi)]
truck_path=[
 (0,(46,2.3,0),-pi/2),(8.94,(46,2.3,0),-pi/2),(9.18,(21.8,2.3,0),-pi/2),
 (9.76,(4.2,3.12,0),-1.96),(10.36,(-.5,6.19,0),-2.68),(10.92,(-3.52,10.15,0),-pi),
 (12.25,(-4.01,10.03,0),-pi),(35.06,(-4.01,10.03,0),-pi),
 (35.29,(-4.02,9.72,.025),-3.04),(35.77,(-3.20,6.63,.027),-2.84),
 (36.21,(-.78,3.66,.017),-2.25),(36.78,(3.35,1.76,.014),-1.90),
 (37.47,(10.13,1.30,0),-1.65),(37.92,(12.56,1.45,0),-1.57),(46.2,(12.56,1.45,0),-1.57)]
blue_path=[(0,(-4.02,9.97,0),pi),(6.21,(-4.02,9.97,0),pi),(6.73,(-4.02,8.21,0),pi),
 (7.15,(-3.51,5.25,0),2.67),(7.64,(-.82,3.03,0),1.69),(8.14,(5.36,3.24,0),pi/2),(9.0,(37.05,3.21,0),pi/2),(46.2,(51.05,3.21,0),pi/2)]
track(toy,toy_path);track(blue,blue_path);track(truck,truck_path)
def spin(root,pattern,seq,r):
 dist=0;last=None
 for t,p,yaw in seq:
  p=V(p)
  if last is not None:dist+=(p-last).length
  for o in root.children_recursive:
   if pattern in o.name:ready(o,'rotation_euler',fr(t),(-dist/r,0,0))
  last=p
 for o in root.children_recursive:
  if pattern in o.name:nice(o)
spin(toy,'rolling wheel anchor',toy_path,.32);spin(truck,'lifted wheel physical',truck_path,.79)
# Exhaust visual puffs only (no procedural audio). Scale visibility and make foamy cartoon shapes distinct.
for j in range(9):
 o=oval('Truck visible rev puff',(-1.05+(.12*j),3.60,.84),(.39,.50,.31),mat('a2a8a0',.96),truck,seg=12,rings=8)
 t=20.04+.075*j
 clip_visibility(o,fr(t),fr(t+.66))
 for tn,loc,sc in [(t,(-1.05+.084*j,3.7,.82),(.27,)*3),
  (t+.23,(-1.02+.084*j,4.08,.97),(.73,)*3),(t+.65,(-.94+.09*j,4.83,1.67),(.06,)*3)]:
  ready(o,'location',fr(tn),loc);ready(o,'scale',fr(tn),sc)
 nice(o)
# Hand controls are actual imported per-limb R6 pivots; no arbitrary mesh retarget.
def limb(role,l):return b.data.objects[role+' '+l]
def fk(o,axis,angles):
 for t,a in angles:
  v=[0.,0.,0.];v[axis]=rad(a);ready(o,'rotation_euler',fr(t),v)
 nice(o)
def arm_e(o,rows):
 for t,a,c,z in rows:ready(o,'rotation_euler',fr(t),tuple(rad(q) for q in (a,c,z)))
 nice(o)
def hand_local(o):
 return next(x for x in o.children if x.type=='MESH').location.copy()+V((0,0,-.83))
def set_arm_world(o,f,target):
 S.frame_set(f);b.context.view_layer.update()
 parent=o.parent.matrix_world
 tgt=parent.inverted()@V(target)
 old=hand_local(o);desired=tgt-o.location
 q=old.rotation_difference(desired)
 o.rotation_mode='QUATERNION';ready(o,'rotation_quaternion',f,q)
def pose_e(r):
 return 3*r.scale.z
red_path=[(0,(-15.65,13.20,pose_e(red)),1.52),(4.8,(-8.73,13.20,pose_e(red)),1.52),
 (5.46,(-8.38,13.19,pose_e(red)),.87),(6.45,(-8.22,12.08,pose_e(red)),.31),
 (8.78,(-8.22,12.08,pose_e(red)),.16),(9.45,(-7.83,11.52,pose_e(red)),.26),
 (10.22,(-8.59,10.12,pose_e(red)),.52),(18.79,(-8.59,10.12,pose_e(red)),.51),
 (20.88,(-9.57,9.29,pose_e(red)),.73),(26.30,(-9.57,9.29,pose_e(red)),.97),
 (28.05,(-9.08,7.71,pose_e(red)),1.03),(31.34,(-8.64,6.64,pose_e(red)),1.47),
 (35.25,(-8.64,6.64,pose_e(red)),1.58),(37.56,(-8.61,7.90,pose_e(red)),2.28),
 (39.26,(-6.95,9.71,pose_e(red)),2.01),(41.78,(-6.90,10.45,pose_e(red)),1.72),
 (43.06,(-6.87,10.62,pose_e(red)),1.39),(46.2,(-6.87,10.62,pose_e(red)),2.62)]
dad_z=dad.location.z;dad.scale=tuple(.79*v for v in dad.scale);dad_z*=.79
dad_path=[(0,(-19.80,17.63,dad_z),1.53),(4.8,(-13.03,17.63,dad_z),1.53),
 (5.6,(-11.85,16.37,dad_z),.82),(6.63,(-10.20,14.28,dad_z),.27),
 (8.8,(-10.20,14.28,dad_z),.10),(10.05,(-10.08,12.84,dad_z),.47),
 (16.96,(-10.08,12.84,dad_z),.60),(18.85,(-10.38,12.45,dad_z),.46),
 (20.4,(-10.95,11.43,dad_z),.70),(29.0,(-10.95,11.43,dad_z),1.0),
 (32.1,(-11.04,10.75,dad_z),1.38),(39.5,(-9.58,13.0,dad_z),1.26),
 (46.2,(-9.58,13.0,dad_z),1.24)]
track(red,red_path);track(dad,dad_path)
def walk_walk(r,rows,start,end,cycles,amp,armamp):
 for side,sign in [('Left',1),('Right',-1)]:
  l=limb(r,side+' Leg');a=limb(r,side+' Arm')
  for j in range(cycles*8+1):
   u=j/(cycles*8);t=start+(end-start)*u; p=2*pi*u*cycles
   fade=min(1,j/2,(cycles*8-j)/2);v=sign*fade
   ready(l,'rotation_euler',fr(t),(rad(amp*sin(p)*v),0,0))
   ready(a,'rotation_euler',fr(t),(-rad(armamp*sin(p)*v),0,rad(sign*5)))
  nice(l);nice(a)
walk_walk('Redhead',red_path,0,4.82,5,23,18)
walk_walk('Redhead',red_path,4.82,6.55,2,19,14)
walk_walk('Redhead',red_path,8.88,10.20,1,18,12)
walk_walk('Redhead',red_path,18.75,20.93,1,14,11)
walk_walk('Redhead',red_path,26.46,29.15,2,15,12)
walk_walk('Redhead',red_path,36.5,39.34,2,19,14)
for lname,sgn in [('Left',1),('Right',-1)]:
 l=dad.pose.bones[lname+' Leg'];a=dad.pose.bones[lname+' Arm']
 for pb in [l,a]:pb.rotation_mode='QUATERNION'
 for start,end,cycles,amp in [(0,4.81,4,22),(4.81,6.7,2,19),(8.98,10.09,1,17),(18.79,20.4,1,16),(31,32.10,1,10),(37.3,39.49,1,16)]:
  for q in range(cycles*8+1):
   f=q/(cycles*8);ang=rad(sin(f*2*pi*cycles)*sgn*amp)*min(1,q/2,(cycles*8-q)/2)
   for pb,v in [(l,ang),(a,-.56*ang)]:
    rest=pb.bone.matrix_local.to_quaternion()
    ready(pb,'rotation_quaternion',fr(start+(end-start)*f),rest.inverted()@Q((1,0,0),v)@rest)
# Object transform z is a staging-only support correction, not a leg or rig scale edit.
def plant_soles():
 shoes={red:[b.data.objects['Redhead | Left Leg'],b.data.objects['Redhead | Right Leg']],
        dad:[b.data.objects['Left Leg | sculpt'],b.data.objects['Right Leg | sculpt']]}
 schedule=sorted(set(range(1,148))|set(range(148,1387,8))|{fr(t) for t,_,_ in red_path+dad_path})
 corrections=[]
 for f in schedule:
  S.frame_set(f);b.context.view_layer.update()
  dg=b.context.evaluated_depsgraph_get()
  row=[]
  for root,legs in shoes.items():
   p=root.matrix_world.translation
   support=.09 if p.y>14.46 else 0
   if f<=147:
    values=[]
    for o in legs:
     x=o.evaluated_get(dg);m=x.to_mesh()
     try:values.append(min((x.matrix_world@v.co).z for v in m.vertices))
     finally:x.to_mesh_clear()
    bottom=min(values)
   else:bottom=min((x.matrix_world@V(q)).z for o in legs for x in [o.evaluated_get(dg)] for q in x.bound_box)
   row.append((root,min(.28,max(-.20,root.location.z+support-bottom-root.location.z)),root.location.z))
  corrections.append((f,row))
 for f,row in corrections:
  for o,c,z in row:
   o.location.z=z+c;o.keyframe_insert(data_path='location',index=2,frame=f)
 for o in shoes:nice(o)
plant_soles()
# The next row is a verifiable positive contact with an actual cart mesh, after the tiny car advances.
cart,cm,cart_model=gltf('cart.glb','CART | donor original mesh',(.61,1.10,.89))
cart.name='CART | source original only'
cart_hide=cart.children_recursive
CART=b.data.collections.new('Original licensed cart plus fitted wire rim')
# Native imported CC0 material finished without import look-up at pose time.
source=cm[0];source.name='Cart CC0 fixed mesh'
b.context.view_layer.update()
cart_p=source.matrix_world.copy()
for oldcol in tuple(source.users_collection):oldcol.objects.unlink(source)
CART.objects.link(source);source.parent=None
# Rotate actual cart's forward along local X, align bottoms; meshes remain licensed geometry.
source.matrix_world=M.Rotation(pi/2,4,'Z')@cart_p
for parentless in [cart,*[v for v in cart_hide if v!=source]]:
 if parentless.name in b.data.objects:b.data.objects.remove(parentless,do_unlink=True)
# Launch rack only exists as authored geometry; precise visual frame of movement is cart zero.
rack=empty('CARTS | release rail anchor',(5.88,-5.45,.61));sem['cart rack release']=rack.name
for y in [-6.15,-4.75]:
 for x in [5.91,12.2,21.3,33.0,41.5]:
  tube('Cart guide post',(x,y,0),(x,y,.56),.052,'7e8786')
 tube('Cart nested lane lower',(5.83,y,.14),(42.0,y,.14),.042,'778683')
for j in range(4):
 box('Cart corral wheel mark',(5.63+j*.46,-5.45,.010),(.22,1.41,.015),'ceae6a')
base=6.39
cart_roots=[]
for i in range(200):
 row=i//100;idx=i%100
 x=base+.349*idx;y=-5.45+1.02*row
 n=empty(f'Cart {i+1:03}  · linked prop',(x,y,.003));n.instance_type='COLLECTION';n.instance_collection=CART
 cart_roots.append(n)
 # Ballistic comic escalation, finite spread and locked nesting. No collision with the baby/car.
 launch=31.30+.0116*idx+.12*row
 arrive=33.52+.0048*idx+.21*row
 # tightly staggered tower of interlocked nested carts on a huge pickup, never skin contact
 level=i//28;lane=(i%7)-3;row2=(i//7)%4
 base_x=-4.01+.32*lane+(.05 if level%2 else -.03)
 base_y=6.95+.49*row2
 bottom=1.75+level*.49+(i%3)*.085
 target=(base_x,base_y,bottom)
 p0=V((x,y,.003));p1=V(target)
 for t,u in [(0,0),(launch,0),(launch+.17,.05),(launch+.43,.19),(launch+.89,.47),
   (arrive-.32,.83),(arrive-.10,.97),(arrive,1),(arrive+.10,1)]:
  p=p0.lerp(p1,u);p.z+=sin(pi*u)*(3.60+.25*(i%15));p.y+=sin(pi*u)*(.21*((i%11)-5))
  rz=sin(pi*u)*(.26*((i%7)-3)) + u*.060*(i%7-3)
  ready(n,'location',fr(t),p);ready(n,'rotation_euler',fr(t),(.24*sin(pi*u)*((i%4)-1.5),.52*sin(pi*u)*((-1)**i),rz))
 lx,ly=base_x+4.01,base_y-10.03
 # rigid carried furniture without taking geometry rights outside the source. Animate whitelisted drawer transforms.
 for t,p,yaw in truck_path:
  if t<35.06:continue
  a=yaw+pi;xp=cos(a)*lx-sin(a)*ly;yp=sin(a)*lx+cos(a)*ly
  r=(p[0]+xp,p[1]+yp,p[2]+bottom)
  ready(n,'location',fr(t),r);ready(n,'rotation_euler',fr(t),(0,0,a+.060*(i%7-3)))
 nice(n)
sem['first cart']=cart_roots[0].name
for name in ['Redhead Left Arm','Redhead Right Arm','Redhead Left Leg','Redhead Right Leg']:nice(b.data.objects[name])
nice(dad)
arm_e(limb('Redhead','Left Arm'),[(10.2,4,0,4),(11.2,9,-5,0),(13.7,7,-7,2),(14.28,-18,25,-8),(15.28,-37,18,-23),(16.9,4,6,-7),
 (17.68,9,0,2),(18.25,-24,11,-14),(19.4,-11,0,-12),(19.85,3,0,0),
 (22.6,-11,3,3),(23.2,-36,37,-20),(23.8,-26,25,-11),(25.5,0,0,1),
 (29.8,1,0,0),(31.4,-11,16,10),(32,-51,11,13),(33.7,-37,20,9),(36.13,5,2,1),
 (39.7,4,4,5),(41.3,-17,20,13),(42.2,-35,25,9),(43.14,-57,18,6),(44.6,-36,9,11),(45.1,-21,27,17),(46.18,-9,12,-6)])
arm_e(limb('Redhead','Right Arm'),[(10.2,4,0,-5),(13.7,0,0,-6),(14.14,-42,-17,7),(14.85,-59,-12,14),(15.7,-22,-21,15),(16.8,-6,-4,-2),
 (17.9,4,0,0),(21.28,-6,0,8),(25.95,-18,16,-12),(27,-4,0,1),
 (30.06,-11,0,-5),(32.04,-23,-18,4),(33.32,-61,-20,15),(33.82,-32,-18,8),(36.1,-10,0,4),
 (40.3,-10,-17,8),(41.8,-26,-12,2),(42.8,-16,-1,7),(43.83,-53,-13,8),(44.9,-15,-12,7),(45.3,-35,-31,11),(46.18,-12,-11,4)])
arm_e(limb('Redhead','Head'),[(0,-11,5,-12),(1.4,-9,0,-13),(4.8,6,-5,14),(7.2,13,0,-20),(9.3,-8,3,22),(11.52,-12,7,13),
 (13.34,13,0,-14),(14.05,-10,6,18),(16.67,-15,-4,11),(18.7,1,-3,-11),
 (21.35,11,2,-12),(22.6,-9,2,13),(25.1,0,-4,0),(27.3,9,2,-12),(31.5,-11,0,23),(33.8,-20,6,-2),
 (35.8,-5,-4,14),(38.9,12,2,-16),(40.8,11,-8,-23),(42.4,-1,3,15),(43.6,10,5,-19),(44.9,-5,-5,7),(46.18,2,4,-5)])
for r in ['BabySister','KarenDriver']:
 for side in ['Left','Right']:
  limb(r,side+' Leg').rotation_euler.x=rad(-81)
  limb(r,side+' Arm').rotation_euler.x=rad(-73 if r=='BabySister' else -63)
arm_e(limb('BabySister','Head'),[(0,-1,0,-2),(4.8,6,0,14),(6.3,-1,4,3),(7.7,0,0,-3),(9.16,-12,-4,7),
 (11.86,-18,-4,19),(13.27,-13,11,13),(14.0,-8,0,5),(17.68,-16,-7,11),(21.3,7,5,-10),(22.7,-9,4,-6),
 (26.24,7,0,4),(29.6,5,3,-7),(31.32,-11,3,0),(34.05,-19,-4,12),(37.2,3,2,4),(39.9,-12,2,-2),(41.1,-6,-10,13),(43.31,6,4,-10),(46.18,2,3,3)])
arm_e(limb('KarenDriver','Head'),[(0,0,0,2),(10.85,1,0,15),(11.86,7,-5,28),(13.16,8,-7,22),(14.69,5,0,18),
 (17.67,6,1,32),(19.69,9,-7,25),(20.09,0,0,8),(22.8,-14,8,14),(23.4,-23,0,1),
 (24.2,28,0,5),(24.97,32,-3,3),(25.3,-11,0,3),(27.2,6,-7,-20),(31.33,5,7,-12),
 (33.29,-20,-8,2),(34.22,-22,2,15),(35.37,23,6,2),(37.97,9,-4,-9),(41.91,4,-5,13),(46.18,7,-5,22)])
# Lean at the physical truck horn; separate Karen root movement and reaction from baby.
for t,pos in [(0,(-.58,.46,2.19)),(20,(-.58,.46,2.19)),(22.75,(-.58,.46,2.19)),(23.36,(-.58,.58,2.22)),
  (24.20,(-.61,.27,2.15)),(24.93,(-.61,.17,2.15)),(25.35,(-.58,.55,2.22)),(26.23,(-.58,.46,2.19)),
  (34.0,(-.58,.46,2.19)),(35.0,(-.61,.54,2.04)),(36.13,(-.58,.41,2.01)),(38.7,(-.58,.46,2.19))]:
 ready(karen,'location',fr(t),pos)
fk(karen,0,[(0,0),(22.70,0),(23.15,-4),(23.82,-3),(24.20,5),(24.58,11),(24.93,14),(25.08,14),
 (25.31,3),(25.63,0),(34.9,0),(35.37,6),(36.31,-3),(37.81,0)])
nice(karen)
# Driver-license is carried by the genuine right hand, never the vehicle or overlay.
hand=limb('BabySister','Right Arm')
lic=empty('BABY SIS | driver license hand anchor',tuple(hand_local(hand)),hand);sem['baby driver license']=lic.name
lic.rotation_euler=(rad(-81),0,rad(-14))
card=box('Baby driver license 3D card',(0,-.009,0),(.57,.047,.33),mat('f3e1bb',.31),lic,bev=.035)
card_top=words('Driver license visible header','BẰNG LÁI XE',(0,-.039,.073),.052,'694759',lic)
card_id=words('Driver license visible name','EM GÁI',(0,-.039,-.029),.063,'43435d',lic)
for o in [card,card_top,card_id]:clip_visibility(o,fr(43.28),1386)
for t,yaw in [(43.28,-18),(43.67,-8),(44.27,2),(44.95,-1),(46.18,-3)]:ready(lic,'rotation_euler',fr(t),(rad(-80),rad(-8),rad(yaw)))
# Baby's horn uses the actual hand endpoint solved with the existing rotation pivot.
for t,off in [(0,(-.26,.24,.13)),(13.25,(-.20,.19,.10)),(20.96,(.07,.065,.05)),
 (21.32,(.065,.046,.03)),(21.77,(.00,-.004,.004)),(22.15,(.00,-.004,0)),(22.49,(.055,.066,.03)),(24.4,(.08,.07,.07)),
 (26.2,(.08,.11,.07)),(29.71,(.04,.08,.04)),(31.3,(.03,.071,.03)),(39.4,(.06,.09,.03)),
 (40.16,(0,-.004,.004)),(40.48,(.012,.025,.01)),(41.25,(.055,.04,.03)),(42.95,(.10,.1,.08))]:
 f=fr(t);S.frame_set(f);b.context.view_layer.update();set_arm_world(limb('BabySister','Left Arm'),f,horn.matrix_world@V(off))
for t,p in [(0,(.24,-.34,1.44)),(22.2,(.24,-.34,1.44)),(31.4,(.20,-.32,1.56)),
 (40.8,(.22,-.33,1.53)),(42.8,(.22,-.34,1.45)),(43.28,(.27,-.28,1.65)),
 (43.57,(.35,-.40,1.84)),(44.51,(.34,-.41,1.85)),(45.45,(.28,-.30,1.81)),(46.18,(.25,-.28,1.72))]:
 f=fr(t);S.frame_set(f);b.context.view_layer.update();set_arm_world(hand,f,toy.matrix_world@V(p))
for o in [hand,limb('BabySister','Left Arm'),lic]:nice(o)
# Booth clock/actors are always part of the same stage; no per-shot flattening.
shots=[
 ('01A Tiny driver / tracking hook',0,2.3,(-8.431,14.346,2.083),(-15.779,14.75,2.243),(-5.471,14.456,2.183),(-12.749,14.83,2.313),16.52),
 ('01B Elevated market and occupied rows',2.3,4.90,(-24.55,-3.3,22.0),(-12.19,12.93,.35),(-21.2,-2.7,22.2),(-10.29,13.3,.24),19),
 ('02A The bay, the rack and the queue',4.90,6.18,(-17.70,-.2,16.0),(-6.0,8.0,.4),(-12.74,.8,15.4),(-4.9,8.2,.65),31),
 ('02B Little driver signals first',6.18,7.56,(-3.86,3.41,.66),(-5.34,8.01,.89),(-4.37,3.96,.74),(-5.31,8.05,.86),42),
 ('02C Five minutes later',7.56,8.64,(-13.86,15.81,5.58),(-11.17,20.35,5.79),(-13.23,16.60,5.69),(-11.19,20.38,5.80),58),
 ('02D Open space / pickup rushes in',8.64,9.83,(-12.4,.0,5.9),(-4.51,7.63,.85),(-12.1,.5,5.50),(-2.8,8.72,1.2),30),
 ('03A Truck towers / scale reveal',9.83,11.10,(-7.27,-2.52,.57),(-5.10,8.16,1.76),(-7.02,-2.16,.72),(-5.13,9.18,1.93),24),
 ('03B Same marked space stolen',11.10,11.86,(-12.13,4.05,11.1),(-5.09,9.67,.36),(-12.02,4.10,11.24),(-4.99,9.64,.37),29),
 ('04A Karen driver speaks',11.86,13.25,(-7.32,13.53,3.45),(-3.36,9.65,3.02),(-7.10,13.45,3.49),(-3.39,9.64,3.04),43),
 ('04B Baby not impressed',13.25,13.966,(-8.55,3.70,1.62),(-7.08,6.65,1.42),(-8.51,4.08,1.59),(-7.08,6.63,1.47),47),
 ('04C Redhead translates',13.966,17.67,(-6.78,5.01,2.54),(-8.52,10.16,2.88),(-7.22,5.24,2.72),(-8.46,10.13,2.83),29),
 ('05A Threat at the window',17.67,20.06,(-7.37,13.72,3.40),(-3.43,9.67,3.02),(-6.86,13.47,3.45),(-3.41,9.72,3.01),43),
 ('05B Truck rev and exhaust',20.06,21.22,(-9.87,3.75,.79),(-4.18,6.48,1.12),(-8.97,3.48,.80),(-4.08,6.56,1.20),41),
 ('05C The tiny button press',21.22,22.77,(-8.62,4.21,1.75),(-7.11,6.48,1.46),(-8.44,4.56,1.64),(-7.12,6.55,1.43),50),
 ('05D Laugh to truck horn contact',22.77,26.23,(-7.10,13.24,3.78),(-3.43,9.70,2.93),(-7.0,13.15,3.75),(-3.43,9.89,2.85),42),
 ('06A Baby seizes the leeway',26.23,27.86,(-9.95,-.82,2.45),(-6.12,4.90,1.14),(-7.26,-3.16,2.32),(-3.78,2.01,1.18),31),
 ('06B The cart line payoff setup',27.86,29.93,(3.72,-7.05,1.10),(8.5,-5.44,.67),(1.69,-8.85,4.55),(8.2,-5.10,.67),29),
 ('06C Tire stops on rack contact',29.93,31.33,(2.15,-8.8,1.69),(4.94,-5.48,.83),(2.62,-8.3,1.53),(5.63,-5.44,.68),36),
 ('07A Carts fly overhead',31.33,32.37,(1.4,-15.3,3.89),(5.9,-3.61,3.03),(.0,-14.83,4.85),(4.03,-2.46,3.95),27),
 ('07B Up and over the pickup',32.37,33.32,(-12.66,1.2,8.8),(-1.6,7.02,4.53),(-11.72,1.27,8.55),(-2.42,7.61,4.21),30),
 ('07C Real stack lands and settles',33.32,35.10,(-10.25,3.85,6.62),(-3.43,8.62,3.24),(-10.90,3.98,6.6),(-2.91,8.89,3.34),34),
 ('07D Pickup and stack yield the original bay',35.10,37.97,(-1.07,-9.87,18.10),(-.62,7.29,.53),(2.78,-9.68,17.7),(4.03,6.06,1.5),24),
 ('08A Toy comes back into SAME bay',37.97,40.03,(-12.8,4.3,13.2),(-2.2,5.65,.24),(-10.06,4.87,9.65),(-4.05,9.13,.59),31),
 ('08B Triumphant honk',40.03,41.85,(-3.88,14.62,1.48),(-4.09,9.97,1.37),(-3.61,14.27,1.47),(-4.09,9.99,1.37),52),
 ('08C Now who is laughing?',41.85,42.79,(-3.60,17.1,3.12),(-5.73,10.43,2.43),(-3.63,16.48,3.06),(-5.68,10.41,2.49),27),
 ('08C2 Karen hears the reversal',42.79,43.26,(8.68,3.73,3.34),(13.03,2.12,3.17),(8.81,3.76,3.35),(12.97,2.08,3.17),44),
 ('08D License clearly held by baby',43.26,44.90,(-4.48,13.99,1.79),(-4.19,10.04,1.64),(-4.44,13.75,1.76),(-4.16,10.01,1.66),56),
 ('08E Redhead and she both know',44.90,46.20,(-5.30,17.68,2.84),(-5.72,10.37,2.43),(-5.18,17.30,2.91),(-5.68,10.39,2.46),28)]
camlist=[camera_motion(*r) for r in shots];S.camera=camlist[0][0]
lic.rotation_mode='QUATERNION'
for t in (43.28,43.47,43.77,44.25,44.60,44.87,44.90,45.22,45.76,46.18):
 f=fr(t);S.frame_set(f);b.context.view_layer.update()
 cam=next(c for c,x,z in camlist if x<=f<=z)
 line=(cam.matrix_world.translation-lic.matrix_world.translation).normalized()
 exact=line.to_track_quat('-Y','Z')
 correction=Q((0,1,0),rad(8 if t<43.7 else 2))
 aim=hand.matrix_world.to_quaternion().inverted()@exact@correction
 ready(lic,'rotation_quaternion',f,aim)
nice(lic)

# Final project captions are separately held in owner-private source-linked files.
# Persistent numeric evidence metadata, no embedded source video, audio, or photos.
S['semantic_anchors_json']=json.dumps(sem,sort_keys=True)
S['narrative_target']='Tiny baby sets blinker, giant truck steals original bay, nested cart reaction shifts truck, baby re-parks exact same bay, license reveal.'
S['preview_captions']='disabled by default for an independent muted pass. Final SRT is separately versioned.'
S['stage_build']='Fresh original plaza, self-built modular shell, no map T1, no older staged animation.'
S['action_star']='Older son recast as approved Redhead; actual Driver and Baby Sister distinct; stage cast identity confirmed against supplied clip.'
S['audio']='No Blender audio or generated score. Private source mixed AV may be synced only with rights/owner permission.'
S.frame_set(1);b.context.view_layer.update()
assert sum(1 for o in S.objects if o.type=='CAMERA')==len(camlist)
assert len(cart_roots)==200 and len([o for o in S.objects if o.name=='Redhead'])==1
assert not list(b.data.sounds)
OUT.parent.mkdir(parents=True,exist_ok=True)
# For stock packed inputs retain exact original bytes, but provide a real local
# staging path checked by the deployed collector. Job scratch only, never release.
locked=OUT.parent/'packed-locked-inputs';locked.mkdir(exist_ok=True,mode=0o700)
for im in tuple(b.data.images):
 if im.source!='FILE' or not im.packed_file:continue
 data=bytes(im.packed_file.data)
 ext=Path(im.filepath).suffix or '.png'
 if len(ext)>8:ext='.png'
 newpath=locked/(hashlib.sha256(data).hexdigest()+ext.lower())
 if not newpath.exists():newpath.write_bytes(data)
 im.unpack(method='REMOVE');im.filepath_raw=str(newpath);im.pack()
b.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=True)
evidence={
 'variant':VERSION,'canvas':[1080,1920,30],'frames':1386,'engine':'CYCLES','lights':sum(o.type=='LIGHT' for o in S.objects),
 'roles':{'Redhead':red.name,'DadTank':dad.name,'BabySister':baby.name,'Karen':karen.name},
 'objects':len(S.objects),'actual_carts':len(cart_roots),'semantic_anchors':sem,
 'cameras':[{'id':v.name,'frames':[a,z],'mm':v.data.lens} for v,a,z in camlist],
 'evidence_state':'NATIVE_SAVED_UNRENDERED. GitHub render and independent playback pending.',
 'critical_source_times_s':{'blinker':6.183,'truck_claim':10.91,'first_honk':21.77,'rack_nudge':31.30,'first_cart_land':33.52,'original_bay_return':39.97,'license_reveal':43.27}
}
OUT.with_suffix('.native.json').write_text(json.dumps(evidence,indent=2)+'\n')
