"""JAX parking episode. Builds readable animation from canonical character and map data.
No source footage/audio is read or embedded here. Numeric blocking and original scenery only."""
from pathlib import Path
import bpy as b, math, os, sys, json, random, hashlib
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler
from math import pi,sin,cos
args=sys.argv[sys.argv.index('--')+1:]; version=args[0]; TWO=version=='V2'; dst=Path(args[1]).resolve(); common=Path(args[2]).resolve(); props=Path(args[3]).resolve()
fps=60; N=2771; base=common/'base'; P=Path(__file__).resolve().parent
b.context.preferences.filepaths.save_version=0
b.ops.wm.open_mainfile(filepath=str(common/'native_cast/Slipper-E-Hydrated-private.blend'),use_scripts=False)
s=b.context.scene; s.name='PARKING • '+version
sys.path.insert(0,str(base/'scripts')); import stage as st
st.S=s;st.C=s.collection;st.A=b.data.objects['DAD | R6'];st.cache={};st.mc={};st.B=st.color('111523');st.W=st.color('fffafa')
dad=st.A;son=b.data.objects['Son']
keep={dad,son,*dad.children_recursive,*son.children_recursive}
for o in list(b.data.objects):
 if o not in keep:b.data.objects.remove(o,do_unlink=True)
for q in [dad,*dad.children_recursive]:
 q.hide_render=q.name.startswith('R6 |') and q.name!='R6 | Head';q.hide_viewport=q.hide_render
for q in [son,*son.children_recursive,dad,*dad.children_recursive]:
 if q.animation_data:q.animation_data_clear()
s.timeline_markers.clear()
for q in list(b.data.actions):
 if q.users==0:b.data.actions.remove(q)
s.frame_start=1;s.frame_end=N;s.render.fps=60
s.render.resolution_x=int(os.environ.get('JAX_W','540'));s.render.resolution_y=s.render.resolution_x*16//9;s.render.resolution_percentage=100
r=math.radians; random.seed(2601)
# parents of actors always remain native; any vehicle groups sit above authentic root.
def E(n,p=(0,0,0),pa=None):return st.empty(n,p,pa)
def mat(n,hex,rough=.58,metal=0,em=0):
 m=st.color(hex)
 if m.name==hex:m.name=n
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough
 bs.inputs['Metallic'].default_value=metal
 if em:bs.inputs['Emission Color'].default_value=m.diffuse_color;bs.inputs['Emission Strength'].default_value=em
 return m
white=mat('Warm ceramic white','ecedf0');chalk=mat('Bay warm yellow','ffe180',.74);rubber=mat('Soft charcoal rubber','242e38',.9)
pink=mat('Hibiscus pink paint','f14a9e',.29,.14);pinklight=mat('Pink reflector trim','ff97bf',.39);burg=mat('Pink recessed panel','b52465',.43)
ivory=mat('Cream roof','fff4df',.3);steel=mat('Galvanized steel','a5b0be',.36,.50);ink=mat('Glassy ink','242731',.19)
amber=mat('Amber lens','ffa82c',.33,0,.12);red=mat('Signal red','f44547',.32);chrome=mat('Silver rims','a8bac8',.32,.53)
def box(n,p,d,ma,be=.0,pa=None):return st.part(pa,p,d,ma,be,name=n)
def ball(n,p,d,ma,pa=None):
 o=st.oval(pa,p,d,ma);o.name=n;return o
def cyl(n,p,rad,depth,ma,pa=None,ax='z'):
 o=st.part(pa,p,(2*rad,2*rad,depth),ma,.014,'cyl',n)
 if ax=='x':o.rotation_euler.y=pi/2
 elif ax=='y':o.rotation_euler.x=pi/2
 return o
def beam(n,a,d,rad,ma,pa=None):
 o=st.rod(pa,a,d,rad,ma);o.name=n;return o
def font(n,body,p,h,ma,pa=None):
 c=b.data.curves.new(n,'FONT');c.body=body;c.size=h;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.004;c.offset=.006
 o=b.data.objects.new(n,c);s.collection.objects.link(o);o.parent=pa;o.location=p;o.rotation_euler.x=pi/2;c.materials.append(ma);return o
def frame(t):return round(t*fps)+1
def K(ob,t,property,value,interp='BEZIER'):
 if property=='rotation_euler' and ob.rotation_mode=='QUATERNION':property='rotation_quaternion';value=Euler(value,'XYZ').to_quaternion()
 setattr(ob,property,value);ob.keyframe_insert(data_path=property,frame=frame(t),group='Episode acting')
def transform(o,tl):
 for t,x,y,z,az in tl:
  K(o,t,'location',(x,y,z));K(o,t,'rotation_euler',(0.,0.,r(az)))
def tilt(o,track):
 for t,x,y,z in track:K(o,t,'rotation_euler',(r(x),r(y),r(z)))
def waves(o,axis,track):
 for t,v in track:
  e=[0,0,0];e[axis]=r(v);K(o,t,'rotation_euler',e)
def linears(ob):
 if ob.animation_data and ob.animation_data.action:
  for f in ob.animation_data.action.fcurves:
   for p in f.keyframe_points:
    if p.interpolation=='BEZIER':p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
def clearfield(dat):
 for inp in dat.inputs:
  for link in list(inp.links):dat.id_data.links.remove(link)
def projection(head,family,states,skin=None):
 # Original authentic UV and FacePanel artwork. Reproduce canonical alpha-over-skin
 # in shader; stepped selectors survive save/reopen without handlers.
 me=head.data; m=head.active_material.copy();head.active_material=m
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');sk=skin or tuple(m.diffuse_color[:3])
 prev=nt.nodes.new('ShaderNodeRGB');prev.outputs[0].default_value=(*sk,1);pix=prev.outputs[0]
 configured={}
 for ind in dict.fromkeys(v for t,v in states):
  f=next((common/'native_cast'/'face').rglob('texture.%04d.png'%ind))
  im=b.data.images.load(str(f),check_existing=True)
  if not im.packed_file:im.pack()
  im.use_fake_user=True
  tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;tex.extension='EXTEND';tex.interpolation='Linear';tex.label=f'Original Misc {ind:04d}'
  a=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(tex.outputs['Alpha'],a.inputs[0]);a.inputs[1].default_value=(*sk,1);nt.links.new(tex.outputs['Color'],a.inputs[2])
  switch=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(pix,switch.inputs[1]);nt.links.new(a.outputs[0],switch.inputs[2]);pix=switch.outputs[0]
  for t,v in states:
   switch.inputs[0].default_value=float(v==ind);switch.inputs[0].keyframe_insert(data_path='default_value',frame=frame(t))
  configured[ind]=True
 nt.links.new(pix,bs.inputs['Base Color'])
 if nt.animation_data:
  for f in nt.animation_data.action.fcurves:
   for k in f.keyframe_points:k.interpolation='CONSTANT'
 m['native_misc_ids']=str(list(configured))
def minor(name,hair,haircolor,bodycolor,scale,face):
 root=st.actor(name,(0,0,3*scale),scale,'normal',hair,None,bodycolor,haircolor)
 hd=b.data.objects[name+' | Head'];anchor=next(x for x in hd.parent.children if x.name.startswith('Face'))
 for x in list(anchor.children):
  if x.name!=name+' hair':b.data.objects.remove(x,do_unlink=True)
 st.cache={}
 # same JAX body and exact native head UV domain already checked against native Son.
 ua=hd.data.uv_layers.active;ua2=b.data.objects['Son | Head'].data.uv_layers.active
 assert len(ua.data)==len(ua2.data)
 for to,fr in zip(ua.data,ua2.data):to.uv=fr.uv
 projection(hd,name,face);root['native_mesh_source']='studio stock assets/cast/jax/avatar.json';root['source_specific_role']=name;return root
