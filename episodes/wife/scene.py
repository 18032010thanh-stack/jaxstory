"""JAX episode source. New shot staging and animation only, built with pinned native donors. Run under Blender."""
import bpy as b, math, os, sys, json, pathlib, random, array
from mathutils import Vector as V, Matrix as M
from math import sin,cos,pi,radians as R
here=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(here));from spec import CUTS
A=here/'assets'; common=pathlib.Path(os.environ.get('JAX_COMMON','/tmp/wife-common'));out=pathlib.Path(os.environ.get('JAX_OUT',str(here.parent/'render')));out.mkdir(parents=True,exist_ok=True)
version=os.environ.get('WIFE_VERSION','V1');v2=version=='V2';rng=random.Random(3102)
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;s.frame_start=1;s.frame_end=1393;s.render.fps=30
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.world=b.data.worlds.new('Day | sky');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.59,.76,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=0.44
def rgba(code):return tuple((int(code[n:n+2],16)/255)**2.2 for n in (0,2,4))+(1,)
def mat(code,name='',rough=.75,glow=.35):
 n=name or code;m=b.data.materials.get(n)
 if m:return m
 m=b.data.materials.new(n);m.use_nodes=True;col=rgba(code);m.diffuse_color=col;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=col;p.inputs['Roughness'].default_value=rough;p.inputs['Emission Color'].default_value=col;p.inputs['Emission Strength'].default_value=glow;return m
def assign(o,m):
 if o.type=='MESH': o.data.materials.clear();o.data.materials.append(m if not isinstance(m,str) else mat(m))
 return o
def empty(n,p=(0,0,0),parent=None):
 o=b.data.objects.new(n,None);s.collection.objects.link(o);o.parent=parent;o.location=p;return o
def box(n,p,size,col,r=0,parent=None):
 b.ops.mesh.primitive_cube_add(size=1);o=b.context.object;o.name=n;o.parent=parent;o.location=p
 for t in o.data.vertices:t.co=V(tuple(t.co[i]*size[i] for i in range(3)))
 assign(o,col)
 if r:
  d=o.modifiers.new('Rounded contact edge','BEVEL');d.width=r;d.segments=3
  nrm=o.modifiers.new('Corner normal','WEIGHTED_NORMAL')
 return o
def ball(n,p,sz,col,parent=None):
 b.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10);o=b.context.object;o.name=n;o.parent=parent;o.location=p
 for t in o.data.vertices:t.co=V(tuple(t.co[i]*sz[i]/2 for i in range(3)))
 for f in o.data.polygons:f.use_smooth=True
 return assign(o,col)
def cyl(n,p,rad,depth,col,parent=None,rot=(0,0,0)):
 b.ops.mesh.primitive_cylinder_add(vertices=28,radius=rad,depth=depth);o=b.context.object;o.name=n;o.parent=parent;o.location=p;o.rotation_euler=rot;return assign(o,col)
def ring(n,p,r,wire,col,parent=None):
 b.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=wire,major_segments=24,minor_segments=8);o=b.context.object;o.name=n;o.parent=parent;o.location=p;return assign(o,col)
def text(n,string,p,size,color,parent=None,face='front'):
 d=b.data.curves.new(n,'FONT');d.body=string;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.space_character=1.13;d.extrude=.0005;d.materials.append(mat(color));o=b.data.objects.new(n,d);s.collection.objects.link(o);o.parent=parent;o.location=p
 if face=='front':o.rotation_euler[0]=pi/2
 return o
def cmat(o,c):
 for m in o.data.materials:
  if m and m.use_nodes:
   p=m.node_tree.nodes.get('Principled BSDF')
   if p:
    for l in list(p.inputs['Base Color'].links):m.node_tree.links.remove(l)
    p.inputs['Base Color'].default_value=rgba(c);p.inputs['Emission Color'].default_value=rgba(c);p.inputs['Emission Strength'].default_value=.28