baby=minor('Baby Sister','rosa','e6eff7','9cbfda',.40,[(0,47),(6.7,98),(11.7,20),(13.4,23),(18,17),(21.7,102),(22.4,47),(27.6,17),(30.4,5),(31.6,52),(38.5,8),(40.7,47),(43.3,1)])
karen=minor('Driver','mom','ead77d','687fc5',.82,[(0,8),(8.9,5),(12,8),(16.7,17),(19.3,5),(22.4,8),(23.8,133),(25.2,121),(27.4,8),(33.6,20),(34.6,102),(36.7,39),(41.2,99)])
projection(b.data.objects['Son | Head'],'Son',[(0,1),(4.5,47),(8.9,20),(11.8,99),(14.1,113),(17,20),(21.6,18),(24.3,39),(27.4,52),(31.3,20),(35,102),(38.4,1),(43.9,1)])
projection(b.data.objects['R6 | Head'],'Dad',[(0,5),(6.5,8),(10.6,17),(16,20),(22.6,8),(31.5,20),(37.5,5),(41.5,47)])
# genuine auditable project map, never write the source. Only distant architecture is visible behind source-specific shopping plaza.
mapf=common/'map/maps/T1-original/T1-town-houses.blend'
assert hashlib.sha256(mapf.read_bytes()).hexdigest()=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19'
with b.data.libraries.load(str(mapf),link=False) as (a,d):d.collections=['T1 detached architecture']
col=d.collections[0];t=E('T1 original • existing town beyond the shopping plaza',(0,63,-.7));t.instance_type='COLLECTION';t.instance_collection=col;t.scale=(.23,)*3
# A broad continuous environment. Repeated stall markings, shop bays and lamps maintain geography through all cameras.
asphalt=mat('Weathered slate asphalt','717d87',.96);walk=mat('Warm concrete','c7c5ba',.91);wall=mat('Stucco, local ivory','ebe6d2',.87);sea=mat('Storefront glass','476a79',.20,.28);recess=mat('Storefront mullion','293f50',.46);grass=mat('Grass strip','8da965',.95)
box('Asphalt parking lot',(0,-3,-.27),(115,95,.5),asphalt)
box('East crosswalk and curb',(0,17.8,.046),(106,6.0,.15),walk)
box('Distant median',(0,-25,.00),(102,3.8,.15),grass)
for x in range(-39,44,7):
 for y in [6,-13.4]:box('Paint | parking divider',(x+.5,y,.007),(.12,10.5,.02),chalk if y==6 else ivory)
for x in range(-40,43,3):box('Pedestrian crossing | parallel bars',(x,12.05,.015),(1.15,2.2,.022),white)
for x in range(-44,48,2):
 for y in [-3,-7.1]:box('Asphalt broken guide paint',(x,y,.004),(.92,.10,.017),white)
colors=['e4a537','bc5b44','477c70','c14757','587991'];names=['WASH HOUSE','FRESH MARKET','PANTRY','PIZZA & PASTA','POST']
for j in range(5):
 x=(j-2)*21; hh=7.8 if j!=1 else 9.0;accent=mat('Shop enamel '+str(j),colors[j],.39)
 box('Store stucco '+names[j],(x,25.15,hh/2),(20.86,9,hh),wall,.08)
 box('Eave '+names[j],(x,20.45,hh-.12),(21.2,1.1,.5),recess,.075)
 box('Continuous colored fascia',(x,20.23,hh-1.24),(20.86,.37,1.5),accent,.07)
 font('Shop • '+names[j],names[j],(x,19.989,hh-1.25),.76,ivory)
 for k in range(7):
  xx=x+(k-3)*2.54;box('Glass bay',(xx,20.56,2.94),(2.39,.24,4.52),sea,.035)
  box('Window transom',(xx,20.40,4.0),(2.43,.06,.10),recess)
  box('Glass reflection',(xx-.78,20.402,2.82),(.12,.045,3.31),mat('Sky reflection','8097a1',.2))
 if j in [1,3]:
  for sign in [-1,1]:
   box('Door push bar',(x+sign*.6,20.37,2.15),(.58,.1,.11),chrome,.04)
 for k in [-1,1]:
  box('Shop concrete riser',(x+k*9.8,18.96,.44),(.95,1.65,.78),wall,.09)
for x in [-33,-13.9,9.1,31]:
 for y in [13.8,-21.6]:
  cyl('Light pier',(x,y,.38),.43,.76,walk);cyl('Lamp standard',(x,y,4.8),.12,8.7,recess)
  beam('Lamp neck',(x,y,9),(x+.9,y,9.63),.14,recess);box('Lantern hood',(x+1.04,y,9.72),(1.3,.50,.23),recess,.08);box('Lamp lens',(x+1.04,y,9.58),(1.05,.39,.07),ivory)
# Original landscaping accents. No random screen grain/no glare wash.
for j in range(18):
 x=-55+j*6.4;y=[-34,32][j%2]
 cyl('Tree trunk',(x,y,2.05),.36,4.1,mat('Bark','78634e'))
 for side in [-1,0,1]:
  b.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);o=b.context.object;o.name='Faceted tree • crowned';o.location=(x+side*1.05,y+sin(j+side)*.56,4.35+1.15*(not side));o.scale=(2.42,2.34,2.32);o.data.materials.append(mat('Leaf cluster',('5f8652','76a26a','85ad71')[(j+side)%3]))
# Original toddler coupe: no equivalent child foot-powered bubble car in official Kenney toy-car kit.
toy=E('Coupe • motion');toybody=E('Coupe • suspension',pa=toy)
box('Pink coupe | floor',(0,0,.56),(2.62,3.72,.41),pink,.21,toybody)
box('Pink coupe | bumper',(0,-1.41,.98),(2.78,1.08,.82),pink,.25,toybody)
box('Pink coupe | hatchback',(0,1.38,1.20),(2.72,.89,1.02),pink,.22,toybody)
for side in [-1,1]:
 box('Pink coupe | sill',(side*1.18,.14,1.04),(.38,2.09,.74),pink,.17,toybody)
 box('Chrome bolster',(side*1.41,.16,.81),(.055,2.17,.069),pinklight,.03,toybody)
 for yz,h in [((-1.14,1.34),-1),((1.27,1.48),1)]:
  yy,zz=yz;beam('Cream canopy pillar',(1.08*side,yy,zz),(.93*side,.77*h,3.14),.17,ivory,toybody)
box('Cream canopy',(0,.018,3.22),(2.34,2.19,.285),ivory,.14,toybody)
box('Baby bucket cushion',(0,.03,.9),(1.66,1.12,.22),burg,.12,toybody)
box('Seatback',(0,.65,1.42),(1.65,.24,1.14),burg,.12,toybody)
for side in [-1,1]:
 ball('Hood eye ivory',(side*.41,-1.91,1.47),(.69,.26,.72),ivory,toybody);ball('Hood eye pupil',(side*.40,-2.046,1.5),(.28,.10,.34),ink,toybody)
 box('Amber turn marker',(side*1.19,-1.986,.99),(.35,.10,.25),amber,.035,toybody)
for side in [-1,1]:
 for yy in [-1.12,1.15]:
  cyl('Pink coupe | tire',(side*1.21,yy,.45),.45,.34,rubber,toybody,'x')
  cyl('Pink coupe | hubcap',(side*1.39,yy,.45),.235,.035,ivory,toybody,'x');cyl('Pink coupe | hub rose',(side*1.42,yy,.45),.075,.05,pink,toybody,'x')
signal=ball('Blink • left signal',(1.18,-1.99,1.0),(.45,.12,.33),mat('Blinker, lit','ffcc5a',.34,0,2.0),toybody)
for tm in [0,5.63,6.09,6.50,6.92,7.34,7.76,8.18,8.58,9.0,10.3,38.0,38.4,38.8,39.2,39.65,40.1]:
 signal.hide_render=not ((6<=tm<9 or 38<=tm<40) and (tm in [6.09,6.92,7.76,8.58,38.0,38.8,39.65]));signal.keyframe_insert(data_path='hide_render',frame=frame(tm))
beam('Steering column',(.06,-.49,.89),(.10,-.50,1.67),.16,rubber,toybody)
# Ring wheel lies in the tilted XZ plane.
def torus(n,p,R,minor,ma,pa,rx=0):
 b.ops.mesh.primitive_torus_add(major_segments=28,minor_segments=8,major_radius=R,minor_radius=minor);o=b.context.object;o.name=n;o.parent=pa;o.location=p;o.rotation_euler.x=rx;o.data.materials.append(ma);return o
torus('Tiny steering wheel',(.10,-.50,1.67),.37,.065,rubber,toybody,r(68))
horn=ball('Small red horn button',(.109,-.56,1.690),(.27,.15,.28),red,toybody)
# Real DRIVER credential held by the baby, not a vehicle registration plate.
grip=E('Existing right palm / ID contact',(.53,-.31,-1.39),b.data.objects['Baby Sister Right Arm'])
tag=E('ID card • wrist-held origin',pa=toybody)
con=tag.constraints.new('COPY_LOCATION');con.target=grip;con.target_space='WORLD';con.owner_space='WORLD'
cx=-.43;cz=.25
box('License rose border',(cx,-.07,cz),(1.36,.065,.79),pink,.037,tag);box('License card stock',(cx,-.110,cz),(1.30,.027,.725),ivory,.02,tag)
box('ID • magenta issuer band',(cx,-.139,cz+.25),(1.295,.014,.17),burg,.015,tag)
font('ID issuer','DRIVER LICENSE',(cx,-.151,cz+.25),.112,ivory,tag)
# Source-authorized Misc expression as the smiling passport portrait on the card.
portrait=mat('ID photo backing','f2d08e');box('ID passport picture backing',(cx-.39,-.134,cz-.04),(.37,.025,.39),portrait,.023,tag)
im=b.data.images.load(str(next((common/'native_cast'/'face').rglob('texture.0047.png'))),check_existing=True);im.pack();im.use_fake_user=True
cardm=b.data.materials.new('ID portrait / actual Misc 47');cardm.use_nodes=True;nn=cardm.node_tree;tex=nn.nodes.new('ShaderNodeTexImage');tex.image=im
mx=nn.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.91,.71,.38,1);nn.links.new(tex.outputs['Alpha'],mx.inputs[0]);nn.links.new(tex.outputs[0],mx.inputs[2]);nn.links.new(mx.outputs[0],nn.nodes.get('Principled BSDF').inputs[0])
bb=st.mesh('ID genuine portrait on printed card',[(-.16,0,-.16),(.16,0,-.16),(.16,0,.16),(-.16,0,.16)],[(0,1,2,3)]);bb.parent=tag;bb.location=(cx-.39,-.157,cz-.035);bb.data.materials.append(cardm);uu=bb.data.uv_layers.new()
for ii,uv in enumerate([(0,0),(1,0),(1,1),(0,1)]):uu.data[ii].uv=uv
font('Credential holder','BABY SIS',(cx+.18,-.155,cz+.01),.167,ink,tag);font('Permit number','CLASS T  /  01',(cx+.16,-.155,cz-.157),.074,recess if 'recess' in globals() else ink,tag)
for ob in (tag,*tag.children_recursive):
 for t,v in [(0,True),(42.85,False)]:ob.hide_render=v;ob.keyframe_insert(data_path='hide_render',frame=frame(t))
baby.parent=toybody;baby.location=(0,.08,1.49);baby.rotation_euler.z=0
for n in ('Left Leg','Right Leg'):b.data.objects['Baby Sister '+n].rotation_euler.x=r(-70)
for n in ('Left Arm','Right Arm'):b.data.objects['Baby Sister '+n].rotation_euler.x=r(-62)
# Genuine CC0 vehicle meshes from Kenney/Carve, normalized once then instanced.
def loadmodel(path,n):
 known=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(path));new=[a for a in b.data.objects if a not in known];meshes=[o for o in new if o.type=='MESH'];b.context.view_layer.update()
 # Make a real editable mesh in consistent world basis, not a render substitute.
 for o in meshes:
  W=o.matrix_world.copy();o.parent=None;o.matrix_world=W
 for ob in new:
  if ob.type!='MESH':b.data.objects.remove(ob,do_unlink=True)
 b.ops.object.select_all(action='DESELECT')
 for ob in meshes:ob.select_set(True)
 b.context.view_layer.objects.active=meshes[0];b.ops.object.join();ob=b.context.active_object
 M0=ob.matrix_world.copy();ob.data.transform(M0);ob.matrix_world=M.Identity(4);ob.name=n
 return ob
def corner_vertexcolor(me,poly):
 attr=me.color_attributes.active_color or (me.color_attributes[0] if me.color_attributes else None)
 if not attr:return (.2,.2,.2)
 ix=poly.loop_start if attr.domain=='CORNER' else poly.vertices[0];return tuple(attr.data[ix].color[:3])
def heightcolor(ob,scheme):
 me=ob.data;me.materials.clear()
 palette=scheme[0]
 for m in palette:me.materials.append(m)
 for p in me.polygons:
  c=corner_vertexcolor(me,p);p.material_index=scheme[1](p.center,c)
# Convert PBR body to white; remove the donated CLOSED cab shell so a genuine driver,
# visible through an open window, can place their head on the actual interior horn.
truck=E('White pickup • moving root');truckrock=E('Pickup • chassis load',pa=truck)
pickup=loadmodel(props/'pickup.glb','CC0 • pickup rolling chassis')
import bmesh
bm=bmesh.new();bm.from_mesh(pickup.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z>.99 and -1.85<f.calc_center_median().y<.87],context='FACES');bm.to_mesh(pickup.data);bm.free();pickup.data.update()
white2=mat('Pearl white pickup','f2f4f2',.29,.18);darkpaint=mat('Chassis graphite','35434c',.44,.20)
heightcolor(pickup,([white2,ink,rubber,steel,chrome,ivory],lambda p,c:0 if c[0]>c[1]*1.9 and c[0]>.12 else 4 if min(c)>.32 else 1 if c[2]>c[0]*1.15 else 3 if min(c)>.16 else 2))
pickup.parent=truckrock;pickup.scale=(3.0,3.0,3.65)
# All fitted pieces in truck-local physical units.
box('Truck / roof',(0,-.25,5.52),(5.02,5.25,.31),white2,.12,truckrock)
for side in [-1,1]:
 for y0,y1 in [(-3.42,-2.23),(2.65,2.12)]:
  beam('Windshield corner post',(side*2.49,y0,3.49),(side*2.29,y1,5.45),.23,white2,truckrock)
 box('Side window seal',(side*2.49,-.37,3.56),(.13,5.15,.13),ink,.025,truckrock)
 box('Side door starboard',(side*2.49,-.32,2.91),(.22,5.04,1.2),white2,.10,truckrock)
 box('Side mirror',(side*2.89,-2.43,3.84),(.55,.72,.37),ink,.08,truckrock)
 box('Door handle',(side*2.625,.86,3.21),(.12,.64,.14),ink,.04,truckrock)
box('Dashboard',(0,-2.6,3.16),(4.62,.84,.41),darkpaint,.09,truckrock)
for side in [-1,1]:
 box('Truck seat',(side*1.12,.17,2.85),(1.75,1.53,.52),rubber,.14,truckrock)
 box('Truck seat back',(side*1.12,.82,3.64),(1.77,.39,1.97),rubber,.16,truckrock)
torus('Pickup / horn and wheel',(-1.15,-1.90,3.84),.6,.12,rubber,truckrock,r(69))
box('Driver horn pad',(-1.15,-1.98,3.80),(.58,.22,.38),ink,.07,truckrock)
karen.parent=truckrock;karen.location=(-1.13,-.42,3.52);karen.scale=(.72,)*3
for n in ['Left Leg','Right Leg']:b.data.objects['Driver '+n].rotation_euler.x=r(-83)
for n in ['Left Arm','Right Arm']:b.data.objects['Driver '+n].rotation_euler.x=r(-67)
# Additional cars retain native Kenney chassis and rubber node shapes.
sed=loadmodel(props/'sedan.glb','Donor • sedan');me=sed.data
for m in me.materials:
 if m and m.node_tree:
  nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
  if bs and bs.inputs['Base Color'].links:
   current=bs.inputs['Base Color'].links[0].from_socket;mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.56
   oi=nt.nodes.new('ShaderNodeObjectInfo');nt.links.new(oi.outputs['Color'],mix.inputs[2]);nt.links.new(current,mix.inputs[1]);nt.links.new(mix.outputs[0],bs.inputs[0])