def glb(name,sub,dims,pos,color=None,rot=0,simplify=1):
 """Derive one reusable fitted prop from imported actual licensed geometry. Textures remain packed."""
 b.ops.import_scene.gltf(filepath=str(A/sub));objs=list(b.context.selected_objects);b.context.view_layer.update()
 mesh=[x for x in objs if x.type=='MESH']; parts=[]
 for o in mesh:
  w=o.matrix_world.copy(); me=o.data.copy();me.transform(w);parts.append((me,o.name))
 for o in objs:b.data.objects.remove(o,do_unlink=True)
 co=[v.co for me,_ in parts for v in me.vertices];mn=V([min(c[i] for c in co) for i in range(3)]);mx=V([max(c[i] for c in co) for i in range(3)]);dim=mx-mn;center=V(((mn.x+mx.x)*.5,(mn.y+mx.y)*.5,mn.z))
 parent=empty(name,pos);parent.rotation_euler.z=rot
 # Absolute authored dimensions, ground aligned. Face furniture toward the action axis with yaw.
 for me,n in parts:
  for x in me.vertices:x.co=V(tuple((x.co[i]-center[i])*dims[i]/max(dim[i],.000001) for i in range(3)))
  ob=b.data.objects.new(name+' • '+n,me);s.collection.objects.link(ob);ob.parent=parent
  if color:assign(ob,color)
  elif n and sub.endswith('shoe.glb'):
   # Preserve all outsole/panel geometry; change values locally to dark fashion as in reference.
   for j,k in enumerate(ob.data.materials):
    if k:
     q=k.copy();ob.data.materials[j]=q
     if q.use_nodes:
      p=q.node_tree.nodes.get('Principled BSDF')
      if p:
       qn=q.node_tree.nodes.new('ShaderNodeMixRGB');qn.blend_type='MULTIPLY';qn.inputs[0].default_value=.9;qn.inputs[2].default_value=(.09,.11,.15,1)
       if p.inputs['Base Color'].is_linked:q.node_tree.links.new(p.inputs['Base Color'].links[0].from_socket,qn.inputs[1])
       else:qn.inputs[1].default_value=p.inputs['Base Color'].default_value
       q.node_tree.links.new(qn.outputs[0],p.inputs['Base Color']);q.node_tree.links.new(qn.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.3
 return parent
def duplicate(parent,n):
 new=empty(n)
 for o in parent.children:
  p=o.copy();s.collection.objects.link(p);p.parent=new
 return new
def source_root(donor):
 return b.data.objects[donor]
# Load existing approved native data, including body/pivots/Misc UV. Freeze original database, separate working copy.
cast=common/'native_cast/Slipper-E-Hydrated-private.blend'
with b.data.libraries.load(str(cast),link=False) as (data,to): to.objects=list(data.objects)
roles={'H':'Son','W':'Student Gray','B':'Robber A'};actors={};meshes={}
for code,dn in roles.items():
 r=source_root(dn); actors[code]=r;valid=set([r]); ch=list(r.children_recursive)
 for ob in ch:
  parent=ob; keep=True
  while parent and parent!=r:
   if code=='H' and ('transform' in parent.name.lower() or 'necklace' in parent.name.lower()):keep=False
   if code=='B' and (parent.name not in [dn+' '+q for q in ['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg']] and parent.name not in [dn+' | '+q for q in ['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg']]):keep=False
   parent=parent.parent
  if keep:valid.add(ob)
 for ob in valid:
  if not ob.users_collection:s.collection.objects.link(ob)
  else:
   if ob.name not in s.objects:s.collection.objects.link(ob)
  ob.hide_render=False;ob.hide_viewport=False
  if ob.animation_data: ob.animation_data_clear()
  for c in list(ob.constraints):ob.constraints.remove(c)
 r['episode_actor_id']={'H':'WIFE.HUSBAND','W':'WIFE.WIFE','B':'WIFE.SUITOR'}[code]
 r['native_donor_id']={'H':'SL.CH.SON','W':'SL.CH.STUDENT_GRAY','B':'SL.CH.ROBBER_A'}[code]
 meshes[code]={n:b.data.objects[dn+' | '+n] for n in ['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg']}
# Native face UV retained. Per actor native atlas: stay within original same approved head material, step expression with keyframed transform.
faceoffs={};ids=json.loads((A/'native-misc-ids.json').read_text())
for code,part in meshes.items():
 head=part['Head'];m=head.active_material.copy();head.active_material=m;m.name='Current genuine Misc / '+code
 tree=m.node_tree;p=tree.nodes.get('Principled BSDF');nd=next(n for n in tree.nodes if n.type=='TEX_IMAGE');im=b.data.images.load(str(A/('Misc-'+code+'.png')));im.pack();nd.image=im;nd.interpolation='Linear';nd.extension='EXTEND'
 texco=tree.nodes.new('ShaderNodeTexCoord');scale=tree.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(1/8,1/6,1);add=tree.nodes.new('ShaderNodeVectorMath');add.operation='ADD';tree.links.new(texco.outputs['UV'],scale.inputs[0]);tree.links.new(scale.outputs[0],add.inputs[0]);tree.links.new(add.outputs[0],nd.inputs[0]);faceoffs[code]=add.inputs[1];tree.links.new(nd.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.50;p.inputs['Roughness'].default_value=.72
 # Real original garment texture for husband. Source-specific wardrobes are surface-only; precise R6 mesh untouched.
 if code=='B':
  for k,oo in part.items():
   if k=='Head':continue
   col='141522' if 'Arm' not in k else 'c3b4b3';assign(oo,col)
 if code=='W':
  for k,oo in part.items():
   if k=='Head':continue
   if 'Leg' in k:assign(oo,'232332');continue
   m=mat('a69eac','Wife | black and pearl stripe '+k);tree=m.node_tree;p=tree.nodes.get('Principled BSDF')
   tex=tree.nodes.new('ShaderNodeTexCoord');sep=tree.nodes.new('ShaderNodeSeparateXYZ');tree.links.new(tex.outputs['Generated'],sep.inputs[0]);mul=tree.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=6;tree.links.new(sep.outputs[2],mul.inputs[0]);f=tree.nodes.new('ShaderNodeMath');f.operation='FRACT';tree.links.new(mul.outputs[0],f.inputs[0]);cr=tree.nodes.new('ShaderNodeValToRGB');cr.color_ramp.interpolation='CONSTANT';cr.color_ramp.elements[0].color=rgba('24202d');cr.color_ramp.elements[1].position=.44;cr.color_ramp.elements[1].color=rgba('c6bac0');tree.links.new(f.outputs[0],cr.inputs[0]);tree.links.new(cr.outputs[0],p.inputs[0]);tree.links.new(cr.outputs[0],p.inputs['Emission Color']);assign(oo,m)
# Kill undisplayed linked objects after exact actor roots acquired; do not save donor stage variants as participant actors.
for ob in list(b.data.objects):
 if ob.name not in s.objects and ob.library is None: b.data.objects.remove(ob,do_unlink=True)
# Set: T1 architecture is read-only. Three chosen physical house assemblies and a group of faceted trees are
# instanced as the outside street visible through the door & picture window. Never overwrite map.
MAPPATH=common/'map/maps/T1-original/T1-town-houses.blend';s['T1_SHA256']='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19'
with b.data.libraries.load(str(MAPPATH),link=False) as (d,to):
 names=[n for n in d.objects if n.startswith(('T1 H01 ','T1 H02 ','T1 H03 ','Town park tree 0000','Town park tree 0001','Town park tree 0002')) and all(q not in n.lower() for q in ('asset ref','anchor'))];to.objects=names
town_groups={}
for hn,xy in [('H01',(-6,-24)),('H02',(8,-27)),('H03',(20,-28))]:
 obs=[o for o in to.objects if o is not None and o.name.startswith('T1 '+hn) and o.type=='MESH' and o.parent is None]
 if not obs:continue
 for o in obs:
  if o.name not in s.objects:s.collection.objects.link(o)
 b.context.view_layer.update()
 shell=next((o for o in obs if 'wall_shell' in o.name),obs[0]); anchor=shell.matrix_world.translation.copy();root=empty('Non-destructive T1 neighborhood instance '+hn,(xy[0],xy[1],0));root.scale=(.66,)*3
 for o in obs:
  o.location=o.location-anchor;o.parent=root
 # H1 original relative structure retained; lightly lit daytime sources use original project materials.
for j in range(3):
 pref='Town park tree %04d'%j;obs=[o for o in to.objects if o and o.name.startswith(pref) and o.type=='MESH']
 if not obs:continue
 for o in obs:
  if o.name not in s.objects:s.collection.objects.link(o)
 b.context.view_layer.update();pts=[o.matrix_world@V(v) for o in obs for v in o.bound_box];mn=V([min(p[i] for p in pts) for i in range(3)]);mx=V([max(p[i] for p in pts) for i in range(3)]);mid=V(((mn.x+mx.x)/2,(mn.y+mx.y)/2,mn.z))
 par=empty(pref+' display',((-10+9*j),-16-(j%2)*2,0))
 for ob in obs:
  ob.location=ob.location-mid;ob.parent=par
box('Actual plaster ceiling', (0,.58,7.83),(16.64,14.62,.21),'d5c9b5');box('Ceiling lamp trim', (.4,1.9,7.64),(1.38,.98,.11),'f5dfbc',.04);box('Ceiling diffuser',(.4,1.9,7.57),(1.21,.84,.04),'fff4d8',.035)
# Source street broad practical windows. Room front y=-6.45, couch at rear, coffee table reachable from door.
box('Sidewalk outside',(0,-13,-.2),(68,12,.38),'8799a8');box('Grass verge',(0,-19,-.13),(68,2,.24),'709764');box('Street beyond',(0,-23,-.22),(68,7,.36),'78818e');box('Yard beyond',(0,-36,-.2),(100,22,.32),'769d64')
box('Oat wall | rear',(0,7.7,4.0),(18,.22,8.0),'e8d7b6');box('Cornice back',(0,7.54,7.72),(18,.21,.23),'f9eed6')
box('Wall | camera left',(-8.3,.65,4),(.26,14.0,8),'efdcc5');box('Wall | camera right',(8.3,.65,4),(.26,14.0,8),'d8c5ad')
box('Interior base',(0,.6,-.11),(16.8,14.6,.21),'6f4941'); colors=['98705a','a1765f','b18466','976e58','a87d61','b78c6c','aa7d65']
# Staggered hardwood floor, true depth/bevel; no bent texture artifacts in cut transitions.
for row in range(17):
 yy=-6.1+row*.858;cuts=[-8.32,-6.28+.72*(row%3),-.7+.51*(row%4),4.25+.53*(row%3),8.32]
 for j in range(len(cuts)-1):
  x0,x1=cuts[j:j+2];box('Oak plank',((x0+x1)*.5,yy,-.009),(x1-x0-.018,.844,.035),colors[(2*row+j*3)%len(colors)],.008)
# Door/wall aperture, blank or off-film frames. Open leaf, proper hinge, window reveals actual T1.
for n,p,dim in [('Ledger',(-5.92,-6.52,3.65),(4.86,.23,7.3)),('Post',(-.4,-6.52,3.65),(.42,.25,7.3)),('Right pier',(7.67,-6.52,3.65),(1.25,.25,7.3)),('Transom',(1.78,-6.52,7.1),(12.16,.25,1)),('left sill',(-1.97,-6.52,.64),(2.77,.25,1.28)),('right sill',(5.32,-6.52,.62),(3.44,.25,1.24))]:
 box(n,p,dim,'e8dbc6')
for x in [-3.38,-.55,-.24,3.55,3.7,6.98]:box('Window / entry casing',(x,-6.47,3.62),(.12,.34,6.64),'f7efe2',.025)
for y in [1.22,6.48]:
 for x,w in [(-1.96,2.91),(5.35,3.42)]:box('Window crossbar',(x,-6.52,y),(w,.25,.12),'fffbef',.02)
hinge=empty('Front door hinge',(-.23,-6.45,0)); door=box('Front door / solid oak',(1.85,0,3.26),(3.68,.16,6.5),'d8be99',.055,hinge)
for z in [1.5,4.6]:box('Door raised panel',(1.8,.11,z),(2.92,.055,2.1),'edddbc',.06,hinge)
cyl('Door brass handle',(3.24,.23,2.85),.12,.20,'bd9355',hinge,(pi/2,0,0))
box('Door mat / woven',(1.45,-5.1,.037),(3.7,1.75,.065),'796762',.035)
for side in (-1,1):
 xx=side*5.2
 box('White baseboard',(xx,7.47,.23),(6,.14,.42),'f9f0dd',.025)
# Kenney exact licensed ordinary furniture from project library, source scale/finish.
sofa=glb('Burgundy two-seat couch','furniture/loungeSofaLong.glb',(7.55,2.38,2.25),(-.48,4.56,.03),'9a4659',pi)
table=glb('Coffee table','furniture/tableCoffee.glb',(5.92,2.50,1.86),(-.10,.36,.02),'714a3b')
tvunit=glb('Low media console','furniture/cabinetTelevision.glb',(6.29,1.22,1.78),(1.43,6.62,.025),'dbc5a5')
tv=glb('Modern flat screen','furniture/televisionModern.glb',(5.45,.42,3.30),(1.4,6.55,1.79),'242b38')
box('Dark blue glass screen',(1.4,6.27,3.57),(5.07,.035,2.67),'314b62',.055)
box('Midnight glass highlight',(1.4,6.24,4.62),(4.8,.02,.025),'527389')
for x in (-2.35,5.15):
 box('Tower loudspeaker',(x,6.55,1.42),(.89,.8,2.82),'292b38',.09)
 for z in (.6,1.52,2.26):cyl('Speaker driver',(x,6.11,z),.25 if z<2 else .16,.1,'455266',rot=(pi/2,0,0))
glb('Reading lamp','furniture/lampRoundFloor.glb',(1.15,1.15,4.55),(-6.45,5.48,.02),None)
glb('Bookshelf','furniture/bookcaseOpen.glb',(2.35,.85,4.43),(-6.55,6.87,.02),'9b6850')
for shelf in (1.08,2.1,3.20):
 for j,col in enumerate(['425667','d5ad79','7c9d8c','b06e65','e4cc9e']):
  ob=box('Book spine',(-7.28+.26*j,6.49,shelf),(.22,.37,.62+(j%3)*.11),col,.012);ob.rotation_euler.y=(.025*(j-1))
glb('Leafy house plant','furniture/pottedPlant.glb',(1.75,1.48,2.6),(6.54,5.81,.02),None)
# Flatwoven rug dark teal, border, floor vs prop elevations. Low enough for all plank contact.
box('Main rug',(-.28,2.36,.020),(10.0,6.10,.027),'46636b',.035)
for xx in (-5.04,4.46):box('Rug trim',(xx,2.36,.039),(.065,5.8,.009),'b8a786')
for yy in (-.48,5.19):box('Rug trim',(-.29,yy,.039),(9.5,.065,.009),'b8a786')
# Dyed art and horizontal molding tie hallway to living room (no printed story captions).
for x,z,w,h,c in [(-3.89,5.0,2.02,1.77,'a86555'),(-6.2,5.55,1.88,1.12,'8ba8a4')]:
 box('Art oak frame',(x,7.48,z),(w,.10,h),'8b6047',.05);box('Textile art',(x,7.40,z),(w-.17,.05,h-.18),'e3ccaa',.018);ball('Art disc',(x+.13,7.36,z+.12),(.53,.045,.53),c)
# Diegetic controls: manufacturer-neutral custom stand-in after original CC0 source returned HTTP 403.
def pad(n,p,c):
 root=empty(n,p);box('Rounded shell',(0,0,0),(1.00,.56,.18),c,.14,root)
 for sg in (-1,1):
  a=ball('Controller contoured grip',(sg*.38,-.18,-.015),(.40,.64,.20),c,root);a.rotation_euler.z=sg*-.32
 for x,y in [(-.19,.02),(.15,-.065)]:cyl('Thumbstick',(x,y,.122),.085,.07,'252733',root)
 for rx,ry,tone in [(0,.088,'689bba'),(.079,0,'d8a45f'),(-.079,0,'98b7aa'),(0,-.088,'c66371')]:cyl('ABXY button',(.32+rx,.059+ry,.107),.031,.045,tone,root)
 box('Dpad',(-.33,-.16,.118),(.17,.061,.04),'373743',.009,root);box('Dpad',(-.33,-.16,.118),(.061,.17,.04),'373743',.009,root)
 return root
pad('Graphite gamepad',(-.20,-.12,2.00),'353845').rotation_euler.z=-.17;pad('Red gamepad',(2.35,.11,2.00),'ad394c').rotation_euler.z=.19
# Shoe pair (Shopify CC BY 4.0) and real Kenney key: rights notice in package.
shoe1=glb('Left shoe','shoe.glb',(1.2,.67,.57),(1.4,-5.3,.075),None);shoe2=duplicate(shoe1,'Right shoe')
key=empty('Keys / ring root');ring('Brass ring',(0,0,0),.20,.048,'dbaf5d',key)
ko=glb('Actual brass key bit','key.glb',(.70,.072,.34),(0,0,0),'c79e4f');ko.parent=key;ko.location=(.31,-.14,.035);ko.rotation_euler=(pi/2,0,-.28)
k2=duplicate(ko,'Spare key');k2.parent=key;k2.location=(.18,-.38,.018);k2.rotation_euler=(pi/2,0,-.89)
tag=box('Mint house-key fob',(-.23,.04,-.01),(.23,.4,.095),'579793',.035,key)
# Lease, a real object with visual calendar/money symbols; on V2 it is physically brought into the conflict.
lease=empty('Tenancy evidence envelope')
box('Folded paper',(0,0,.0),(1.25,1.58,.04),'f2e9cb',.018,lease)
box('Stripe signature band',(0,.59,.024),(1.11,.11,.012),'60525b',.002,lease)
text('Contract title','LEASE',(0,.35,.029),.205,'443d47',lease,'flat')
for j in range(3):box('Printed ruling',(-.085,.13-j*.13,.032),(.78-.07*j,.015,.006),'8c8580',0,lease)
cyl('Seal of rent',(.30,-.50,.038),.155,.018,'b85d50',lease)
text('Renter sign','M.',(-.23,-.46,.045),.23,'4e494b',lease,'flat')
# Workaday little wallet; notes and one coin only on the V2 comedy insert.
wallet=empty('Wallet folding hinge');box('Leather panel',(-.39,0,0),(.79,.15,.73),'71432f',.07,wallet);panel=empty('Inner wallet fold',(.015,0,0),wallet);box('Fold out',(.39,0,0),(.79,.15,.73),'86563b',.07,panel)
for x in (-.34,.34):box('Vacant card slot',(x,-.08,-.06),(.58,.032,.05),'c19464',.016,wallet)
coin=cyl('Final coin', (0,0,0),.16,.056,'eac46c')
spark=empty('Specular crown sparkle')
for zv,w in [(0,.12),(pi/4,.065)]:
 ob=box('Specular star bar',(0,0,0),(w,.028,.59 if zv==0 else .38),'fff1cb',.018,spark);ob.rotation_euler.y=zv
 ob=box('Specular star bar',(0,0,0),(.57 if zv==0 else .35,.028,w),'fff1cb',.018,spark);ob.rotation_euler.y=zv
def sun(n,rot,energy,col):
 d=b.data.lights.new(n,'SUN');d.energy=energy;d.angle=R(1.2);d.color=col;o=b.data.objects.new(n,d);s.collection.objects.link(o);o.rotation_euler=tuple(R(x) for x in rot)
sun('Warm daylight through windows',(36,-25,-28),1.83,(1,.88,.75));sun('Large blue room bounce',(-56,12,163),.78,(.72,.85,1))
# Ceiling absent outside camera; geometric occlusion from architecture & furniture produces real ground shadows.
b.context.view_layer.update()
def keyloc(o,i,p):o.location=p;o.keyframe_insert('location',frame=i)
def keyrot(o,i,p):o.rotation_euler=p;o.keyframe_insert('rotation_euler',frame=i)
def kvec(o,attr,i,p):setattr(o,attr,p);o.keyframe_insert(attr,frame=i)
def interp(i,kn): # cubic smoothstep, explicit already-timed motion with no drift at hard cut
 if i<=kn[0][0]:return kn[0][1]
 for (a,va),(b1,vb) in zip(kn[:-1],kn[1:]):
  if i<=b1:
   u=(i-a)/(b1-a);u=u*u*(3-2*u)
   if isinstance(va,(tuple,list)):return tuple(x+(y-x)*u for x,y in zip(va,vb))
   return va+(vb-va)*u
 return kn[-1][1]
N=1393; s.frame_end=N
scale={k:actors[k].scale[0] for k in actors}
# Motion cues: world x/y, foot base, yaw, root pitch & roll; all rotations only at real native joint pivots.
Hpath=[(0,(1.5,-9.2)),(42,(1.5,-5.38)),(90,(1.50,-5.30)),(105,(1.50,-5.22)),(119,(1.14,-4.81)),(138,(-.42,-3.72)),(172,(-.49,-3.52)),(219,(.33,-3.67)),(248,(1.58,-4.23)),(633,(1.55,-4.20)),(762,(1.21,-3.94)),(822,(.61,-2.58)),(866,(-.25,-2.18)),(930,(-.4,-1.65)),(985,(-.22,-1.37)),(1012,(.04,-.54)),(1040,(.08,-.36)),(1130,(.13,-.45)),(1210,(.39,-.82)),(1260,(1.48,-3.83)),(1296,(1.37,-5.56)),(1345,(1.64,-7.65)),(1392,(2.0,-9.45))]
Wpath=[(0,(-1.48,4.03)),(170,(-1.48,4.03)),(190,(-1.60,3.93)),(205,(-1.89,3.46)),(228,(-1.98,3.00)),(310,(-1.99,2.94)),(450,(-2.01,3.13)),(530,(-1.58,3.20)),(576,(-1.47,2.56)),(631,(-1.66,2.79)),(779,(-1.6,2.77)),(838,(-1.88,2.81)),(901,(-1.45,2.86)),(1000,(-1.37,2.82)),(1122,(-1.20,2.42)),(1191,(-1.21,2.42)),(1207,(-1.48,2.75)),(1392,(-1.46,2.83))]
Bpath=[(0,(.67,4.33)),(190,(.67,4.33)),(205,(1.48,4.36)),(320,(1.61,4.29)),(347,(1.94,3.99)),(377,(2.17,3.16)),(485,(2.20,3.1)),(573,(2.24,3.03)),(850,(2.17,3.12)),(1040,(2.15,3.15)),(1185,(2.11,3.12)),(1230,(1.66,3.12)),(1305,(1.76,3.1)),(1392,(1.74,3.05))]
hpitch=[(0,0),(98,0),(112,23),(128,5),(145,0),(233,0),(496,0),(510,7),(574,-3),(760,0),(830,-6),(879,0),(975,0),(1004,-13),(1014,-22),(1026,0),(1220,0),(1260,5),(1392,0)]
Hy=[(0,179),(105,178),(178,163),(192,158),(248,160),(321,182),(452,182),(540,179),(615,162),(685,181),(765,179),(817,233),(844,145),(895,166),(987,171),(1018,176),(1100,162),(1199,171),(1218,145),(1245,6),(1294,0),(1307,158),(1344,168),(1354,29),(1392,5)]
Wy=[(0,71),(167,72),(186,45),(201,-12),(239,0),(320,-7),(463,4),(555,17),(580,37),(627,3),(721,-8),(840,2),(930,5),(1000,1),(1104,2),(1160,11),(1207,44),(1230,60),(1300,7),(1392,7)]
By=[(0,-59),(170,-56),(201,-22),(230,-9),(320,0),(363,-6),(449,-8),(568,-16),(634,-19),(724,-14),(841,-14),(965,-4),(1010,2),(1184,1),(1202,-13),(1220,-44),(1245,-65),(1303,-20),(1392,-5)]
# pose triples (swing forward/back, side sweep, yaw). Deliberate facing & emotional, not metronomic.
gest={
'Hl':[(0,(-7,0,0)),(58,(10,0,1)),(105,(-9,2,-8)),(121,(-29,-10,1)),(145,(1,-5,0)),(159,(-73,-35,-5)),(176,(-76,-40,-4)),(205,(-9,-3,0)),(250,(0,0,0)),(285,(-30,-13,3)),(320,(0,0,0)),(447,(0,0,0)),(458,(-68,-34,0)),(480,(-72,-44,-3)),(497,(-2,-5,0)),(560,(0,0,0)),(645,(-62,-10,12)),(668,(-10,0,0)),(760,(0,0,0)),(784,(-65,-37,-6)),(826,(-80,-55,-9)),(865,(-20,-9,0)),(910,(-2,0,0)),(990,(0,0,0)),(1013,(-8,-3,0)),(1026,(-84,0,5)),(1070,(-75,-11,5)),(1120,(-22,-12,0)),(1175,(-13,0,0)),(1220,(-18,-3,0)),(1290,(-8,0,0)),(1311,(-112,-38,-10)),(1323,(-104,-55,-6)),(1330,(-112,-33,4)),(1350,(-31,-9,0)),(1392,(3,0,0))],
'Hr':[(0,(6,0,0)),(96,(3,0,0)),(108,(-48,10,-9)),(126,(-31,12,-5)),(141,(5,0,0)),(172,(-2,0,0)),(250,(-2,0,0)),(282,(-47,18,3)),(320,(-9,4,0)),(453,(-8,0,0)),(473,(-42,62,-10)),(486,(-58,48,-3)),(508,(-11,4,0)),(640,(-4,3,0)),(655,(-78,12,-7)),(695,(-13,6,0)),(760,(-4,0,0)),(798,(-40,39,-12)),(842,(-70,66,-3)),(866,(-14,8,0)),(993,(-10,0,0)),(1015,(-18,11,0)),(1050,(-46,26,-8)),(1104,(-42,32,-4)),(1150,(-81,36,0)),(1189,(-49,33,-6)),(1247,(6,0,0)),(1280,(-80,12,4)),(1300,(-18,0,0)),(1392,(4,0,0))],
'Wl':[(0,(-86,-15,-9)),(151,(-83,-12,-9)),(183,(-66,-6,4)),(199,(-129,-30,0)),(211,(-94,-48,-4)),(238,(-51,-14,10)),(266,(-6,-4,0)),(398,(-17,-8,4)),(560,(-4,0,0)),(574,(-103,-20,24)),(602,(-76,-32,8)),(635,(-10,-2,0)),(840,(-12,0,0)),(865,(-47,-20,4)),(912,(-54,-11,-4)),(930,(-85,36,-20)),(987,(-82,33,-22)),(1035,(-66,27,-15)),(1100,(-39,-7,-3)),(1140,(-59,-12,-6)),(1186,(-60,-9,-7)),(1220,(-32,-6,0)),(1392,(-12,-4,0))],
'Wr':[(0,(-75,8,2)),(169,(-82,5,-8)),(188,(-44,15,0)),(202,(-124,63,-5)),(228,(-80,36,3)),(247,(-32,26,0)),(274,(-12,4,0)),(545,(-8,0,0)),(574,(-120,-5,12)),(605,(-47,46,-9)),(640,(-18,5,1)),(853,(-11,4,0)),(906,(-64,23,-2)),(928,(-85,-31,21)),(984,(-85,-30,21)),(1070,(-53,-5,4)),(1126,(-73,0,9)),(1188,(-76,0,6)),(1280,(-24,12,0)),(1392,(-14,8,0))],
'Bl':[(0,(-48,-14,19)),(168,(-54,-12,15)),(212,(-18,-8,4)),(320,(-8,-7,0)),(350,(-27,-48,-8)),(374,(-54,-23,-13)),(398,(-63,25,18)),(427,(-64,24,14)),(451,(-13,-7,0)),(508,(-6,-8,0)),(542,(-30,-18,-2)),(570,(-20,-4,0)),(650,(-27,-4,0)),(678,(-98,-22,14)),(706,(-55,-10,11)),(749,(-67,15,12)),(820,(-37,3,0)),(945,(-18,-5,0)),(1185,(-13,-2,0)),(1220,(-27,-28,-5)),(1241,(-43,-21,1)),(1280,(-44,-14,8)),(1350,(-74,-11,6)),(1375,(-85,-11,11)),(1392,(-83,-9,9))],
'Br':[(0,(-77,14,-7)),(177,(-80,19,-6)),(206,(-19,4,2)),(320,(-8,8,0)),(340,(-19,35,0)),(376,(-49,35,13)),(404,(-75,15,-13)),(448,(-61,21,-6)),(468,(-8,5,0)),(529,(-48,26,0)),(546,(-102,7,-9)),(575,(-19,4,0)),(670,(-18,3,0)),(689,(-96,8,-16)),(719,(-77,-14,-13)),(757,(-79,-24,-13)),(827,(-44,10,9)),(965,(-9,7,0)),(1186,(-11,2,0)),(1218,(-45,29,-11)),(1247,(-61,22,0)),(1270,(-23,5,0)),(1350,(-42,14,-3)),(1375,(-51,29,-3)),(1392,(-48,23,0))]}
FACES={
'H':[(0,8),(31,75),(40,20),(80,16),(105,17),(148,47),(177,24),(250,41),(275,113),(310,17),(446,17),(455,116),(475,113),(485,17),(632,111),(653,95),(762,111),(785,113),(811,47),(836,111),(878,8),(986,95),(1015,24),(1075,47),(1130,111),(1184,8),(1260,5),(1290,111),(1333,95)],
'W':[(0,126),(133,126),(171,20),(192,102),(219,26),(242,113),(260,20),(340,39),(506,23),(568,26),(599,113),(622,20),(696,39),(785,24),(862,5),(897,95),(919,111),(989,24),(1078,52),(1128,16),(1184,26),(1203,41),(1249,74),(1369,75)],
'B':[(0,5),(173,8),(193,20),(226,17),(321,18),(344,62),(364,113),(384,34),(409,113),(450,17),(506,102),(532,16),(559,121),(568,41),(651,29),(672,62),(697,116),(725,113),(746,34),(785,7),(905,39),(1016,98),(1129,39),(1185,102),(1207,20),(1222,15),(1260,26),(1350,41),(1383,74)]}
def expression(r,i):
 k=max(p for f,p in [(f,q) for f,q in FACES[r] if f<=i]) if False else next(n for f,n in reversed(FACES[r]) if i>=f);j=ids.index(k);t=faceoffs[r];t.default_value=(j%8/8,(5-j//8)/6,0);t.keyframe_insert('default_value',frame=i+1)
for k in actors:
 for i,_ in FACES[k]:expression(k,i)
 tree=meshes[k]['Head'].active_material.node_tree
 if tree.animation_data:
  for fc in tree.animation_data.action.fcurves:
   for q in fc.keyframe_points:q.interpolation='CONSTANT'
def motion(k,i):
 scale0=scale[k];r=actors[k];dn=roles[k];path={'H':Hpath,'W':Wpath,'B':Bpath}[k];x,y=interp(i,path);yaw=interp(i,{'H':Hy,'W':Wy,'B':By}[k])
 # Small, motivated spatial differences, not changing story/donor. V2 physically emphasizes three-person eyelines.
 if v2:
  if k=='H':x+=interp(i,[(0,.05),(177,.25),(762,.29),(930,-.16),(986,0),(1040,0),(1210,.08),(1300,-.05)])
  if k=='W':x+=interp(i,[(0,0),(184,0),(240,-.12),(525,-.12),(575,.49),(630,.14),(1120,.04),(1392,-.05)])
  if k=='B':x+=interp(i,[(0,.02),(320,.11),(570,-.03),(1200,.13),(1260,.04)])
 # People rise and step fully in front of the couch plinth, not into its lower frame.
 if k=='W':y-=interp(i,[(0,0),(184,0),(205,.12),(229,.47),(1110,.32),(1392,.36)])
 if k=='B':y-=interp(i,[(0,0),(311,0),(328,.23),(348,.51),(375,.49),(1392,.47)])
 z=3*scale0+.047; pitch=0;roll=0;sit=0;hop=0
 if k=='H':pitch=-interp(i,hpitch);roll=interp(i,[(0,0),(155,-1),(453,0),(476,3),(505,0),(782,-1),(843,2),(881,-1),(1018,1),(1392,0)])
 elif k=='W':
  sit=interp(i,[(0,1),(185,1),(205,0)]);hop=interp(i,[(0,0),(189,0),(198,.42),(205,.12),(211,0)]);pitch=-4*sit;roll=-10*sit
 else:
  sit=interp(i,[(0,1),(316,1),(350,0)]);pitch=-3*sit;roll=9*sit
 z+=(-.65*sit)+hop
 # feet stay planted at rest; swing by actual forward path delta, with stride/contact phase.
 xp,yp=interp(max(0,i-2),path);xn,yn=interp(min(N-1,i+2),path)
 speed=min(1,math.hypot(xn-xp,yn-yp)/.19);stepangle=sin(i*.25+{'H':0,'W':.7,'B':2}[k])*24*speed
 if sit:stepangle*=1-sit
 z-=abs(math.sin(R(stepangle)))*.11
 keyloc(r,i+1,(x,y,z));keyrot(r,i+1,(R(pitch),R(roll),R(yaw)))
 for side,sh in [('Left','l'),('Right','r')]:
  a=list(interp(i,gest[k+sh])); a[0]+=(-1 if sh=='l' else 1)*stepangle*.46
  if k=='B' and not v2 and 1349<=i:a[0]*=.32
  if k=='H' and not v2 and 450<=i<481:a[1]*=.80
  a[0]+=.7*sin(i*.07+(.7 if sh=='l' else 1.3));joint=b.data.objects[dn+' '+side+' Arm'];keyrot(joint,i+1,tuple(R(q) for q in a))
  leg=b.data.objects[dn+' '+side+' Leg'];sw=(stepangle if side=='Left' else -stepangle)-78*sit
  if k=='H' and 100<=i<=145:
   sw+=interp(i,[(100,0),(108,-36 if side=='Left' else 0),(117,-15 if side=='Left' else -32),(126,0 if side=='Left' else -18),(139,0)])
  keyrot(leg,i+1,(R(sw),0,0))
 qh=b.data.objects[dn+' Head'];headroll=0;hX=1.8*sin(i*.079+(k=='W'));hZ=1.7*sin(i*.041)
 if k=='H':
  hX+=interp(i,[(0,-1),(38,-4),(105,4),(119,19),(145,-5),(250,-2),(310,3),(448,-7),(505,-2),(570,4),(883,0),(996,11),(1017,16),(1040,0),(1135,-5),(1230,1),(1342,-3)]);hZ+=interp(i,[(0,-1),(43,10),(195,0),(300,9),(446,-12),(562,-9),(600,9),(850,12),(930,-4),(1145,7),(1270,-6),(1340,-11)])
 if k=='W':
  hX+=interp(i,[(0,-3),(174,-3),(200,-11),(226,-3),(572,-7),(650,4),(865,-4),(921,-6),(989,0),(1110,9),(1185,15),(1223,5),(1392,4)]);hZ+=interp(i,[(0,1),(189,-9),(307,7),(575,-13),(610,16),(690,-8),(1000,1),(1180,1),(1205,14),(1223,8),(1385,-13)])
 if k=='B':
  hX+=interp(i,[(0,-4),(170,-3),(191,-4),(344,-10),(448,-5),(512,6),(548,15),(670,-4),(735,-7),(1050,5),(1170,8),(1215,4),(1338,11),(1382,13)])
  hZ+=interp(i,[(0,-4),(177,8),(222,0),(329,6),(506,-7),(600,-11),(699,0),(1195,8),(1213,-17),(1240,-16),(1351,2)])
 keyrot(qh,i+1,(R(hX),R(headroll),R(hZ)))
 return V((x,y,z))
samples=sorted(set([0,N-1,*range(0,N,4),*CUTS[:-1],*([1006,1011,1015,1018,1021,1026])]+[f for pts in gest.values() for f,_ in pts]+[f for line in (Hpath,Wpath,Bpath) for f,_ in line]))
for i in samples:
 for role in actors:motion(role,i)
# In the standing phases, put the lowest actual plantar vertex on the current support level.
# Sitting and reaction hop expressly keep their source-learned arcs; no rig scaling or new joints.
b.context.view_layer.update()
footpts={(k,l):[v.co.copy() for v in meshes[k][l+' Leg'].data.vertices] for k in actors for l in ('Left','Right')}
initial_z={k:[] for k in actors}
lower_floor=0.009
for i in range(0,N):
 s.frame_set(i+1)
 for k,root in actors.items():
  # y -6.52 is the actual doorway; doormat (.0695), carpet (.0335) or wooden floor, sidewalk (−.010).
  if (k=='W' and i<216) or (k=='B' and i<351):continue
  offsets=[]
  for side in ('Left','Right'):
   ob=meshes[k][side+' Leg'];w=ob.matrix_world;floorpts=[w@v for v in footpts[k,side]];sole=min(floorpts,key=lambda v:v.z)
   # Surface candidates tested by actual occupied map footprint, not guessed joint Z.
   x,y,_=sole
   sup=(.0695 if abs(x-1.45)<1.85 and abs(y+5.1)<.875 else .0335 if abs(x+.28)<5.0 and abs(y-2.36)<3.05 else -.010 if y< -6.46 else lower_floor)
   offsets.append(sup-sole.z)
  delta=max(offsets);initial_z[k].append((i,root.location.z+delta+.004))
for k,vals in initial_z.items():
 root=actors[k]
 for i,z in vals:root.location.z=z;root.keyframe_insert('location',index=2,frame=i+1)
def groundshoe(i,n,which):
 # World-space footstep from entrance. Before taking them off shoes follow his real footprint.
 x,y=interp(i,Hpath)
 # The two shoes follow the actual separated footprint until each foot lifts out, then remain still.
 # The husband steps off to his left instead of gliding with one boot hidden under each trouser.
 rel=104 if which==-1 else 116;xx,yy=interp(rel,Hpath);fx=xx+which*.47;fy=yy+.075
 if i>=rel:x,y=fx,fy
 else:x,y=x+which*.47,y+.075
 z=.068+(0.075*max(0,sin(i*.25+(pi if which<0 else 0))) if i<rel else 0)
 keyloc(n,i+1,(x,y,z));yaw=R(92-which*8);keyrot(n,i+1,(0,0,yaw))
for i in samples:
 groundshoe(i,shoe1,-1);groundshoe(i,shoe2,1)
 keyrot(hinge,i+1,(0,0,R(interp(i,[(0,-93),(76,-93),(147,-65),(250,-73),(1219,-73),(1268,-54),(1292,-104),(1392,-100)]))))
# Trace actual distal palm point and pin the keys to that point after pickup.
def palm(k,side,offset=(0,0,0)):
 sc=1 if side=='Right' else -1
 return b.data.objects[roles[k]+' '+side+' Arm'].matrix_world@V((sc*.50,-.04,-1.52))+V(offset)
grasp=1015;s.frame_set(grasp+1);gp=b.data.objects['Son Left Arm'].matrix_world@V((-.72,-.38,-1.54))
# Real keys rest on the closest public table edge, gently slid to hand during the actual reach.
kp=V((gp.x, max(-.70,min(1.4,gp.y)),1.935));key['rest_world']=list(kp);key['grip_ordinal']=grasp
 # The local grip point is on the actual distal face of the original R6 hand; calibrate once at contact
 # against the actual top surface, not through it. All subsequent keys stay rigid in wrist space.
fullgrip=b.data.objects['Son Left Arm'].matrix_world.inverted()@kp;key['local_native_grip']=list(fullgrip)
leasegrasp=1082;s.frame_set(leasegrasp+1);wref=palm('W','Right',(.12,-.15,-.11)); lrest2=wref.copy();lease['grip_ordinal']=leasegrasp
if v2:
  # Native mail rack keeps the pre-existing, face-down rental envelope supported until she takes it.
  basez=1.90; upright_z=max(.08,wref.z-basez-.53)
  box('In-tray walnut base',(wref.x,wref.y+.12,basez+.08),(1.20,.39,.14),'825d47',.04)
  box('In-tray brass rail',(wref.x,wref.y+.18,basez+upright_z*.52),(1.14,.09,upright_z),'b79166',.02)
for i in samples:
 s.frame_set(i+1);h=b.data.objects['Son Left Arm'].matrix_world@fullgrip;u=interp(i,[(0,0),(1004,0),(1015,1),(1392,1)])
 p=kp.lerp(h,u);keyloc(key,i+1,p);keyrot(key,i+1,(R(-60*u),R(14*sin(i*.1)*u),R(-10+8*sin(i*.05)*u)))
 # Lease: paper lies on rear table, extends from wife's own palm at the moment financial responsibility is disclosed.
 w=palm('W','Right',(.12,-.15,-.11));lu=interp(i,[(0,0),(1082,0),(1110,1),(1392,1)]);lp=wref.copy() if i<leasegrasp else w
 keyloc(lease,i+1,lp if v2 else V((0,0,-12)));keyrot(lease,i+1,(R(106*(1-lu)+65*lu),R(7*lu),R(155*(1-lu)-2*lu)))
 # The last wallet/coin are a visualized verbal punchline ONLY in V2, after suitor has turned to her.
 bpos=palm('B','Left',(-.15,-.15,.04));scalev=interp(i,[(0,.001),(1273,.001),(1300,1),(1392,1)]); keyloc(wallet,i+1,bpos if v2 else V((0,0,-11)));kvec(wallet,'scale',i+1,(scalev,)*3);keyrot(wallet,i+1,(R(-4),0,R(-16)));keyrot(panel,i+1,(0,0,R(interp(i,[(0,155),(1280,155),(1350,3),(1392,3)]))))
 coinlife=interp(i,[(0,.001),(1327,.001),(1332,1),(1392,1)])
 cx=interp(i,[(0,1.95),(1311,bpos.x-.2),(1348,1.30),(1380,.34),(1392,.18)]);cy=interp(i,[(0,2.62),(1310,2.64),(1340,2.37),(1389,1.63)]);cz=interp(i,[(0,2.1),(1312,2.1),(1328,.32),(1337,.46),(1349,.22),(1392,.20)]);
 fromwallet=wallet.location+V((-.28,-.12,-.1));drop=interp(i,[(0,0),(1330,0),(1342,1),(1392,1)])
 cp=V((fromwallet.x-.42*drop,fromwallet.y-.21*drop,fromwallet.z*(1-drop)+.20*drop));cp.x-=interp(i,[(0,0),(1342,0),(1381,.66),(1392,.72)])
 keyloc(coin,i+1, cp if v2 else (0,0,-10));keyrot(coin,i+1,(R(80),R(sin(i*.41)*6),R(i*8)));kvec(coin,'scale',i+1,(coinlife,)*3)
 # One sharp scalp flash, not a flashing screen. Final rebound in V2.
 crown=meshes['B']['Head'].matrix_world@V((.32,-.46,.43));keyloc(spark,i+1,crown)
 dur=max(interp(i,[(0,.001),(653,.001),(659,1.13),(668,.22),(674,.76),(684,.001),(1392,.001)]),interp(i,[(0,.001),(1361,.001),(1368,.89),(1379,.001),(1392,.001)]) if v2 else .001);kvec(spark,'scale',i+1,(dur,)*3)
# Exact rigid grip once attached, without creating bones or changing native rig hierarchy.
def rigid_lock(obj,joint,local,index):
 anchor=empty(obj.name+' | original prop attachment',local,joint)
 c=obj.constraints.new('COPY_LOCATION');c.name='At native distal contact';c.target=anchor;c.owner_space='WORLD';c.target_space='WORLD'
 for frame,weight in [(1,0.0),(index,0.0),(index+1,1.0)]:
  c.influence=weight;c.keyframe_insert('influence',frame=frame)
rigid_lock(key,b.data.objects['Son Left Arm'],fullgrip,grasp)
# Per-cut independent cameras: no interpolated camera whip across edits. Center on the correct native actor or prop.
camlist=[]; actmap1=[
('H',6.2,6.7,-.3,2.6),('PAIR',7.65,6.1,3.95,2.68),('ENTRY',7.8,8.5,0,2.48),('HSHOE',6.95,5.7,.28,2.12),('W',6.25,5.9,-.35,2.9),('H',5.75,5.6,.3,2.9),('B',5.34,5.62,.38,3.0),('B',5.36,5.55,.3,3.0),('H',5.7,6.0,.17,2.86),('B',4.3,5.1,.60,3.33),('W',5.25,5.48,-.40,3.13),('H',5.58,5.65,.20,2.95),('B',4.45,5.3,.45,3.46),('B',5.77,5.8,.12,3.04),('H',5.72,6.0,.51,2.87),('H',6.12,6.0,.52,2.91),('HPROF',6.8,7.4,-3.1,2.7),('ENTRY',7.42,8.1,.9,2.58),('W',5.78,6.1,-.7,2.73),('W',5.25,5.8,-.2,3.01),('KEY',2.92,3.7,2.65,2.2),('H',5.85,5.61,.39,2.95),('H',5.27,5.35,.4,3.0),('W',4.95,4.95,-.1,3.14),('BPROFILE',6.95,6.5,-3.2,2.96),('HBACK',6.4,6.5,-1.9,2.76),('EXIT',7.1,7.4,.28,2.52),('B',4.59,5.01,.0,3.16),('B',4.35,4.6,.05,3.24)]
# Same story, distinct staging: reveal over shoulder, split depth, glint/lease/wallet inserts, extended look-back.
alt={
0:('H',6.15,6.3,-1.74,2.48),1:('PAIR',7.35,6.1,.23,2.75),2:('REVEAL',7.9,5.6,-2.8,2.78),3:('HSHOE',6.65,5.9,-2.67,2.19),4:('TW',7.05,6.45,.86,2.81),5:('H',5.3,5.45,-1.62,3.05),6:('TW',6.65,7.2,-1.25,3.15),7:('B',5.30,5.55,1.18,3.18),8:('H',5.13,5.6,-1.49,3.08),9:('CROWN',3.5,4.85,-1.25,3.76),10:('TW',6.85,6.8,-1.6,2.86),11:('H',4.82,5.30,1.35,3.15),12:('CROWN',3.34,4.98,-.75,3.81),13:('TW',6.95,7.0,.7,2.95),14:('H',5.9,5.7,-2.1,2.96),15:('H',6.4,5.8,1.7,2.87),16:('GROUP',9.2,9.2,-4.27,2.84),17:('H',6.75,6.05,.9,2.62),18:('W',5.75,5.65,-1.20,2.9),19:('TW',6.8,6.55,.83,2.8),20:('KEY',2.91,3.2,-2.64,2.2),21:('H',5.65,5.65,1.48,2.97),22:('LEASE',3.48,3.35,-1.43,2.78),23:('W',4.21,4.7,-.82,3.48),24:('BPROFILE',6.25,6.3,2.2,3.02),25:('HBACK',7.2,6.85,-1.56,2.75),26:('EXIT',6.25,6.0,-.89,2.98),27:('WALLET',4.1,5.1,-1.1,3.02),28:('CROWN',3.3,4.8,.43,3.86)}
def point(a,target):return (V(target)-V(a)).to_track_quat('-Z','Y').to_euler()
def camera_pos(shot,i,c0,c1,values,variant=0):
 typ,fs,dist,dx,zz=values; u=(i-c0)/max(1,c1-c0-1);s.frame_set(i+1); p={k:r.matrix_world.translation.copy() for k,r in actors.items()}
 # moderate handheld arc and push, greater only in v2; camera y sign derived from the actual established side.
 push=(.19 if v2 else .075)*sin(pi*u/1.8);side=(.15 if v2 else .065)*sin(pi*u)
 if typ in ['H','B','W','HSHOE','CROWN','HBACK','BPROFILE','HPROF','EXIT']:
  who='B' if typ in ('B','BPROFILE','CROWN') else 'W' if typ=='W' else 'H'
  targ=V((p[who].x,p[who].y,zz))
  if typ=='HSHOE':targ.x+=.15; targ.z=2.23 if u>.25 else 1.65+u*2.3
  if typ=='CROWN':targ.z=3.9
  aim=(1 if who=='H' else -1)
  if typ=='HBACK':aim=-1 # front door and actual departure; remain inside by looking at the husband's back
  if typ=='HBACK':aim=1
  if typ=='BPROFILE':targ.x-=.68;targ.y-=.10
  if typ=='EXIT':targ.z=2.6
  elev=(.26 if who=='H' else .19)
  if typ=='CROWN':elev=.70
  if typ=='BPROFILE':elev=.52
  eye=targ+V((dx+side,aim*(dist-push),elev)); 
 elif typ in ('PAIR','TW'):
  pm=(p['W']+p['B'])*.5;targ=V((pm.x,pm.y,zz))
  eye=targ+V((dx+side,-dist+push, .55 if typ=='PAIR' else .25))
 elif typ in ('ENTRY','REVEAL','GROUP'):
  if typ=='ENTRY':targ=V((p['H'].x,p['H'].y,zz));eye=targ+V((dx,dist, .9))
  elif typ=='REVEAL':targ=V((-.27,3.28,2.76));eye=V((p['H'].x-2.7,-4.8,4.10))
  else:targ=V((-.1,.76,2.7));eye=V((-6.75,-3.47,4.53))
 elif typ=='KEY':
  kp2=key.matrix_world.translation.copy();targ=V((kp2.x-.18,kp2.y+.03,kp2.z+.19));eye=targ+V((dx,-dist*.63,2.0))
 elif typ=='LEASE':
  pp=lease.matrix_world.translation.copy();targ=V((pp.x+.04,pp.y+.17,pp.z+.27));eye=targ+V((dx,-dist,.80))
 else:
  wp=wallet.matrix_world.translation.copy();bp=p['B'];targ=V((bp.x*.7+wp.x*.3,bp.y*.7+wp.y*.3,3.21));eye=targ+V((dx,-dist,.31))
 # Frame vertical span fs at lookpoint in portrait. Moderate telephoto rather than fly-through distortion.
 # Safer apartment stations: preserve yaw of source unless geometry blocks the face or key.
 vec=eye-targ; basefactor=.72 if typ not in ('ENTRY','GROUP','REVEAL','PAIR','TW','CROWN') else .88
 if typ=='KEY':basefactor=.92; vec.z+=1.6
 if typ=='LEASE':basefactor=.76;vec.z+=.3
 if typ=='TW':fs=max(fs,10.50);vec.x+=2.6
 if typ=='PAIR':fs=max(fs,7.7)
 if typ=='ENTRY':fs=max(fs,9.2)
 if typ=='HSHOE':fs=max(fs,8.4)
 if typ in ('H','W','B','EXIT','HBACK','HPROF','BPROFILE'):fs*=1.15
 angle,factor,lift=variants[variant]; ca,sa=cos(R(angle)),sin(R(angle));vec=V((ca*vec.x-sa*vec.y,sa*vec.x+ca*vec.y,vec.z+lift));eye=targ+vec*(basefactor*factor)
 lens=32*((eye-targ).length)/max(2.6,fs-push)
 if typ=='HSHOE':
  # 105..150: reveal both shoes in their own patch of floor as feet step forward/screen-right.
  pp=p['H'];shoeMid=V(((shoe1.location.x+shoe2.location.x)/2,(shoe1.location.y+shoe2.location.y)/2,.25))
  if i<151:
   targ=V((shoeMid.x*.53+pp.x*.47,shoeMid.y*.6+pp.y*.4,1.13))
   eye=targ+V((3.20,2.07,2.20)) if v2 else targ+V((2.55,3.12,2.06))
   lens=32*(eye-targ).length/(4.8 if v2 else 5.35)
  else:
   targ=V((pp.x,pp.y,3.02));eye=targ+V((1.17,4.24,.40));lens=32*(eye-targ).length/5.81
 if typ=='KEY':
  # Locked reverse high insert: outside the HUSBAND silhouette, across the tabletop toward the wrist.
  # His head is upstage of the keys; graph scores of a point inside his hand could otherwise reward an occluded station.
  targ=V((1.12,-.27,2.00+.12*u));eye=V((3.86,2.55,6.55)) if not v2 else V((4.66,1.55,5.51))
  lens=32*(eye-targ).length/(4.15 if not v2 else 3.85)
 return eye,targ,lens
variants=[(0,1,0),(13,.77,.22),(-15,.77,.22),(28,.68,.35),(-31,.7,.38),(43,.73,.50),(-48,.7,.60),(80,.77,1.25),(-83,.79,1.0),(0,.49,1.1),(135,.77,1.2),(-130,.76,1.25),(165,.8,1.2)]
def caller(ob):
 while ob:
  for k,r in actors.items():
   if r==ob:return k
  if ob==key:return 'KEY'
  if ob==lease:return 'LEASE'
  if ob==wallet:return 'WALLET'
  if ob in (shoe1,shoe2):return 'SHOE'
  ob=ob.parent
 return 'set'
def mark(typ):
 if typ in ('H','EXIT','ENTRY','HBACK','HPROF'):return [('H',2.4)]
 if typ=='HSHOE':return [('H',2.1),('SHOE',.3)]
 if typ in ('B','CROWN'):return [('B',2.4)]
 if typ=='W':return [('W',2.4)]
 if typ in ('PAIR','TW','REVEAL','BPROFILE'):return [('W',1.2),('B',1.35)]
 if typ=='GROUP':return [('W',1),('B',1),('H',.7)]
 if typ=='KEY':return [('KEY',2.8)]
 if typ=='LEASE':return [('LEASE',3.0)]
 return [('WALLET',1.4),('B',1.4)]
def vis(eye,q,keytype):
 vec=q-eye;ob=s.ray_cast(b.context.evaluated_depsgraph_get(),eye,vec.normalized(),distance=vec.length+.22)
 return float(ob[0] and caller(ob[4])==keytype)
def cscore(eye,target,purpose):
 seq=mark(purpose);score=0
 for k,w in seq:
  if k in actors:
   ob=meshes[k]['Head'];center=ob.matrix_world@V((0,-.30,0));torso=meshes[k]['Torso'].matrix_world@V((0,0,.4));look=ob.matrix_world.to_3x3()@V((0,-1,0));front=look.normalized().dot((eye-center).normalized())
   value=(.36*vis(eye,center,k)+.22*vis(eye,ob.matrix_world@V((.27,-.31,.04)),k)+.22*vis(eye,ob.matrix_world@V((-.27,-.31,.1)),k)+.2*vis(eye,torso,k))
   if k in ('W','B') and purpose in ('PAIR','BPROFILE'):faceweight=.08 if (purpose=='PAIR' and k=='B') else .36
   else:faceweight=.27
   if purpose=='HBACK':faceweight=0
   value+=faceweight*front
  else:
   ob={'KEY':key,'LEASE':lease,'SHOE':shoe1,'WALLET':wallet}[k]
   offs={'KEY':[(.15,-.18,0),(.1,.1,0),(-.2,0,0),(-.22,-.3,0)],'LEASE':[(0,0,.035),(.37,.4,.03),(-.37,-.4,.03)],'SHOE':[(0,0,.32)],'WALLET':[(.37,0,0),(-.36,0,0)]}[k]
   value=sum(vis(eye,ob.matrix_world@V(p),k) for p in offs)/len(offs)
  score+=w*value
 return score
cam_receipt={}
for j,(a,z) in enumerate(zip(CUTS[:-1],CUTS[1:])):
 dat=b.data.cameras.new('Shot %02d optic'%(j+1));dat.sensor_fit='VERTICAL';dat.sensor_height=32;dat.clip_start=.06;dat.clip_end=180;cam=b.data.objects.new('Wife %s / C%02d'%(version,j+1),dat);s.collection.objects.link(cam);camlist.append(cam)
 marker=s.timeline_markers.new('C%02d'%(j+1),frame=a+1);marker.camera=cam
 values=alt[j] if v2 else actmap1[j];options=variants if values[0] not in ('ENTRY','REVEAL') else variants[:7]
 scores=[0.0 for _ in options];proof=[]
 for ki in sorted(set([a+min(3,z-a-1),int(a+(z-a-1)*.33),int(a+(z-a-1)*.69),z-1])):
  for ix in range(len(options)):
   eye,tg,_=camera_pos(j,ki,a,z,values,ix);scores[ix]+=cscore(eye,tg,values[0])
 win=max(range(len(scores)),key=lambda ix:scores[ix]-.055*ix);cam_receipt[str(j+1)]={'shot':values[0],'station':win,'total_scores':scores}
 for i in sorted(set([a,z-1,*range(a,z,4)])):
  eye,target,lens=camera_pos(j,i,a,z,values,win);keyloc(cam,i+1,eye);keyrot(cam,i+1,point(eye,target));dat.lens=lens;dat.keyframe_insert('lens',frame=i+1)
(out/('camera-'+version+'.json')).write_text(json.dumps(cam_receipt))
# Extra deliberate hard cuts; no interpolation between setups.
def cut_camera(name,frame,target,eye,span):
 d=b.data.cameras.new(name+' Lens');d.sensor_fit='VERTICAL';d.sensor_height=32;d.clip_start=.06;d.clip_end=180;o=b.data.objects.new(name,d);s.collection.objects.link(o)
 o.location=eye;o.rotation_euler=point(eye,target);d.lens=32*(V(eye)-V(target)).length/span;mk=s.timeline_markers.new(name,frame=frame+1);mk.camera=o;return o
if not v2:cut_camera('C03B / doorway reaction',89,(1.48,-5.1,2.68),(.30,2.36,3.60),8.3)
# Native shoes have exited and remain beside the threshold. The short upper-body reaction is its own hard cut.
if v2 or not v2:cut_camera('C04B / gesture after leaving shoes',151,(-.28,-3.52,2.95),(1.22,.64,3.56),5.90)
if v2:
 s.frame_set(1330);wb=wallet.matrix_world.translation.copy();tar=V((wb.x,wb.y,1.93));eye=tar+V((-1.54,-2.42,.62))
 cut_camera('V2 wallet opens / last coin falls',1323,tar,eye,3.9)
 s.frame_set(1)
# Add original hair/backbone/marker fingerprint metadata. Preserve all animation through clean reopen.
s.camera=camlist[0];s.frame_set(1)
# Deterministic diffuse lighting for the stylised R6 studio. Source texture/face color still drives the output;
# the real sun is unobstructed only where architecture admits it, and casts actual mesh shadows.
wnt=s.world.node_tree;wb=wnt.nodes.get('Background'); wp=wnt.nodes.new('ShaderNodeLightPath'); mul=wnt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=1.15;wnt.links.new(wp.outputs['Is Camera Ray'],mul.inputs[0]);wnt.links.new(mul.outputs[0],wb.inputs['Strength']);wb.inputs[0].default_value=(.39,.64,.84,1)
for o in s.objects:
 if o.type=='LIGHT' and o.data.type=='SUN':o.data.angle=0;o.data.energy*=.46
s.world.cycles.sampling_method='NONE';s.render.dither_intensity=0
for o in s.objects:
 if o.type=='LIGHT' and 'bounce' in o.name.lower():o.data.energy=0
for m in b.data.materials:
 m.cycles.emission_sampling='NONE'
 if not m.use_nodes:continue
 nt=m.node_tree;pin=nt.nodes.get('Principled BSDF');outnode=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
 if not pin or not outnode:continue
 # Leave historic packed textures and bindings in the material; build a clean, non-noisy lit branch.
 c=pin.inputs['Base Color'];bas=next((l.from_socket for l in c.links),None)
 if bas is None:
  cr=nt.nodes.new('ShaderNodeRGB');cr.outputs[0].default_value=c.default_value;bas=cr.outputs[0]
 g=nt.nodes.new('ShaderNodeNewGeometry');dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(.30,-.44,.847);nt.links.new(g.outputs['Normal'],dot.inputs[0])
 rough=nt.nodes.new('ShaderNodeMapRange');rough.inputs['From Min'].default_value=-1;rough.inputs['From Max'].default_value=1;rough.inputs['To Min'].default_value=.48;rough.inputs['To Max'].default_value=.87;nt.links.new(dot.outputs['Value'],rough.inputs['Value'])
 em=nt.nodes.new('ShaderNodeEmission');nt.links.new(bas,em.inputs['Color']);nt.links.new(rough.outputs[0],em.inputs['Strength'])
 diff=nt.nodes.new('ShaderNodeBsdfDiffuse');nt.links.new(bas,diff.inputs['Color'])
 ad=nt.nodes.new('ShaderNodeAddShader');nt.links.new(em.outputs[0],ad.inputs[0]);nt.links.new(diff.outputs[0],ad.inputs[1]);nt.links.new(ad.outputs[0],outnode.inputs['Surface'])
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=3;s.cycles.use_denoising=False;s.cycles.max_bounces=0;s.cycles.diffuse_bounces=0;s.cycles.glossy_bounces=1;s.cycles.transparent_max_bounces=2;s.cycles.use_adaptive_sampling=False;s.cycles.seed=0;s.render.use_persistent_data=True
from mat_tune import apply_deterministic_mix
apply_deterministic_mix(s)
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15
s['edition']=version;s['film_rate']='30/1';s['caseline']='18 exact native R6 body meshes, 18 original rigid pivots; source-specific clothing on 2 donors; native Misc, no new facial features.'
s['source_clock']='0..1392 inclusive';s['audio_policy']='User-supplied mixed audio remains private; no music retrieved externally.';s['stage_donors']='Original ece78659 T1 H01/H02/H03 + EN04 Kenney furniture / 80a4d152 original stage. Isolated episode layout.'
for img in list(b.data.images):
 if img.users>0 and not img.packed_file and img.source=='FILE':
  try:img.pack()
  except Exception:pass
for _ in range(2):
 b.data.orphans_purge(do_recursive=True)
b.context.preferences.filepaths.save_version=0;s.render.filepath='//render-';b.ops.wm.save_as_mainfile(filepath=str(out/('WIFE_'+version+'.blend')),compress=True,check_existing=False)
print('WIFE_BUILT',version, len(s.objects), len(camlist),list(kp),list(gp),flush=True)