# Recolor only red donor paint via its original per-face atlas samples. Wheels/glass stay intact.
import numpy as np
donormats=list(me.materials)
tinted=b.data.materials.new('Per-instance vehicle enamel');tinted.use_nodes=True
nst=tinted.node_tree;oi=nst.nodes.new('ShaderNodeObjectInfo');bs2=nst.nodes.get('Principled BSDF');nst.links.new(oi.outputs['Color'],bs2.inputs['Base Color']);bs2.inputs['Metallic'].default_value=.19;bs2.inputs['Roughness'].default_value=.32
me.materials.append(tinted); paintidx=len(me.materials)-1
uv0=me.uv_layers.active.data; texcache={}
for pol in me.polygons:
 m=donormats[pol.material_index];ims=[n.image for n in m.node_tree.nodes if getattr(n,'image',None)] if m and m.node_tree else []
 if not ims:continue
 im=ims[0]
 if im.name not in texcache:
  pix=np.empty(im.size[0]*im.size[1]*4,dtype=np.float32);im.pixels.foreach_get(pix);texcache[im.name]=pix.reshape(im.size[1],im.size[0],4)
 u0=uv0[pol.loop_start].uv;pix=texcache[im.name];rr,gg,bb,_=pix[int(u0.y*im.size[1])%im.size[1],int(u0.x*im.size[0])%im.size[0]]
 if rr>.1 and rr>gg*1.5 and rr>bb*1.75:pol.material_index=paintidx
# normalize donor from real bounds so wheel contact is exactly 0
vs=[v.co for v in me.vertices];lo=V([min(v[i] for v in vs) for i in range(3)]);hi=V([max(v[i] for v in vs) for i in range(3)]);me.transform(M.Translation((-((lo.x+hi.x)/2),-((lo.y+hi.y)/2),-lo.z)))
sc=10.2/(hi.y-lo.y);sed.scale=(sc,)*3
sed.color=(.04,.35,1,1);bay=E('Departing compact • opens original space');sed.parent=bay
for y in [6.3,-16.2]:
 for j in [-5,-4,-3,-2,-1,1,2,3,4,5]:
  if (y<0 and j in [-1,1]) or (y>0 and j in [1,2]):continue
  cp=sed.copy();s.collection.objects.link(cp);cp.name='Market commuter';cp.parent=None;cp.location=(j*7.,y,0);cp.rotation_euler.z=pi if y>0 else 0;cp.color=((*[(.83,.15,.12),(.08,.26,.32),(.88,.78,.44),(.18,.44,.36),(.9,.91,.94)][(j+7)%5],1))
cart=loadmodel(props/'cart.glb','CC0 shopping trolley • master');cm=cart.data
heightcolor(cart,([steel,chrome,rubber,red],lambda p,c:2 if p.z<.082 else 3 if p.z>.31 and p.y>.13 else 1 if min(c)>.25 else 0))
# Merge one genuine trolley with its red handle and wire side rims, then instance its exact mesh 200 times.
# Keep the licensed trolley's original wheels/chassis. The donor has opaque plastic
# basket panels; the supplied shopping-cart train reads as wire, so remodel the
# basket in native geometry rather than presenting a pile of opaque crates.
wirebm=bmesh.new();wirebm.from_mesh(cm);bmesh.ops.delete(wirebm,geom=[f for f in wirebm.faces if f.calc_center_median().z>.158],context='FACES');wirebm.to_mesh(cm);wirebm.free();cm.update()
for v in cm.vertices:v.co*=5.1
rod=beam('Cart return • recognizable red grip',(-.80,1.07,1.88),(.80,1.07,1.88),.12,red)
pieces=[cart,rod]
for side in [-1,1]:
 x=side*.69
 pieces.append(beam('Handle rising chrome rail',(x*.88,.65,.66),(x,1.07,1.88),.075,steel))
 for height in [0,.40,1.0]:
  zz=.87+height*.69; sx=side*(.57+.17*height);a=-.74-.24*height;z=.70+.16*height
  pieces.append(beam('Open wire horizontal side',(sx,a,zz),(sx,z,zz),.062 if height in [0,1] else .033,steel))
 for j in range(8):
  u=j/7;pieces.append(beam('Open basket • vertical wire',(side*.57,-.74+u*1.44,.87),(side*.74,-.98+u*1.84,1.56),.036,chrome))
for side in [-1,1]:
 yy=(-.98 if side<0 else .86);yy0=(-.74 if side<0 else .70)
 for u in [0,.4,1.]:
  x=.57+.17*u;y=yy0+(yy-yy0)*u
  pieces.append(beam('Open basket crossbar',(-x,y,.87+.69*u),(x,y,.87+.69*u),.058 if u in [0,1] else .034,steel))
 for j in range(6):
  u=-1+2*j/5;pieces.append(beam('Shopping cage / wire',(u*.57,yy0,.87),(u*.74,yy,1.56),.033,chrome))
for j in range(7):
 y=-.72+.23*j;pieces.append(beam('Wire basket floor',(-.57,y,.865),(.57,y,.865),.035,chrome))
b.ops.object.select_all(action='DESELECT')
for o in pieces:o.select_set(True)
b.context.view_layer.objects.active=cart;b.ops.object.join();cart=b.context.object;cart.name='Cart 001 • first contact'
# Coherent queue. Wheels rest on asphalt at t<=31.2. A short nudge propagates down
# the handles; all carts then follow a bounded arc into a comic pile on the truck bed.
CARTS=[];rng=random.Random(14);count=200
for i in range(count):
 o=cart if i==0 else cart.copy()
 if i:o.animation_data_clear()
 if i:s.collection.objects.link(o);o.name='Cart %03d • same queue'%(i+1)
 k=i/(count-1);x=-10.0+k*32.0;y=-3.6
 pocket=i%22;layer=i//22;destx=((pocket%6-2.5)*.84+sin(i*1.29)*.34)*(1-.075*layer);desty=((pocket//6-.8)*1.26+sin(i*2)*.24)*(1-.060*layer)
 start=31.17+i*.0067;land=33.65+1.2*k
 path=[(0,x,y,0,90),(start,x,y,0,90),(start+.15,x+.27,y+.10,.04,87),(start+.42,x+.92,y+.40,.46,78),(start+.89,x*.78,y+.95,3.58+k*.74,70+12*sin(i)),(land-.32,destx*.65+x*.08,4.2+desty,6.8+layer*.66,10*(i%4)),(land,destx,5.65+desty,3.62+layer*.65,4*(i%5)),(land+.14,destx+.04,5.65+desty,3.71+layer*.65,4*(i%5)),(land+.28,destx,5.65+desty,3.62+layer*.65,4*(i%5)),(35.45,destx,5.65+desty,3.62+layer*.65,4*(i%5)),(36.9,destx+7.2,6.85+desty,3.62+layer*.65,4*(i%5)),(38.0,destx+9.2,7.1+desty,3.62+layer*.65,4*(i%5)),(46.18,destx+9.2,7.1+desty,3.62+layer*.65,4*(i%5))]
 transform(o,path);linears(o);CARTS.append(o)
# Physical acting, trajectory and contacts live in the world, not in screen-space.
transform(bay,[(0,0,7.5,0,180),(5.0,0,7.5,0,180),(5.75,0,3.8,0,173),(6.4,1.3,-2.,0,130),(7.3,9.7,-5.25,0,93),(8.4,29,-5.2,0,90),(46.2,51,-5.2,0,90)])
transform(truck,[(0,38,-6.5,0,-90),(8.1,38,-6.5,0,-90),(8.7,21,-6.5,0,-90),(9.65,8.2,-5.65,0,-110),(10.34,2.15,-2.6,0,-143),(11.13,.13,3.95,0,-174),(11.73,0,8.3,0,-180),(12.15,0,8.15,0,-180),(35.45,0,8.15,0,-180),(36.90,7.2,9.35,0,-180),(38,9.2,9.6,0,-180),(46.2,9.2,9.6,0,-180)])
for t,p,rr in [(0,0,0),(10.95,-2.2,.7),(11.75,3.2,-.9),(12.02,-1.2,.4),(12.3,0,0),(19.7,0,0),(20.2,1.1,0),(20.5,-1.7,0),(20.9,1.1,0),(21.2,0,0),(33.6,0,0),(34.,-2.8,2.3),(34.32,1.5,-1.5),(34.65,-2.1,.85),(35.1,-.74,-.40),(35.45,-.5,0),(36.2,-.5,-1.0),(37.9,-.5,0),(46.2,-.5,0)]:
 K(truckrock,t,'rotation_euler',(r(p),r(rr),0))
transform(toy,[(0,-21,-8,0,85),(.72,-20.9,-8,0,85),(2.3,-15.5,-7.6,0,87),(4.6,-8.6,-7.25,0,84),(5.45,-5.1,-6.9,0,79),(6.3,-3.0,-6.25,0,60),(7,-2.28,-5.78,0,48),(8.4,-2.28,-5.78,0,48),(9.1,-2.14,-5.20,0,18),(10.4,-2.22,-4.8,0,-8),(11.7,-2.38,-4.72,0,-12),(25.6,-2.38,-4.72,0,-12),(26.35,-2.7,-5.72,0,-74),(27.36,-6.9,-6.34,0,-87),(28.35,-12.8,-6.0,0,-107),(29.15,-15.1,-5.25,0,-163),(29.85,-15.0,-4.32,0,-224),(30.5,-15.10,-3.65,0,-267),(30.87,-14.025,-3.6,0,-270),(31.17,-12.74,-3.6,0,-270),(31.32,-12.55,-3.6,0,-270),(31.6,-13.14,-3.6,0,-270),(35.6,-13.14,-3.6,0,-270),(36.6,-10,-4.2,0,-279),(37.6,-6.3,-5.4,0,-271),(38.55,-2.6,-4.35,0,-225),(39.32,-.58,-1.4,0,-191),(40.15,0,3.75,0,-180),(40.69,0,6.50,0,-180),(40.92,0,6.35,0,-180),(46.2,0,6.35,0,-180)])
# Very slight suspension response, not moving the ground map.
for t,z in [(0,0),(5.5,-.02),(5.85,.012),(6.4,0),(10.37,-.052),(10.68,.034),(10.9,0),(21.55,0),(21.88,-.05),(22.0,0),(30.95,0),(31.16,-.065),(31.25,.03),(31.46,-.015),(31.62,0),(40.66,-.05),(40.9,.024),(41.12,0)]:K(toybody,t,'location',(0,0,z))
def theta(track):
 return [(tm,r(dg)) for tm,dg in track]
def yawroot(o,pts,basez):
 for t,x,y,yaw,bob in pts:
  K(o,t,'location',(x,y,basez+bob));K(o,t,'rotation_euler',(0,0,r(yaw)))
# Actors walk at distinct cadences; each joint remains its original R6 transform.
sx0,sy0=-22,-5.25;dx0,dy0=-25.55,-2.65
walkend=5.2;sonwalk=[];dadwalk=[]
for j in range(24):
 t=walkend*j/23;u=t/walkend;bob=.025*(1-cos(u*12*pi))
 sonwalk.append((t,sx0+u*16.25,sy0+.23*u,87,bob));dadwalk.append((t,dx0+u*16.15,dy0+.08*u,85,.029*(1-cos(u*10*pi))))
yawroot(son,sonwalk+[(6.2,-5.3,-5,63,0),(8.26,-5.12,-5.0,38,0),(9.4,-5.3,-4.65,-9,.02),(11.7,-5.55,-4.48,-14,0),(14.2,-5.59,-4.51,-13,0),(15.5,-5.58,-4.5,16,0),(17.5,-5.6,-4.49,-14,0),(26.5,-5.65,-4.44,-14,0),(27.3,-5.68,-4.43,-64,0),(31.4,-5.68,-4.44,-73,0),(33.4,-5.75,-4.40,20,.04),(35.45,-5.72,-4.4,38,0),(38.2,-2.9,-1.45,137,.04),(40.85,2.4,6.01,123,.04),(41.25,3.0,6.2,165,0),(44.2,3.0,6.2,164,0),(44.8,2.8,6.25,171,.02),(46.2,2.8,6.25,173,0)],2.76)
yawroot(dad,dadwalk+[(6.3,-8.45,-2.55,49,0),(10,-8.4,-2.45,34,0),(11.7,-8.44,-2.47,26,0),(18,-8.44,-2.47,29,.01),(26.55,-8.43,-2.48,26,0),(29.1,-8.4,-2.51,-38,0),(31.8,-8.43,-2.52,-52,0),(34.45,-8.41,-2.52,27,0),(39,-8.40,-2.52,37,0),(46.2,-8.4,-2.52,40,0)],.72)
def rad3(tr):return [(a,*v) for a,v in tr]
for lr,sg in [('Left',-1),('Right',1)]:
 leg=b.data.objects['Son '+lr+' Leg'];arm=b.data.objects['Son '+lr+' Arm']
 for j in range(25):
  t=walkend*j/24;phase=j*pi/2
  K(leg,t,'rotation_euler',(r(sg*27*sin(phase)),0,0));K(arm,t,'rotation_euler',(r(-sg*24*sin(phase)),r(-sg*4),0))
 for t,xx,yy in [(5.5,0,5),(8.55,0,5),(9.16,-28,10),(10.2,-43 if sg==1 else -8,18),(12.39,-24,9),(13.72,-8,5),(14.45,-52,24),(15.4,-35,11),(16.7,-14,8),(17.8,-29,14),(18.6,-8,5),(21.45,-16,6),(23.2,-40,13),(24.7,-12,6),(26.4,-4,7),(28.3,-18,5),(31.4,-35,15),(32.3,-58,24),(34.6,-85,14),(35.7,-35,9),(36.6,-8,5),(40.8,-11,7),(42,-18,12),(43.3,-48 if sg==-1 else -8,22),(44.65,-64 if sg==1 else -10,20),(45.5,-51 if sg==1 else -11,17),(46.2,-45 if sg==1 else -10,16)]:
  K(arm,t,'rotation_euler',(r(xx),r(yy*sg),0))
 for t in [5.55,36.5,37,37.6,38.2,38.8,39.4,40,40.6,41.2,46.18]:
  phase=(t-36.5)*2*pi/.76;K(leg,t,'rotation_euler',(r(sg*28*sin(phase) if 36.6<t<41.2 else 0),0,0))
# Native muscular Dad bones rotate in REST-basis, not arbitrary new FK solvers.
def dadrot(bone,t,rx=0,ry=0,rz=0):
 p=dad.pose.bones[bone];orient=p.bone.matrix_local.to_quaternion();p.rotation_mode='QUATERNION';p.rotation_quaternion=orient.inverted()@Q((0,0,1),r(rz))@Q((0,1,0),r(ry))@Q((1,0,0),r(rx))@orient;p.keyframe_insert('rotation_quaternion',frame=frame(t))
for side,sg in [('Left',-1),('Right',1)]:
 for j in range(21):
  t=5.2*j/20; ph=j*pi/2; dadrot(side+' Leg',t,sg*18*sin(ph));dadrot(side+' Arm',t,-sg*13*sin(ph),-sg*12)
 for t,rx,ry in [(5.55,0,11),(8.55,0,11),(10.4,-8,16),(13.3,0,12),(16,-15,19),(18.0,-9,11),(23.8,-14,15),(26.1,-4,12),(31.7,-16,14),(34,-28,18),(35.5,-13,15),(38,0,13),(42,-9,13),(46.2,0,13)]:dadrot(side+' Arm',t,rx,-sg*ry)
 for t in [5.5,46.18]:dadrot(side+' Leg',t)
tilt(b.data.objects['Son Head'],[(0,2,0,-13),(1.5,-4,0,5),(4.5,3,0,6),(6,8,0,-13),(8.75,-7,0,15),(10.4,-12,0,29),(13.4,-2,0,4),(14.4,-10,2,-8),(15.5,-2,0,-12),(17.5,8,3,-20),(23,4,-4,-3),(26.4,9,0,-28),(31.17,6,0,-30),(32.7,-22,0,18),(35,2,0,16),(39.4,8,1,6),(43.7,5,0,-18),(45,-7,0,0),(46.2,-4,0,5)])
for t,ang in [(0,0),(5,6),(8.8,10),(11.7,16),(15.0,-8),(21.7,9),(27.8,-7),(31.6,-16),(33.0,10),(34.6,17),(40.1,12),(46.2,0)]:dadrot('Head',t,4 if t<31.5 else -5,0,ang)
# Baby looks first; actual shoulder rotation carries the hand above the little horn.
tilt(b.data.objects['Baby Sister Head'],[(0,2,0,4),(6.5,3,0,-5),(8.6,-4,0,16),(11.4,-14,-5,18),(13.6,3,0,12),(14.2,-9,0,9),(19.4,-6,0,18),(21.2,13,-3,2),(21.9,7,0,0),(23,-8,0,3),(26.25,-4,0,-28),(27.2,4,0,-4),(30.8,5,0,0),(31.3,-12,0,0),(32.25,-20,-3,6),(38.1,2,0,0),(40.8,-13,0,3),(41.4,3,0,0),(43.1,-5,0,-13),(46.2,-2,0,5)])
tilt(b.data.objects['Baby Sister Right Arm'],[(0,-58,-7,2),(13.5,-61,-6,0),(21.34,-58,-5,0),(21.57,-79,-12,-22),(21.73,-72,-14,-32),(21.91,-54,-7,-15),(22.17,-73,-12,-31),(22.42,-58,-6,0),(30.51,-71,-9,-6),(31.39,-59,-6,0),(40.5,-58,-6,0),(40.91,-76,-14,-31),(41.18,-58,-6,0),(42.63,-30,-4,0),(42.86,-47,-5,-12),(43.20,-86,-8,-15),(43.47,-81,-7,-18),(44.7,-80,-7,-17),(45.40,-68,-5,-8),(46.1,-63,-5,-6)])
tilt(b.data.objects['Driver Head'],[(t,x,y,-zz) for t,x,y,zz in [(0,2,0,-3),(11.5,2,0,-4),(12.2,-9,-4,37),(13.7,-4,-1,33),(15.5,5,0,22),(17.45,-12,-5,37),(18.2,-18,-7,44),(19.35,-4,-6,29),(20.2,4,0,7),(22.65,-9,0,18),(23.30,-19,1,10),(23.65,-10,-4,13),(24.00,-23,5,16),(24.36,7,-2,11),(24.75,25,0,0),(25.13,24,1,0),(25.55,4,-3,15),(26.2,-4,-1,21),(31.5,-3,-2,25),(33.4,-12,-5,19),(34.4,-19,3,9),(35.7,8,-1,3),(39,-1,0,22),(42,3,0,32),(46.2,3,0,25)]])
for t,x,y,z,rx in [(0,-1.13,-.42,3.52,0),(11.65,-1.13,-.42,3.52,0),(12.4,-1.38,-.48,3.48,-3),(17.35,-1.36,-.45,3.50,0),(18.2,-1.5,-.58,3.44,-1),(19.4,-1.18,-.48,3.51,0),(22.6,-1.14,-.42,3.52,0),(23.6,-1.1,-.30,3.57,-12),(24.09,-1.14,-.43,3.52,0),(24.6,-1.15,-.78,3.54,21),(24.91,-1.16,-1.01,3.46,53),(25.15,-1.16,-.94,3.46,48),(25.52,-1.13,-.5,3.49,6),(26.3,-1.13,-.42,3.52,0),(33.7,-1.15,-.40,3.56,-9),(34.2,-1.13,-.34,3.56,-14),(34.65,-1.1,-.49,3.48,10),(35.4,-1.13,-.45,3.52,3),(45.8,-1.13,-.42,3.52,0)]:
 K(karen,t,'location',(x,y,z));K(karen,t,'rotation_euler',(r(rx),0,0))
# Original graphical *diegetic* horn vibrations, placed at impact; no dialogue/caption reliance.
for who,pt,pa,col,times in [('toy',(0,-2.02,1.65),toybody,pinklight,[21.72,22.16,40.97]),('truck',(-.88,-3.58,3.54),truckrock,chalk,[20.3,24.89,25.04])]:
 for select,tm in enumerate(times):
  for jj in range(2):
   ob=torus(who+' • horn pulse',pt,.36,.028,col,pa,pi/2); k=tm+.075*jj
   for tt,hs in [(0,True),(k-.007,True),(k,False),(k+.29,False),(k+.30,True)]:ob.hide_render=hs;ob.keyframe_insert('hide_render',frame=frame(tt))
   for tt,sc0 in [(k,.55),(k+.28,2.60 if who=='toy' else 3.65)]:
    K(ob,tt,'scale',(sc0,)*3);K(ob,tt,'location',(pt[0],pt[1]-(tt-k)*2.0,pt[2]))
for obj in [son,dad,toy,truck,truckrock,bay,karen,*son.children,*baby.children,*karen.children]:linears(obj)
# Fit the actual evaluated R6 support geometry, rather than sliding a translated
# root through generic cycling legs. Plant XY of a foot patch, support Z on the
# real lot and keep the existing pivots and six rigid body sections unchanged.
# Calibrate on the native rest pose then sample every opening frame.
def plantar(foot,dep,indices=None):
 o=foot.evaluated_get(dep);me=o.to_mesh();v=[o.matrix_world@z.co for z in me.vertices];o.to_mesh_clear()
 zmin=min(z.z for z in v)
 if indices is None:indices=[j for j,u in enumerate(v) if u.z-zmin<.045]
 cc=sum((v[j] for j in indices),V())/len(indices)
 return zmin,cc,indices
ground=-.020+ .010
s.frame_set(frame(5.6))
pd={}
for rootrole,bb,names,amp,x0,y0,tt in [(son,'SON',('Son | Left Leg','Son | Right Leg'),1.84,sx0,sy0,16.25),(dad,'DAD',('Left Leg | sculpt','Right Leg | sculpt'),2.72,dx0,dy0,16.15)]:
 dd=b.context.evaluated_depsgraph_get();fe=[b.data.objects[n] for n in names];ids=[plantar(o,dd)[2] for o in fe]
 pd[bb]={'root':rootrole,'feet':fe,'ids':ids,'lever':amp,'start':(x0,y0),'travel':tt,'prevstep':None,'anchor':None,'bias':V((0,0,0))}
steps=10
for fr in range(1,frame(5.2)+1):
 tm=(fr-1)/60; u0=min(tm/5.2,1-1.e-8);step=int(u0*steps);u=u0*steps-step;fc=(1-cos(pi*u))/2
 # Faster transfer through midstance; foot velocity vanishes at contact swaps.
 for key,data in pd.items():
  obj=data['root'];dist=data['travel']/steps;angle=math.asin(max(-.94,min(.94,(fc-.5)*dist/data['lever'])));side0=(step+(1 if key=='DAD' else 0))%2
  for j,side in enumerate(['Left','Right']):
   th=angle if j==side0 else -angle + r(3.0)*sin(2*pi*u)
   if key=='SON':K(b.data.objects['Son '+side+' Leg'],tm,'rotation_euler',(th,0.,0.))
   else:dadrot(side+' Leg',tm,math.degrees(th))
  dxy=.23 if key=='SON' else .08;xx=data['start'][0]+(step+fc)*dist;yy=data['start'][1]+dxy*(step+fc)/steps
  basez=2.76 if key=='SON' else .72;K(obj,tm,'location',(xx+data['bias'].x,yy+data['bias'].y,basez))
  K(obj,tm,'rotation_euler',(0,0,math.atan2(data['travel'],-dxy)))
 s.frame_set(fr);dg=b.context.evaluated_depsgraph_get()
 for key,data in pd.items():
  obj=data['root'];side0=(step+(1 if key=='DAD' else 0))%2
  pz,center,_=plantar(data['feet'][side0],dg,data['ids'][side0]);vv=obj.location.copy()
  if data['prevstep']!=step:data['anchor']=center.copy();data['prevstep']=step
  delta=data['anchor']-center;vv.x+=delta.x;vv.y+=delta.y;vv.z+=ground-pz
  if u>.998:data['bias'].x+=delta.x;data['bias'].y+=delta.y
  K(obj,tm,'location',vv)
for ob in [son,dad,*son.children]:linears(ob)

sys.path.insert(0,str(P));from v2_end_patch import route_and_print;route_and_print(s)
# The camera reads world positions. Shots share the one world, vehicles and actors.
# Aim tuples: shot start, and story landmarks (weighted point products defined below),
# stable world direction from subject, and requested vertical framing span in unit lengths.
def wp(ob,offset=(0,0,0)):return ob.matrix_world @ V(offset)
hson=b.data.objects['Son | Head'];hdriver=b.data.objects['Driver | Head'];hbaby=b.data.objects['Baby Sister | Head']
def target(nm):
 if nm=='kid':return wp(toybody,(0,-.1,1.65))
 if nm=='baby':return wp(hbaby,(0,-.48,0))
 if nm=='toynose':return wp(toybody,(0,-1.0,1.40))
 if nm=='eyes':return wp(toybody,(0,-1.78,1.53))
 if nm=='signal':return wp(signal)
 if nm=='horn':return wp(toybody,(0,-.59,1.7))
 if nm=='boy':return wp(son,(0,0,.16))
 if nm=='boyface':return wp(hson,(0,-.49,0))
 if nm=='dad':return wp(dad,(0,0,2.65))
 if nm=='truck':return wp(truckrock,(0,.2,2.95))
 if nm=='nose':return wp(truckrock,(0,-5.8,2.9))
 if nm=='revtail':return wp(truckrock,(0,5.45,1.55))
 if nm=='driver':return wp(hdriver,(0,-.44,.00))
 if nm=='cab':return wp(truckrock,(-1.06,-.84,4.26))
 if nm=='rear':return wp(truckrock,(0.,4.57,4.2))
 if nm=='sedan':return wp(bay,(0,0,1.5))
 if nm=='spot':return V((0,4.5,.18))
 if nm=='startcart':return wp(CARTS[0],(0,0,.88))
 if nm=='midcart':return wp(CARTS[95],(0,0,.85))
 if nm=='endcart':return wp(CARTS[-1],(0,0,.83))
 if nm=='air':return wp(CARTS[45],(0,0,.90))
 if nm=='pile':return wp(CARTS[167],(0,0,1.02))
 if nm=='plate':return wp(tag,(-.43,-.15,.25))
 raise KeyError(nm)
# Offset may be given relative to an actor; avoid windshield glass in cab shots.
def resolve_dir(key):
 if isinstance(key,str):
  tag,vals=key.split(':');o={'toy':toy,'pickup':truck,'boy':son}[tag];vec=V([float(c) for c in vals.split(',')]);return (o.matrix_world.to_quaternion()@vec).normalized()
 return V(key).normalized()
def camfor(start,end,subjects,offset,span,extra=0,focus=1.0):
 obj=b.data.cameras.new('CAM '+str(start));cam=b.data.objects.new('SHOT %02d'%len(s.timeline_markers),obj);s.collection.objects.link(cam)
 obj.lens=33.0 if not TWO else 36.0;obj.sensor_fit='VERTICAL';obj.sensor_height=32;obj.clip_start=.08;obj.clip_end=350
 marker=s.timeline_markers.new('cut %05.2f'%start,frame=frame(start));marker.camera=cam
 landmarks=subjects.split('+');weights=[1.]*len(landmarks)
 # Most precision coverage is on one or two nearby objects, not the distant spectator.
 for it in range(len(landmarks)):
  if '*' in landmarks[it]:
   nm,w=landmarks[it].split('*');landmarks[it]=nm;weights[it]=float(w)
 substeps=max(3,min(22,math.ceil((end-start)*4)))
 for idx in range(substeps+1):
  u=idx/substeps;t=start+(end-start-1/60)*u;s.frame_set(frame(t))
  pts=[target(n) for n in landmarks];ctr=sum((q*w for q,w in zip(pts,weights)),V())/(sum(weights))
  rz=resolve_dir(offset);z=V((0,0,1));side=z.cross(rz).normalized()
  # V2 motivated lateral slide/depth. V1 replicates harder eye-line cuts.
  orient=(rz+side*(extra*(u-.5))).normalized()
  q=(-orient).to_track_quat('-Z','Y');xhat=q@V((1,0,0));yhat=q@V((0,1,0));dist=max(1.,span*obj.lens/obj.sensor_height)
  for p in pts:
   v=p-ctr;dist=max(dist,abs(v.dot(xhat))/.205+v.dot(orient)+.8,abs(v.dot(yhat))/.395+v.dot(orient)+.70)
  # Physical occlusion checks at shot start; orbit only when real projected landmark is blocked.
  if idx==0:activecorrection=None
  def orient_test(yaw,lift):
   test=Q((0,0,1),r(yaw))@orient;test.z+=lift;test.normalize();tq=(-test).to_track_quat('-Z','Y');rx=tq@V((1,0,0));ry=tq@V((0,1,0));dd=max(1.,span*obj.lens/obj.sensor_height)
   for pp in pts:
    v=pp-ctr;dd=max(dd,abs(v.dot(rx))/.205+v.dot(test)+.8,abs(v.dot(ry))/.395+v.dot(test)+.7)
   eye=ctr+test*dd;depg=b.context.evaluated_depsgraph_get();score=0
   for pp,name,weight in zip(pts,landmarks,weights):
    vv=pp-eye;hit,p0,_,_,who,_=s.ray_cast(depg,eye,vv.normalized(),distance=max(.03,vv.length-.18))
    if not hit:score+=weight;continue
    who=who.original;anc=who
    while anc.parent:anc=anc.parent
    what=anc.name;own=False
    if name in ('kid','toynose','eyes','signal','horn','plate'):own=anc==toy
    if name=='baby':own=who.name.startswith('Baby Sister') or who==hbaby
    if name in ('boy','boyface'):own=anc==son
    if name=='dad':own=anc==dad
    if name in ('truck','nose','revtail','rear'):own=anc==truck
    if name in ('cab','driver'):own=(who.name.startswith('Driver') or who==hdriver)
    if name in ('startcart','midcart','endcart','air','pile'):own=what.startswith('Cart ')
    if name=='sedan':own=anc==bay
    if name=='spot':own=who.name.startswith(('Paint','Asphalt'))
    if own:score+=weight
   return score,dd,tq,test
  if activecorrection is None:
   tested=[(orient_test(a,h)[0]-.0003*abs(a)-.012*h,a,h) for a,h in [(0,0),(-22,.04),(22,.04),(-45,.13),(45,.13),(-65,.26),(65,.26),(0,.38),(0,.71),(-87,.34),(87,.34)]]
   _,aa,hh=max(tested);activecorrection=(aa,hh)
  _,dist,q,orient=orient_test(*activecorrection)
  # specified subject fit covers phone safe crop; animation keys retain gentle ease only.
  dist*=1+(focus-1)*u;cam.location=ctr+orient*dist;cam.rotation_euler=q.to_euler()
  cam.keyframe_insert('location',frame=frame(t));cam.keyframe_insert('rotation_euler',frame=frame(t))
 linears(cam);return cam
v1=[
(0,'kid+boy*.55','toy:-.70,-1.5,.60',10),(.93,'kid','toy:-.82,-1.30,.45',6.4),(2.60,'kid+boy+dad*.52',(1.1,-1.50,.63),13.0),(4.02,'kid+dad+boy',(1,-1.35,.34),15),
(5.20,'kid+sedan*.60+spot*.40',(1.1,-1.5,2.7),25.3),(6.40,'signal','toy:1.35,-.68,.33',5.3),(7.02,'kid+spot*.30',(1.5,-1.0,1.1),12.7),
(8.63,'nose','pickup:.60,-1.7,.05',11.5),(9.63,'kid+truck*.85',(1.3,-1.9,2.1),24.2),(11.33,'kid+truck*.78',(-.82,-1.45,.51),22),
(12.02,'driver','pickup:-1.88,-.55,.18',3.58),(13.55,'baby','toy:-.32,-1.5,.26',4.16),(14.37,'boyface','boy:.10,-1.55,.10',5.55),(15.21,'kid+truck*.62',(1.1,-1.5,.42),20.8),(16.67,'baby+boyface*.32','toy:-.36,-1.6,.42',8),
(17.62,'driver','pickup:-1.75,-.40,.18',3.52),(18.55,'cab','pickup:-1.82,-.66,.43',6.7),(20.15,'revtail','pickup:.70,1.65,.13',11.4),(21.34,'baby+horn*.55','toy:.43,-1.5,.43',4.67),
(22.88,'driver','pickup:-1.9,-.38,.18',3.69),(24.18,'driver+cab*.33','pickup:-1.91,-.64,.26',4.72),(25.32,'cab','pickup:-1.89,-.86,.31',9.55),
(26.44,'kid','toy:.35,-1.32,.77',8.7),(27.80,'kid+startcart*.48',(-1.5,-1.18,.8),13.7),(28.48,'startcart+endcart',(-.3,-.12,4),26.4),
(30.01,'toynose+startcart',(-.06,-1.4,.28),7.2),(31.34,'midcart+air*.55',(.13,-1.7,.35),18.5),(32.69,'air+rear*.52',(-1.28,-1.75,.67),23.5),
(33.90,'rear+pile*.50','pickup:.71,1.41,.57',19.0),(35.10,'truck+spot*.37',(1.20,-1.5,1.19),25.2),(36.66,'spot+kid*.45+truck*.30',(1.05,-1.25,2.42),30.4),
(38.10,'kid','toy:-.68,-1.37,.60',8.8),(39.36,'kid+spot*.15',(.55,-1,2.6),12.3),(40.57,'baby+horn*.40','toy:-.61,-1.37,.36',4.54),
(41.88,'driver+pile*.16','pickup:-1.80,-.47,.32',5.38),(43.13,'plate+kid*.24','toy:.10,-1.48,.68',3.40),(44.70,'boyface','boy:.10,-1.45,.11',6.22)]
v2=[
(0,'eyes','toy:.24,-1.5,.12',3.64,.14,1.34),(1.48,'kid+boy+dad*.58',(-1.20,-1.65,.53),13.2,.25,.94),
(4.35,'kid+spot+sedan*.5',(0.05,1.10,2.33),27.2,.18,1.0),(6.24,'signal+baby*.48','toy:1.40,-.88,.21',4.73,-.16,.96),
(8.60,'nose+kid*.58',(-.84,-1.8,.18),20.6,-.13,1.0),(10.24,'kid+truck*.8',(-.49,-.39,2.83),25.3,.15,.95),
(12.00,'driver','pickup:-1.68,-.92,.28',3.95,.28,.95),(13.44,'baby+eyes*.30','toy:.85,-1.52,.22',4.65,-.2,1),(14.58,'boyface+kid*.22','boy:.51,-1.55,.15',7.7,.18,1),
(16.64,'kid+truck*.73',(.65,-1.4,.12),18.8,.26,.94),(18.00,'driver','pickup:-1.86,-.34,.11',4.13,-.2,1.06),
(20.00,'revtail+toynose*.24',(-1.14,-1.52,.19),15.8,.14,1.0),(21.42,'horn+baby*.45','toy:-.92,-.97,.62',3.95,.16,1.04),
(22.91,'driver','pickup:-1.4,-1.17,.33',4.28,-.18,1),(24.58,'driver+cab*.52','pickup:-1.76,-.33,.40',4.65,.20,1.13),
(26.36,'kid+startcart*.38',(-.4,-1.53,1.50),11.5,-.24,1.12),(28.37,'startcart+endcart*.65',(-1.01,-.55,.34),19.6,.30,.97),
(30.03,'startcart+eyes',(.05,-1.4,.15),5.27,.18,1),(31.50,'air+midcart*.48',(.49,-1.69,.42),14.9,-.24,1.08),
(32.70,'air+rear*.54',(1.07,-.58,1.44),22,.28,1.05),(34.03,'pile+driver*.60','pickup:-1.77,-1.31,.92',14.5,.3,1.10),
(35.65,'truck+spot*.55',(-1.46,-1.19,.88),25.25,-.25,.98),(37.50,'kid+spot*.42',(.34,1.12,1.65),18.7,.28,.92),
(39.32,'kid','toy:-.7,-1.57,.22',7.7,.24,.90),(40.78,'baby+horn*.26','toy:.9,-1.15,.30',4.02,-.2,1.12),
(41.80,'driver','pickup:-1.51,-.68,.36',4.94,.24,1),(43.08,'plate+boyface*.12','toy:.49,-1.52,.66',3.90,.16,.97),
(44.79,'boyface+kid*.16','boy:-.55,-1.55,.27',6.9,-.25,.95)]
rows=v2 if TWO else v1
for i,row in enumerate(rows):camfor(row[0],rows[i+1][0] if i+1<len(rows) else N/fps,*row[1:])
# Sky/backplate gradient evaluated in Blender, plus a real soft directional sun/rim.
world=b.data.worlds.new('Clear late summer • '+version);s.world=world;world.use_nodes=True
nt=world.node_tree;bg=nt.nodes.get('Background');tx=nt.nodes.new('ShaderNodeTexCoord');se=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tx.outputs['Normal'],se.inputs[0]);ramp=nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.00;ramp.color_ramp.elements[0].color=(.64,.82,1,1)
ramp.color_ramp.elements[1].position=.85;ramp.color_ramp.elements[1].color=(.11,.48,.77,1);nt.links.new(se.outputs['Z'],ramp.inputs[0]);nt.links.new(ramp.outputs['Color'],bg.inputs[0]);bg.inputs['Strength'].default_value=.57 if not TWO else .61
def light(n,type,p,rot,en,col,sz=1):
 l=b.data.lights.new(n,type);o=b.data.objects.new(n,l);s.collection.objects.link(o);o.location=p;o.rotation_euler=rot;l.energy=en;l.color=col
 if type=='SUN':l.angle=r(sz)
 elif type=='AREA':l.shape='DISK';l.size=sz
 return o
light('Key sun • projected soft shadows','SUN',(0,0,35),(r(26),r(-26 if not TWO else -34),r(-29)),3.2,(1,.92,.79) if not TWO else (1,.89,.72),8)
# Sky/ambient in all shots; a single broad area adds nice eyes/cab modelling on close views.
ll=light('Forecourt softbox bounce','AREA',(0,-11,14),(r(24),0,0),1700,(.86,.92,1),16)
# Separate sky colour from soft lighting so the city is blue behind white objects, not a gray overcast.
sky=nt.nodes.new('ShaderNodeBackground');sky.inputs['Color'].default_value=(.065,.43,.77,1);sky.inputs['Strength'].default_value=.90
pathnode=nt.nodes.new('ShaderNodeLightPath');sw=nt.nodes.new('ShaderNodeMixShader');nt.links.new(pathnode.outputs['Is Camera Ray'],sw.inputs[0]);nt.links.new(bg.outputs[0],sw.inputs[1]);nt.links.new(sky.outputs[0],sw.inputs[2]);nt.links.new(sw.outputs[0],nt.nodes.get('World Output').inputs[0])
# Soft off-camera fill at the cabin opening and the small coupe face. Local, not a whole frame grade.
for pa,pos,aim,wat,sz,coll in [(truckrock,(-4.0,-2.6,5.0),(-1.13,-.5,4.5),135,2.8,(1,.91,.78)),(toybody,(1.7,-2.0,3.0),(0,.08,1.95),43,1.35,(1,.94,.85))]:
 lt=light('Local window fill','AREA',(0,0,0),(0,0,0),wat,coll,sz);lt.parent=pa;lt.location=pos;lt.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler()
s.view_settings.view_transform='AgX';s.view_settings.exposure=.15
engine=os.environ.get('JAX_ENGINE','CYCLES');s.render.engine=engine
if engine=='CYCLES':
 s.cycles.samples=int(os.environ.get('JAX_SPP','5'));s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.transmission_bounces=1;s.cycles.transparent_max_bounces=1;s.cycles.use_denoising=os.environ.get('JAX_DENOISE','0')=='1';s.cycles.use_adaptive_sampling=False
else:
 if hasattr(s,'eevee'):s.eevee.taa_render_samples=int(os.environ.get('JAX_SPP','6'))
s.render.film_transparent=False;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15;s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('JAX_THREADS','2'));s.render.use_persistent_data=True;s.render.use_compositing=False;s.render.use_sequencer=False
s.render.filepath='//frames/f_';s.frame_set(1);s.camera=s.timeline_markers[0].camera
if TWO:
 sys.path.insert(0,str(P));from v2_end_patch import apply as apply_r06;apply_r06(s)
sys.path.insert(0,str(P));from signal_r07 import apply as add_indicator_insert;add_indicator_insert(s,version)
sys.path.insert(0,str(P));from sedan_r08 import apply as separate_exit_lanes;separate_exit_lanes(s,version)
s['camera_director']=version;s['map_sha256']='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19'
s['cast_ids']='SL.CH.SON; SL.CH.DAD_TANK; JAX stage.actor(Baby Sister), stage.actor(Driver) source-story guest fittings'
s['action']='Parking dispute, queue contact, landed load, released bay';s['original_frame_count']=N
# No sound in generated project; user-supplied audio remains private.
for im in b.data.images:
 if im.users and im.source=='FILE' and not im.packed_file:
  try:im.pack()
  except RuntimeError:pass
b.data.orphans_purge(do_recursive=True)
b.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False);print('AUTHORED',version,dst, len(s.timeline_markers),'cuts',len(b.data.objects),'objects',flush=True)
