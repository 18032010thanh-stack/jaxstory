"""Dad Strength E01; Blender scene authored from locked native, not original pixels. Frames 0:2915."""
import bpy as B, math, json, sys, os, random
from mathutils import Vector as V, Quaternion as Q, Matrix as M, Euler as E
from pathlib import Path
from math import sin,cos,pi
BASE=Path(os.environ.get('JAX_ROOT',str(Path.cwd().parent/'common'))).resolve()
OUT=Path(os.environ.get('DAD_DIR',str(Path.cwd()))).resolve()
VER=os.getenv('DAD_VER','V1');V2=VER=='V2';rng=random.Random(35485)
def col(h):
 h=h.strip('#')
 def f(i):
  x=int(h[i:i+2],16)/255;return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
 return [f(i) for i in (0,2,4)]+[1]
def mat(n,h,rough=.69,emit=0,metal=0):
 m=B.data.materials.get('DS.'+n)
 if m:return m
 m=B.data.materials.new('DS.'+n);m.diffuse_color=col(h);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=col(h);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if emit:b.inputs['Emission Color'].default_value=col(h);b.inputs['Emission Strength'].default_value=emit
 return m
S=B.context.scene
Dad=B.data.objects['DAD | R6'];Son=B.data.objects['Son'];Bro=B.data.objects['Brother'];Woman=B.data.objects['Mom'];Vendor=B.data.objects['Student White'];Kicker=B.data.objects['Student Blond']
roots=[Dad,Son,Bro,Woman,Vendor,Kicker];keep=set(roots)
for a in roots:keep.update(a.children_recursive)
for o in list(B.data.objects):
 if o not in keep:B.data.objects.remove(o,do_unlink=True)
for a in roots:
 for o in [a,*a.children_recursive]:
  original_hide=o.hide_render
  o.hide_viewport=False;o.hide_render=bool(original_hide) if a==Son else False
  if a==Woman and (o.name.startswith('Link.') or 'sunglass' in o.name.lower() or 'optical' in o.name.lower()):o.hide_render=True
  if o.animation_data:o.animation_data_clear()
  for md in o.modifiers:
   if md.type=='SUBSURF':md.levels=0;md.render_levels=0
 # Remove only source-labelled story variants (not normal costume); flag if any later.
 for o in a.children_recursive:
  if o.get('story_variant') or any(k in o.name.lower() for k in ['sunglass','mom mode','mom-mode','mother mode']):o.hide_render=True
DadD={o.name:o for o in Dad.children if o.type=='MESH'}
for b in Dad.pose.bones:b.matrix_basis=M.Identity(4)
# donor Baby from canonical stage .blend, same child actor root proportions; body never re-sculpted.
babyf=OUT/'docs/jax/scenes/cast0.blend'
with B.data.libraries.load(str(babyf),link=False) as (avail,load):load.objects=avail.objects
babyobjs=[o for o in load.objects if o]
Baby=next((o for o in babyobjs if o.name.split('.')[0]=='Baby' and o.type=='EMPTY' and o.parent is None and sum(c.type=='EMPTY' and any(v in c.name for v in ['Head','Arm','Leg','Torso']) for c in o.children)>=6),None)
if Baby is None:raise ValueError('native Baby not resolved')
use={Baby,*Baby.children_recursive}
for o in list(babyobjs):
 if o in use:
  S.collection.objects.link(o);o.hide_render=False;o.hide_viewport=False
 elif o in B.data.objects.values():B.data.objects.remove(o,do_unlink=True)
assert len([c for c in Baby.children_recursive if c.type=='MESH'])>=6 and .40 < Baby.scale.x < .46, (Baby.name,Baby.type,len(Baby.children_recursive),tuple(Baby.scale))
for ob in Baby.children_recursive:
 if ob.type=='MESH' and ob.parent and ob.parent.name.startswith('Face') and 'hair' not in ob.name.lower():ob.hide_render=True
roots.append(Baby);aliases={Dad:'Dad',Son:'Son',Bro:'Brother',Woman:'Neighbor',Baby:'Baby',Vendor:'Driver',Kicker:'Player'}
for o in [*roots]:o.rotation_mode='XYZ'
B.context.preferences.filepaths.save_version=0
def link(o):S.collection.objects.link(o);return o
def empty(n):return link(B.data.objects.new('DS.'+n,None))
def fit(glb,name,loc,size,m=None):
 prev=set(B.data.objects);B.ops.import_scene.gltf(filepath=str(OUT/'private/props'/{'truck.glb':'car/truck.glb','banana.glb':'food/banana.glb','cone.glb':'factory/cone.glb'}.get(glb,glb)));objs=list(set(B.data.objects)-prev);root=empty(name);ps=[]
 for o in objs:
  if o.type=='MESH':ps += [o.matrix_world@V(v) for v in o.bound_box]
 lo=V([min(v[k] for v in ps) for k in range(3)]);hi=V([max(v[k] for v in ps) for k in range(3)]);mid=(hi+lo)/2;mid.z=lo.z
 for o in objs:
  if o.parent is None:o.parent=root;o.location-=mid
  if m and o.type=='MESH':o.data.materials.clear();o.data.materials.append(m)
 root.scale=tuple(size[k]/max(.001,hi[k]-lo[k]) for k in range(3));root.location=loc;return root
def box(n,loc,ds,m,bev=.08,pa=None):
 B.ops.mesh.primitive_cube_add(size=1);o=B.context.object;o.name='DS.'+n;o.location=loc
 for v in o.data.vertices:v.co=V([v.co[k]*ds[k] for k in range(3)])
 o.data.materials.append(m)
 if bev:
  mod=o.modifiers.new('Friendly bevel','BEVEL');mod.width=min(bev,min(ds)*.35);mod.segments=2
  no=o.modifiers.new('Crisp flat faces','WEIGHTED_NORMAL');no.keep_sharp=True
 if pa:o.parent=pa
 return o
def orb(n,p,sc,m,pa=None,ico=False):
 if ico:B.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1)
 else:B.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1)
 o=B.context.object;o.name='DS.'+n;o.location=p;o.scale=sc;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=not ico
 if pa:o.parent=pa
 return o
def cyl(n,p,r,h,m,pa=None,axis=None):
 B.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=h);o=B.context.object;o.name='DS.'+n;o.location=p;o.data.materials.append(m)
 if axis:o.rotation_euler=V(axis).to_track_quat('Z','Y').to_euler()
 if pa:o.parent=pa
 return o
def bar(n,a,b,r,m,pa=None):
 a,b=V(a),V(b);return cyl(n,(a+b)/2,r,(b-a).length,m,pa,b-a)
def text(n,word,p,sz,m,pa=None):
 f=B.data.curves.new('DS.'+n,'FONT');f.body=word;f.align_x='CENTER';f.align_y='CENTER';f.size=sz;f.extrude=.009;f.resolution_u=4
 o=link(B.data.objects.new('DS.'+n,f));o.location=p;o.rotation_euler[0]=pi/2;f.materials.append(m)
 if pa:o.parent=pa
 return o
def area(n,loc,aim,energy,size,color):
 d=B.data.lights.new(n,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=col(color)[:3];o=link(B.data.objects.new(n,d));o.location=loc;o.rotation_euler=(V(aim)-o.location).to_track_quat('-Z','Y').to_euler();return o
paper=mat('porcelain','F5F1E2');ivory=mat('vanilla plaster','FFE4A5');mint=mat('glass green','A5D9CC');tile=mat('oat porcelain','F1E9D9');edge=mat('nickel','A8B4B6',.34,0,.45);ink=mat('deep teal','133F48');blue=mat('glacier cabinet','72AEC0');gold=mat('honey','FEC933');wood=mat('honey maple','B16E43');walnut=mat('walnut','663522');red=mat('coral','E95443');black=mat('charcoal','202430');green=mat('leaf','40A45F');sky=mat('sunny glass','8CDCE9',.45,.2);orange=mat('tangerine','F39C56')
# Spatially separated stages; near planes do not cross other rooms/cameras.
def room(x,w,floor,extras):
 box('floor',(x,-2,-.2),(27,32,.38),floor,.025);box('rear wall',(x,6,6.3),(23,.32,12.8),w,0);box('left wall',(x-11.35,.6,6.3),(.35,11.1,12.8),w,0)
 box('right room wall',(x+11.35,.7,6.3),(.34,11.4,12.8),w,0)
 # Continuous plaster return and actual ceiling; wall crown is decorative instead of a skyline.
 for label,loc,ds in [('rear high plaster',(x,6,16.6),(23,.33,8.05)),('left high plaster',(x-11.35,.6,16.6),(.35,11.1,8.05)),('right high plaster',(x+11.35,.6,16.6),(.35,11.1,8.05)),('flat ceiling',(x,1.2,20.54),(23.1,10.4,.54))]:
  slab=box(label,loc,ds,paper if label=='flat ceiling' else w,.0);slab.visible_shadow=False
 box('skirting',(x,5.73,.32),(22.8,.17,.62),paper,.035);box('crown rail',(x,5.65,12.3),(23,.43,.38),paper,.06)
 if extras=='tile':
  for i in range(-5,6): box('tile joint x',(x+i*2.1,1,.006),(.025,18,.015),edge,.0)
  for i in range(-4,4): box('tile joint y',(x,i*2.15,.009),(23,.025,.014),edge,0)
 elif extras=='wood':
  for i in range(17):box('floor seam',(x,-7+i*.9,.009),(22,.027,.012),walnut,0)
 area('warm bounce '+str(x),(x-6,-8,11),(x,1,4.3),1350,7,'FFF2E1')
 area('window glow '+str(x),(x+5,2.7,11),(x,1,4),850,6,'DBF7FF')
def window(x,y,z):
 box('window frame',(x,y,z),(6.1,.3,4.45),ivory,.09);box('sun glass',(x,y-.2,z),(5.75,.15,4.08),sky,.08)
 for zz in (-.05,):box('window mullion',(x,y-.34,z+zz),(5.8,.10,.14),paper,.035)
 box('window vertical',(x,y-.35,z),(.13,.12,4.1),paper,.02)
 orb('sunrise pane',(x+1.23,y-.3,z+.84),(.65,.06,.65),gold)
kx,bx,lx,px=0,40,80,180
# Surface-only episode collar on the single Dad R6 for weak state; it bridges the donor's
# stock torso and original head, rather than growing the muscle layer before the banana.
neck=cyl('neutral neck*',(0,0,0),.44,.76,mat('warm neck','D99B62'))
neck.parent=Dad;neck.parent_type='BONE';neck.parent_bone='Torso';neck.matrix_parent_inverse=(Dad.data.bones['Torso'].matrix_local @ M.Translation((0,Dad.data.bones['Torso'].length,0))).inverted();neck.location=(0,0,4.65)
for sign_side,side_bone in [(-1,'Left Arm'),(1,'Right Arm')]:
 # Sleeve cap occupies the donor's shoulder hinge in the explicitly weak costume state.
 cp=orb('weak cloth shoulder '+side_bone,(0,0,0),(.64,.38,.48),mat('weak tank bronze','A1512F'))
 cp.parent=Dad;cp.parent_type='BONE';cp.parent_bone=side_bone
 cp.matrix_parent_inverse=(Dad.data.bones[side_bone].matrix_local @ M.Translation((0,Dad.data.bones[side_bone].length,0))).inverted()
 cp.location=(sign_side*1.19,0,4.39)
 cp.hide_render=False;cp.keyframe_insert(data_path='hide_render',frame=1)
 cp.hide_render=True;cp.keyframe_insert(data_path='hide_render',frame=1740)
# Source-specific antagonist clothing on original R6 topology. This is not the canonical mother's role in this story.
for mesh in Woman.children_recursive:
 if mesh.type!='MESH':continue
 if any(k in mesh.name for k in ['| Torso','| Left Arm','| Right Arm']):
  mesh.data.materials.clear();mesh.data.materials.append(mat('neighbor cornflower knit','76A7DD'))
 elif '| Left Leg' in mesh.name or '| Right Leg' in mesh.name:
  mesh.data.materials.clear();mesh.data.materials.append(mat('neighbor light jeans','E4E7DF'))
for mesh in Baby.children_recursive:
 if mesh.type!='MESH':continue
 if 'hair' in mesh.name.lower():mesh.data.materials.clear();mesh.data.materials.append(mat('sister icy crop','E9F2F3'))
 elif 'Torso' in mesh.name or 'Leg' in mesh.name:mesh.data.materials.clear();mesh.data.materials.append(mat('sister black playsuit','293139'))
Baby['episode_role']='Baby sister; exact existing native Baby pivot hierarchy'
if 'Woman' in locals():Woman['episode_role']='Park visitor; licensed canonical R6 body, episode knit color'
room(kx,ivory,tile,'tile');room(bx,mint,tile,'tile');room(lx,mat('sage plaster','A7CDBC'),wood,'wood')
# This JAX/CC0 refrigerator is retained as a modeled kitchen landmark while the episode's hinged door is animated.
fridge=fit('kitchenFridge.glb','fridge body',(3.35,2.4,0),(4.35,3.16,8.5));fridge.rotation_euler[2]=0 # donor front originally faces -Y; rear face must not mask the cavity
for donor in fridge.children_recursive:
 if 'door' in donor.name.lower():donor.hide_render=True
door=empty('opening fridge door');door.location=(5.47,.65,.0)
box('lower fridge swinging',(-2.10,0,3.20),(4.18,.32,6.0),paper,.14,door);box('freezer front',(3.35,.49,7.32),(4.2,.41,1.86),paper,.13)
bar('fridge grip',(-3.79,-.37,4.35),(-3.79,-.37,5.78),.09,edge,door);orb('magnet',(-2.2,-.225,4.85),(.23,.065,.23),red,door)
lining=mat('icebox inlet','8DBAC4');rim=mat('shelf seafoam rim','488694');box('empty cool rear',(3.35,2.55,3.6),(3.65,.11,5.7),lining,.07)
for zz in (1.30,3.08,4.95):
 box('empty glass shelf',(3.35,1.52,zz),(3.63,1.45,.11),paper,.035);box('empty shelf edge',(3.35,.73,zz-.035),(3.66,.14,.15),rim,.025)
for x in (-6.3,-2.8):fit('kitchenCabinet.glb','kitchen cabinet',(x,3.8,0),(3.55,2.75,3.45))
for i in [-1,0]:
 box('wall mounted kitchen cabinet',(kx-4.3+i*3.3,5.48,7.13),(3.15,.72,2.45),blue,.15)
 box('cabinet pull',(kx-3.3+i*3.3,5.02,6.7),(.11,.1,.50),edge,.035)
box('island',(kx+7.45,-2.2,1.4),(4.3,3.2,2.8),blue,.12)
box('island top',(kx+7.45,-2.2,2.89),(4.49,3.40,.27),mat('slate counter','8DAEB5'),.13)
box('counter',(kx-4.7,3.7,3.5),(7.24,3.1,.33),paper,.11)
for i in range(3): orb('counter fruit',(-5.5+i*.52,3.1,4),(.32,.33,.3),[red,orange,green][i])
clock=cyl('clock red trim',(4.1,5.68,10.35),1.03,.22,red,axis=(0,-1,0));clock=cyl('clock dial',(4.1,5.52,10.35),.91,.17,paper,axis=(0,-1,0));bar('clock hand',(4.1,5.39,10.35),(4.1,5.39,10.96),.048,ink);bar('clock hand h',(4.10,5.37,10.35),(3.62,5.37,10.55),.064,ink)
fit('kitchenSink.glb','bath sink',(bx-1.8,1.7,0),(5.2,3.1,4.0));box('bath mirror frame',(bx-1.7,5.73,7.3),(5.7,.28,4.1),paper,.17);box('bath mirror',(bx-1.7,5.48,7.3),(5.28,.16,3.7),mat('silvered','ACE1E1',.26),.12)
for i in range(9):box('bath dado',(bx-10+i*2.5,5.68,2.4),(2.47,.18,4.36),paper,.025)
box('brush handle',(bx-1.2,.38,4.18),(1.66,.23,.23),mat('cobalt','2D65B2'),.08);box('bristles',(bx-1.87,.38,4.32),(.53,.26,.19),paper,.04)
box('toilet tank',(bx+5.2,3.37,3.1),(2.4,1.5,3.2),paper,.28);orb('bowl',(bx+5.2,2.1,1.19),(1.3,1.7,.94),paper);box('flush silver',(bx+4.58,2.56,3.95),(.59,.12,.18),edge,.035)
window(lx-3.2,5.59,7.8);fit('loungeSofa.glb','sofa',(lx-3.3,3,0),(7.6,3.05,3.45));box('tv credenza',(lx+6.54,3.1,1.55),(5.1,2.2,3.0),walnut,.15);fit('computerScreen.glb','TV',(lx+6.5,3.0,3.05),(5.05,.8,3.7))
# Single story props with world-space animated anchors, never baked source pixels.
def placard(n,label):
 a=empty(n);bar(n+' pole',(0,0,0),(0,0,3.95),.102,wood,a);box(n+' face',(0,0,3.35),(4.05,.18,2.07),paper,.18,a);text(n+' letters',label,(0,-.13,3.33),.91,red,a);return a
help_sign=placard('help sign','HELP');back_sign=placard('back sign','BACK OFF!')
# Front edge of Sunny Park: triangle of gate, playground, and actual water. Background assets are linked from immutable T1.
grass=mat('spring turf','74BC69');darkleaf=mat('forest','397756');rock=mat('shore boulder','90A5AE');path=mat('walkway','F0DDAD');stone=mat('pier','AA5142');lake=mat('pond water','64BED0',.23);play=mat('round jungle','EC7662')
box('park turf',(px,8,-.25),(101,70,.5),grass,.03);box('path family',(px-.35,5,-.008),(7.1,49,.10),path,.08);box('gate crosspath',(px-2,10,.018),(50,4.2,.09),path,.09)
for xx in [-6.65,6.65]:
 box('brick gateway',(px+xx,9.87,5.6),(1.45,1.75,11.15),stone,.14)
 for k in range(14):
  box('brick tonal bands',(px+xx,8.982,.65+k*.73),(1.47,.041,.05),mat('light brick','D79570'),0)
 box('pillar capital',(px+xx,9.87,11.21),(1.75,2.06,.44),paper,.085)
box('park lintel',(px,9.87,11.60),(15.1,1.3,1.78),ink,.18);text('SUNNY PARK','SUNNY PARK',(px,9.12,11.63),1.17,gold)
for n in [-18,-12,12,18]:
 for j in range(12):
  x=px+n-3+j*.57;box('fence post',(x,9.94,1.54),(.24,.26,3.05),paper,.085)
 for z in [.72,2.13]:box('fence slat',(px+n,10,z),(6.4,.23,.22),paper,.035)
def bench(x,y):
 for dy in (-.55,0,.55):box('bench slat',(x,y+dy,2.84),(7.9,.46,.38),wood,.13)
 for z in [3.75,4.38,5.01]:box('bench back',(x,y+.97,z),(8,.24,.45),wood,.1)
 for dx in (-3.2,3.2):
  for dy in (-.5,.59):box('bench leg',(x+dx,y+dy,1.38),(.30,.30,2.76),ink,.06)
  box('back support',(x+dx,y+.95,3.26),(.20,.23,4),ink,.04)
bench(px+17, 1.7);bench(px+9.8,14.2)
# Colorful slide. No access to prebuilt JAX park slide; this story-specific geometry shows its mechanic.
xx=px+10.25; yy=5.6
for dx in [-1.8,1.8]:
 for dy in [-1.6,1.6]:bar('slide post',(xx+dx,yy+dy,0),(xx+dx,yy+dy,6.1),.17,blue)
box('play platform',(xx,yy,4.5),(4.2,3.65,.36),gold,.11)
B.ops.mesh.primitive_cone_add(vertices=4,radius1=3.4,radius2=0,depth=2);roof=B.context.object;roof.name='DS.play canopy';roof.location=(xx,yy,7.0);roof.rotation_euler[2]=pi/4;roof.data.materials.append(play)
for i in range(7):bar('ladder rung',(xx-1.6,yy-1.8-i*.31,4.35-i*.68),(xx+.22,yy-1.8-i*.31,4.35-i*.68),.105,[play,blue,green,gold][i%4])
for i in range(9):
 u=i/8.;box('slide stripe',(xx+.95,yy-2.0-u*6.8,4.4*(1-u)+.15),(1.78,1,.27),[gold,orange][i%2],.09).rotation_euler[0]=.51
for xo in [-16,15]:
 for i in range(4):
  x=px+xo+(i%2)*2.65;y=1+(i//2)*3.18;orb('leaf cushion',(x,y,1.3),(2.05,1.8,1.4),darkleaf if i%2 else green,ico=True)
gx=px-7.5;gy=7.2
for dx in [-2.75,2.75]:bar('goal posts',(gx+dx,gy,0),(gx+dx,gy,4.0),.11,paper)
bar('crossbar',(gx-2.75,gy,4.0),(gx+2.75,gy,4.0),.12,paper)
for i in range(10):bar('goal net upright',(gx-2.67+i*.59,gy+.12,0),(gx-2.67+i*.59,gy+.12,4),.027,paper)
for i in range(7):bar('goal net across',(gx-2.7,gy+.12,i*.62),(gx+2.7,gy+.12,i*.62),.026,paper)
pondx=px-14;pondy=-9.2
orb('park pond',(pondx,pondy,.05),(6.35,4.45,.17),lake)
for i in range(25):
 a=i*2*pi/25;orb('water stones',(pondx+6.2*cos(a),pondy+4.23*sin(a),.19),(.85,.58,.48),rock,ico=True)
for i in range(5):
 a=.4+i*.82;orb('lily',(pondx+3.1*cos(a),pondy+2.1*sin(a),.24),(.43,.36,.032),green)
# Immutable scoped T1 background objects (pinned .blend originals never modified).
t1=BASE/'map/maps/T1-original/T1-town-houses.blend'
with B.data.libraries.load(str(t1),link=False) as (avail,load):
 load.objects=[n for n in avail.objects if any(n.startswith('T1 H%02d '%i) for i in [8,9,10,11,12,13,14]) or any(n.startswith('Town park tree %04d'%i) for i in [5,6,7,8,9,10,11,12,13,14,15]) or n=='North snow ridge']
towncoll=B.data.collections.new('Original T1 excerpt unchanged');towned=load.objects
for o in towned:
 if o:towncoll.objects.link(o)
inst=empty('T1 background instanced');inst.instance_type='COLLECTION';inst.instance_collection=towncoll;inst.location=(px,40,0);inst.scale=(1.35,1.35,1.35)
distant=[mat('fir mint','67AD81'),mat('fir deep','428476'),mat('sun foliage','8AC366'),mat('sage trees','A4CC7D')]
for i in range(19):
 x=px-43+i*5.3;y=20+rng.uniform(0,5);z=rng.uniform(7,11);bar('maple trunk',(x,y,0),(x,y,z*.6),.32,walnut)
 for j in range(3):orb('canopy',(x+rng.uniform(-1.5,1.5),y+rng.uniform(-.7,.7),z-1.3+j*.56),(2.5-j*.23,2.2,2.3-j*.16),distant[(i+j//2)%4],ico=True)
# Original soccer prop: truncated polyhedron landmarks, alternating patches in a quiet white base.
Ball=empty('soccer ball');orb('ball leather',(0,0,0),(.83,.83,.83),paper,Ball)
for i in range(12):
 z=1-(i+.5)/6;a=i*2.39996;u=V(((1-z*z)**.5*cos(a),(1-z*z)**.5*sin(a),z));o=orb('football patch',u*.813,(.23,.23,.05),black,Ball);o.rotation_euler=u.to_track_quat('Z','Y').to_euler()
ball2=empty('kick streak ball');orb('additional soccer',(0,0,0),(.69,.69,.69),paper,ball2)
for i in range(6):
 a=i*2.4;u=V((cos(a),sin(a),(-1)**i*.4)).normalized();o=orb('soccer patch two',u*.682,(.21,.21,.05),black,ball2);o.rotation_euler=u.to_track_quat('Z','Y').to_euler()
Truck=empty('banana truck full assembly')
truck=fit('truck.glb','licensed truck chassis',(0,0,0),(7.5,4.6,3.5));truck.parent=Truck
box('lemon truck service body',(0,.1,4.29),(6.7,3.68,3.0),gold,.37,Truck)
box('lemon lower trim',(0,-1.82,3.30),(6.25,.18,.51),gold,.07,Truck)
box('shop window',(0,-1.82,4.46),(3.1,.21,1.44),ink,.08,Truck);box('shop bar',(0,-2.1,3.66),(3.64,.8,.19),gold,.07,Truck)
for i in range(7):box('shop awning',(-1.78+i*.58,-2.20,5.49),(.59,1.25,.20),[gold,paper][i%2],.055,Truck)
text('truck logotype','BANANA CO.',(-.05,-1.84,2.77),.41,ink,Truck)
banana=fit('banana.glb','banana hero',(0,0,0),(1.4,.72,.70),gold)
roofbanana=fit('banana.glb','roof fruit',(0,.1,5.80),(4.8,1.3,2.4),gold);roofbanana.parent=Truck
def banana_copy(n,template):
 a=template.copy();a.name='DS.'+n;S.collection.objects.link(a)
 def children(f,pa):
  for o in f.children:
   c=o.copy();S.collection.objects.link(c);c.parent=pa;children(o,c)
 children(template,a);return a
showers=[banana_copy('rain%02d'%i,banana) for i in range(12)]
bubbles=[orb('pond bubbles %02d'%i,(0,0,-12),(.26,.26,.26),mat('bubble','C6FAF2')) for i in range(6)]
# Source pull/knock-back uses real rigid sign. The floor shadow at the confrontation is lit from rear left.
sun=B.data.lights.new('golden day','SUN');sun.energy=2.05;sun.angle=.085;sun.color=col('FFF3D4')[:3];su=link(B.data.objects.new('DS.direct sunshine',sun));su.rotation_euler=(.65,-.46,-.28)
area('park key',(px-11,-16,18),(px,2,3),3000,12,'FFF9EB')
S.world=B.data.worlds.new('DS.pastel skylight');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs['Color'].default_value=col('C5E7F3');S.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.45
# Render engine uses actual native geometry, surface materials, shadows and color. No prior render is a guide image.
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=int(os.getenv('DAD_SAMPLES','3'));S.cycles.use_denoising=True;S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=1;S.cycles.transparent_max_bounces=2
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.35;S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=int(os.getenv('DAD_PERCENT','25'));S.render.fps=60;S.render.fps_base=1;S.render.use_file_extension=True;S.render.use_persistent_data=True;S.frame_start=1;S.frame_end=2916
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=5
C=link(B.data.objects.new('DS.cut camera',B.data.cameras.new('Cut lens')));C.data.lens=38;C.data.sensor_fit='VERTICAL';C.data.sensor_height=36;C.data.clip_start=.06;C.data.clip_end=1300;S.camera=C
import bisect
ids=[1,5,8,14,16,17,18,20,23,25,39,44,47,52,59,88,98,99,102,121,133,137,116,95]
atlas=B.data.images.load(str(OUT/'private/authentic-Misc-ep.png'));atlas.pack();face_ctl={}
for a in [Dad,Son,Bro,Woman,Vendor,Kicker,Baby]:
 hd=next(x for x in a.children_recursive if x.type=='MESH' and (x.name=='R6 | Head' if a==Dad else x.name.split('.')[0]==a.name.split('.')[0]+' | Head'))
 if a==Baby:
  _d=hd.data;uv=_d.uv_layers.active or _d.uv_layers.new()
  for poly in _d.polygons:
   for ii in poly.loop_indices:
    x,y,z=_d.vertices[_d.loops[ii].vertex_index].co;uv.data[ii].uv=(.5+.77*x,.50+.83*(z+.087)) if poly.center.y<-.20 else (.001,.001)
 m=hd.active_material.copy();m.name='DS.Native Misc '+aliases[a];hd.active_material=m;m.use_nodes=True;nt=m.node_tree
 uv=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mult=nt.nodes.new('ShaderNodeVectorMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=(.1666667,.25,1)
 nt.links.new(uv.outputs['UV'],mult.inputs[0]);nt.links.new(mult.outputs[0],mp.inputs[0]);tx=nt.nodes.new('ShaderNodeTexImage');tx.image=atlas;tx.extension='CLIP';nt.links.new(mp.outputs[0],tx.inputs[0]);mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=m.diffuse_color;nt.links.new(tx.outputs['Alpha'],mix.inputs[0]);nt.links.new(tx.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color']);face_ctl[a]=mp.inputs['Location']
Rest={a:tuple(a.location) for a in roots}
J={a:{c.name.split('.')[0][len(a.name.split('.')[0])+1:]:c for c in a.children if c.type=='EMPTY'} for a in roots if a!=Dad}
# Native Baby has older skinned children and preset face/r6, not the full-grown Son made small.
for a,d in J.items():
 for k,o in d.items():o.rotation_mode='QUATERNION'
for b in Dad.pose.bones:b.rotation_mode='QUATERNION'
def deg(x):return x*pi/180
def clamp(x):return max(0,min(1,x))
def ease(x):x=clamp(x);return x*x*(3-2*x)
def ease4(x):return 1-(1-clamp(x))**3
def interp(a,b,t):return a+(b-a)*t
def lerp3(a,b,t):return tuple(interp(a[i],b[i],t) for i in range(3))
def k(o,path,f):o.keyframe_insert(data_path=path,frame=f,group='DS animated')
def expr(a,i,f):
 if a not in face_ctl:return
 j=ids.index(i);v=face_ctl[a];v.default_value=(j%6/6,(3-j//6)/4,0);v.keyframe_insert(data_path='default_value',frame=f)
def cq(x=0,y=0,z=0):return E(tuple(deg(v) for v in (x,y,z)),'XYZ').to_quaternion()
def joint(a,n,rx,ry,rz,f):
 q=cq(rx,ry,rz)
 if a==Dad:
  p=Dad.pose.bones.get(n)
  if not p:return
  rest=p.bone.matrix_local.to_quaternion();p.rotation_quaternion=rest.inverted()@q@rest;k(p,'rotation_quaternion',f)
 else:
  ob=J[a].get(n)
  if not ob:return
  ob.rotation_quaternion=q;k(ob,'rotation_quaternion',f)
def pose(a,f,P=(0,0,0),yw=0,tilt=0,roll=0,arms=(0,0),spread=(0,0),legs=(0,0),head=(0,0,0),face=1,tor=0):
 x,y,z=P;a.location=(x,y,z+Rest[a][2]);a.rotation_euler=tuple(deg(v) for v in (tilt,roll,yw));k(a,'location',f);k(a,'rotation_euler',f)
 for i,key in enumerate(('Left','Right')):
  joint(a,key+' Arm',-arms[i],spread[i]*(1 if i==0 else -1),0,f);joint(a,key+' Leg',-legs[i],0,0,f)
 joint(a,'Head',head[0],head[1],head[2],f);joint(a,'Torso',tor,0,0,f);expr(a,face,f)
def objpose(o,f,p,angles=(0,0,0)):
 o.location=p;o.rotation_euler=tuple(deg(v) for v in angles);k(o,'location',f);k(o,'rotation_euler',f)
def cam(f,tar,eye,h,dutch=0):
 C.location=V(tar)+V(eye).normalized()*(h*C.data.lens/C.data.sensor_height);C.rotation_euler=(V(tar)-C.location).to_track_quat('-Z','Y').to_euler()
 C.rotation_euler.rotate_axis('Z',deg(dutch));k(C,'location',f);k(C,'rotation_euler',f)
cuts=[x[0] for x in json.load(open(OUT/'qa/cuts-exact.json'))]+[2916]
# Narrative phase boundaries. Version 2 changes blocking and visual reveal, not cause, premise or spoken clock.
desc=['fridge handle tugs','loses balance and sits','toothbrush refuses to lift','HELP board tips him backward','son presents empty fridge','family escorts Dad','park establishes incoming ball','impact and recoil','father tumbles into hedge','brother becomes shield','kick and rebound','ball ricochets upward','brother deliberately eats ball','goal now safe','woman confronts','orders him to move','shoves him','falls like a leaf','son calls her out','toothbrush visual reminder','son challenges bully','baby hoists BACK OFF board','woman responds','baby board swings and knocks woman','woman splashes in pond','music / truck approaches','Dad crawls to hatch','banana handed to Dad','takes first bite and earth reacts','muscles restored','lifts banana truck overhead','bananas spill overhead','unnoticed by woman underwater','bubbles and floating bananas','woman climbs out','father sits at bench','woman looks for baby','empty seat beside Dad','baby buys more bananas','woman walks back','taunts her target','strikes him','her hand hurts','Dad slowly rises','shadow envelops her','narrator turns to audience','graphic visual sting']
# 49 source views, some descriptions are finer than named beats.
# Define story-canonical porch/park staging. Coordinates given in original native units (no scale-to-camera).
def animate(si,f0,f1,index):
 u=(index-f0)/max(1,f1-f0);e=ease(u);w=sin(pi*u);tw=sin(2*pi*u);t=index/60;f=index+1
 # Hide all actors/props by actual staging outside stage. Kept keys secure against next-cut drift.
 defaults={a:((0,-80,-36),0,0,0,(0,0),(0,0),(0,0),(0,0,0),1,0) for a in roots}; props={o:((0,-90,-34),(0,0,0)) for o in (help_sign,back_sign,Ball,ball2,Truck,banana,*showers,*bubbles)}
 X=px
 def A(a,x,y,z=0,yaw=0,tilt=0,roll=0,ar=(0,0),sp=(0,0),lg=(0,0),head=(0,0,0),face=1,tor=0):
  defaults[a]=((x,y,z),yaw,tilt,roll,ar,sp,lg,head,face,tor)
 def P(o,x,y,z,rx=0,ry=0,rz=0):props[o]=((x,y,z),(rx,ry,rz))
 def view(tar,dp,h,d=0):
  nonlocal target,eye,height,dutch
  target,eye,height,dutch=tar,dp,h,d
 target,eye,height,dutch=(0,0,4.3),(-.45,-1,.25),12,0
 if si<=4:
  if si in (0,1):
   fr=1 if si==1 else 0;pull=sin(pi*u*.97)**2
   # Hand remains at the fridge handle until a late lost grip; pelvis drops to the tiled floor.
   l=clamp((u-.34)/.45) if fr else 0;drop=ease(l)
   A(Dad,-1.50-.70*drop,-.46-.23*drop,-1.64*drop,47 if not V2 else 54,-8+6*pull-26*drop,
     -3*pull,ar=(28+25*pull+83*drop,51+21*pull+65*drop),sp=(4,-2),lg=(51*drop,59*drop),
     head=(10-24*drop,3*pull,-12),face=102 if drop>.5 else (116 if pull>.45 else 16))
   view(((.43 if not fr else .58),.60,4.65),(-.78 if not fr else -.35,-1,.17 if not fr else .55),(15.40 if not fr else 15.25)-.45*pull)
   if V2: # V2 opens on grip, slides laterally to reveal slumped Dad rather than repeating the wide source camera.
    view((.74-.52*e,.35,5.05-.8*drop),(-.26-.75*e,-1,.04+.33*drop),(11.90 if not fr else 14.2)+.65*e,-3*w)
  elif si==2:
   A(Dad,bx+1.69,-.53,0,-59,7+3*w,1,ar=(47+10*w,39+9*tw),sp=(5,7),head=(14+5*w,2,10),face=116 if u>.35 else 16)
   view((bx+.46,.65,4.65),(-.19,-1,.26),14.85)
   if V2:view((bx-.06,.62,4.66),(-.12+.15*e,-1,.35),11.9+1.6*e)
  elif si==3:
   fall=ease((u-.42)/.45);A(Dad,lx,0,.1+1.45*fall,0,-51*fall,6*w,ar=(43+90*fall,95+62*fall),sp=(22,10),lg=(22+59*fall,-9+68*fall),head=(5-17*fall,0,0),face=102 if fall>.25 else 20)
   P(help_sign,lx+3.25+.30*fall,-.38,6.75-.5*fall,-5-34*fall,14*fall,0);view((lx+.35,.36,5.34),(0,-1,.15),14.5+1.1*fall)
   if V2:view((lx+.42,.28,5.1-.16*e),(-.35,-1,.07+.24*e),13.6+1.6*fall,3*w)
  else:
   door.rotation_euler[2]=deg(9+96*ease(u/.60));k(door,'rotation_euler',f)
   A(Son,-.85,-.17,0,49-61*e,0,0,ar=(3,29+53*e),sp=(5,10+20*e),head=(1,3,-15*e),face=133 if u>.37 else 23)
   view((.83,.53,4.10),(.36,-1,.07),10.1-.4*e)
   if V2:view((.8+.65*(1-e),.45,4.1),(.12,-1,.165),7.9+1.35*e)
 else:
  # General park setup / hidden in unneeded views; bank, hedge and family face toward the action.
  D=(X+1.55,4.9);so=(X-2.1,2.8);br=(X-3.65,4.9);ba=(X+3.85,3.55)
  if si<=7:
   A(Son,*so,yaw=10,ar=(9,35+9*tw),head=(-4,0,-11),face=16)
   A(Bro,*br,yaw=-8,ar=(12,8),head=(0,0,13),face=17)
   A(Baby,*ba,yaw=-8,ar=(31,43),head=(-3,1,8),face=1)
   hit=ease((u-.43)/.2) if si==7 else 0
   A(Dad,D[0]+hit*.58,D[1]+hit*.35,hit*.48,-7,-5-19*hit,8*hit,ar=(12+115*hit,15+123*hit),sp=(4+20*hit,5+18*hit),head=(6-16*hit,2,8),face=102 if hit>.4 else 16)
   P(back_sign,ba[0]+.87,ba[1]-.20,.70,2,(-5+3*tw),-8)
   if si==5:view((X+.25,4.2,4.2),(.26,-1,.20),13.6-.5*e)
   if si==6: 
    P(Ball,X-7.4+5.5*e,3,3.4+3.2*w,35*u,0,290*u);view((X-.3,4.9,4.6),(-.06,-1,.18),19.1-3*e)
   if si==7:
    P(Ball,X-4.5+9.5*e,4.05,7.1-3.3*e+1.2*w,170*u,0,440*u);view((D[0],D[1],6.1),(.29,-1,.09),8.7+.5*hit)
  elif si==8:
   v=ease4(u/.72);A(Dad,X+2.0+9*v,4.66-2.9*v,.45+3.8*sin(v*pi)+9.05*v,8+15*v,-12-150*v,10+18*w,ar=(111,138),sp=(17,13),lg=(40,-37),head=(12,0,3),face=102)
   A(Baby,*ba,yaw=51,ar=(33,50));P(back_sign,ba[0]+.9,ba[1]-.15,.75,0,-9,0)
   view((X+4.75+1.4*v,4.2,4.8),(-.1,-1,.18),16.8+1*w)
  elif si<=13:
   if si in (9,):
    A(Dad,X+10.4,2.25,9.50,19,-150,10,ar=(82,76),lg=(37,-31),face=102)
    A(Bro,X-2.9+4*e,2.75,0,52-57*e,3*w,0,ar=(48+43*e,24+57*e),sp=(18*e,32*e),lg=(35*tw,-35*tw),face=18)
    A(Baby,*ba,yaw=-15,ar=(40,52));P(back_sign,ba[0]+.87,ba[1]-.24,.7,0,-12,-8)
    view((X+1.75,3.06,3.18),(.23,-1,.22),9.7)
   else:
    A(Kicker,gx+.1,gy-.1,0,-24 if V2 else 16,7*w,0,ar=(28+7*w,15),lg=(3,12+59*w),head=(-4,0,0),face=18)
    A(Bro,X-.75,3.0,0,-36+19*e,2,0,ar=(44+e*19,44+e*17),sp=(25,25),head=(2,-5,-15+17*e),face=88 if si==12 and u>.34 else (95 if si==13 else 17))
    if si==10:
     P(Ball,gx+1.2+5.8*e,6.85-3.6*e,1.0+2.8*w,0,210*u,235*u);P(ball2,X+.2-4.8*e,3.1+1.7*e,2.9+3.3*w,160*u,0,20)
     view((X-5.6,6.75,2.94),(-.24,-1,.17),11.1)
    elif si==11:
     P(Ball,X-2.1+3.5*e,2.4,3.1+5.3*w,153*e,64*e,130*e);view((X-.65,3,3.45),(.5,-1,.16),8.5)
    elif si==12:
     P(Ball,X-.68,2.34,6.55-2.13*ease(u/.52),0,97*min(u,.57),80*min(u,.57))
     view((X-.8,2.7,4.18),(-.28,-1,.11),6.5-.48*w)
    else:view((gx+.6,gy-.3,3.0),(-.2,-1,.13),12.8)
  elif si<=25:
   # The woman gestures, shoves, Dad falls. Baby physically swings the sign. Woman arcs toward the same pond.
   dw=ease((u-.38)/.40) if si in (16,17) else 0
   locd=(X+4.15,1.18);locw=(X+.12,1.62);Dgone=si>=18
   A(Son,X-3.15,1.18,0,33,0,0,ar=(7,45+21*w if si in (18,20) else 18),sp=(5,15),head=(0,2,-12),face=18 if si in (18,20) else 16)
   A(Bro,X-1.8,5.18,0,9,0,0,ar=(8,8),head=(0,0,-10),face=16)
   if not Dgone:
    A(Dad,locd[0]+2.4*dw,locd[1]-.3*dw,.92*dw,-43,-6-75*dw,10*dw,ar=(21+93*dw,25+86*dw),lg=(25*dw,38*dw),head=(5,0,12),face=102 if si>=16 else 16)
   else:A(Dad,X+5.95,.20,1.15,-17,-83,11,ar=(83,74),lg=(17,-19),head=(28,0,15),face=137)
   pw=ease4(u) if si==25 else 0
   A(Woman,locw[0]-12*pw,locw[1]-9.5*pw,.2+10*sin(pi*pw)-.26*pw,72+45*pw,5+63*pw,15*pw,ar=((55+50*dw) if si in (15,16) else 25+68*pw,(53+48*dw) if si in (15,16) else 17+98*pw),sp=(7+13*pw,9+9*pw),lg=(30*pw,-24*pw),head=(-6,1,-11),face=18 if not pw else 102)
   A(Baby,X+2.14,.17,0,-3,0,0,ar=(47+51*(si>=21),64+62*(si>=21)),sp=(8,3),head=(-3,0,-9),face=1)
   if si>=22:
    lift=ease(u) if si==22 else 1;swing=ease((u-.25)/.42) if si==24 else 0
    P(back_sign,X+2.71-1.92*swing,-.06,1.48+1.95*lift,-3,(-20+83*swing),-8)
   else:P(back_sign,X+5.25,.14,1.26,-77,5,-14)
   if si==14:view((X+.12,1.4,3.0),(-.4,-1,.2),10.3-.37*e)
   elif si in (15,16):view((X+2.37,1.42,4.16),(.05,-1,.18),15.0)
   elif si==17:view((X+4.4,.42,3.9),(-.17,-1,.28),11.67)
   elif si==18:view((X-3.04,1.1,3.29),(-.2,-1,.1),7.0)
   elif si==20:view((X+4.27,.33,2.4),(-.18,-1,.87),8.86)
   elif si==21:view((X-2.86,1.18,3.72),(-.18,-1,.12),7.45)
   elif si==22:view((X+2.47,.31,3.26),(-.1,-1,.16),8.8+.4*e)
   elif si in (23,24):view((X+1.37,.6,3.22),(-.03,-1,.25),8.6)
   elif si==25:view((X+.7-7.22*pw,-1.3-3.5*pw,4.7),(.16,-1,.48),16.4+2*pw)
   elif si==19:view((X+1.3,1.6,3.15),(.02,-1,.57),16.3)
   else:
    view((pondx+1.2,pondy+.16,1.65),(.37,-1,.76),11.8)
    for j,o in enumerate(bubbles):
     P(o,pondx+.6+sin(j*2.4+u)*1.12,pondy+.9+cos(j+u)*.76,.1+((u+j*.16)%1)**.7*1.66)
  else:
   tx=X+4.2;ty=2.0;nx=X+17;ny=1.62
   if si<34:
    shr=clamp((si-30)+u) if si>=30 else 0;lift=clamp((si-32)+u)*1.0
    lift=ease(lift) if si not in (33,) else 1.
    truckx=tx+8*(1-e) if si==26 else tx;truckz=11.43*lift
    P(Truck,truckx,ty,truckz,0,(-6.5*lift if V2 else 0),0)
    if si in (26,27,28,29,30):
     craw=(si==28);aa=1 if si>=29 else 0
     A(Dad,tx-4.6+(1.7*e if craw else 1.18),ty-3.05,.23 if not craw else .15,-10 if not craw else 40,62-19*e if craw else (3-8*w),0,ar=(87 if craw else 37,75 if craw else 58+68*aa),sp=(14,9),lg=(48 if craw else 0,58 if craw else 2),head=(-27 if craw else 4,0,10),face=102 if si in (28,29) else 16)
     if si in (29,30):
      P(banana,tx-1.84,ty-3.55,4.18+2.75*e if si==29 else 7.01-.62*e,8,25*e,-30)
     A(Vendor,tx+.25,ty+.1,1.38,-17,0,0,ar=(55,65+16*w),face=59)
    else:
     A(Dad,tx-4.28+4.13*ease((lift-.62)/.37),ty-1.3,-1.04*(1-lift),79*(1-lift),47*(1-lift)-3*lift,0,ar=(23+150*lift,26+149*lift),sp=(15+3*lift,16+2*lift),lg=(43*(1-lift),36*(1-lift)),head=(-15+6*e,1,0),face=116 if si==31 else 5)
    if si>=33:
     for j,o in enumerate(showers):
      tt=clamp((u+(j%4)*.14)*.84);xx=tx+(-1 if j%2 else 1)*(2.4+(j*.91%7.4))*tt
      P(o,xx,ty+(j%5-2)*tt*1.6,6.45+truckz+5.3*sin(pi*tt)-5.7*tt,100*j*u,170*tt,52*j)
    if si==26:view((tx+1.7,ty,3.54),(-.16,-1,.13),14.15-.6*e)
    elif si==28:view((tx-2.76,ty-2.94,3.64),(.48,-1,.18),9.45)
    elif si in (27,29):view((tx-1.65,ty-2.4,4.7),(.24,-1,.1),11.2)
    elif si==30:view((tx-2.71,ty-3.05,6.08),(-.26,-1,.13),8.75+1.15*w)
    elif si==31:view((tx,ty-1.25,5.0+2.7*lift),(.36,-1,.16),13.2+6.1*lift)
    elif si==32:view((tx-1.20,ty,6.5+1.8*lift),(-.32,-1,.015),23.1+2.3*lift)
    elif si==33:view((tx,ty,8.83),(.46,-1,.15),25.1)
   else:P(Truck,tx+5.83,ty+8.1,0,0,0,7)
   if si in (32,33,34,35,36):
    for j,o in enumerate(bubbles):P(o,pondx+sin(j*2.54+u*3)*1.45,pondy+cos(j+u)*.8,.16+((u+j*.16)%1)**.7*1.72)
    if si in (34,35,36):
     for j,o in enumerate(showers[:3]):P(o,pondx-2+j*1.67,pondy+.66*(j%2),.39+.085*tw,9,4,j*67)
     A(Woman,pondx-.5+(e*.8 if si==36 else 0),pondy+1.2,-6 if si!=36 else -2.6+3.12*e,0,5+9*w,0,ar=(52+38*w,61+30*w),head=(-6,3,19),face=116)
     view((pondx,pondy,1.08 if si!=36 else 2.09),(.41,-1,.50),12.2 if si==34 else 7.99)
   if si>=37:
    # Baby is absent at the bench only after leaving to buy the next bunch.
    rise=ease((u-.28)/.58) if si==45 else (1 if si>45 else 0)
    A(Dad,nx,ny,-.90*(1-rise),-8+6*rise,0,1.7*w,ar=(33+12*w,76-33*rise),sp=(9,3),lg=(77*(1-rise),84*(1-rise)),head=(-4+19*rise,0,-7),face=5 if si<45 else 16)
    if si<=44:P(banana,nx+1.32,ny-1.92,6.48+.51*w,-12,26,-13)
    if si in (37,38):A(Baby,nx-2.99,.58,1.12,7,0,0,ar=(12,18+w*9),face=1)
    walk=e if si==41 else (1 if si>41 else 0);strike=ease((u-.24)/.32) if si==43 else 0
    if si>=38:A(Woman,nx-4.7+3.42*walk,ny-4.72+2.34*walk,0,27 if si==38 else 155,3*tw,0,ar=(28+82*strike,23+31*strike) if si<=43 else (71-14*w,36+20*w),sp=(6,6),lg=(27*tw if si==41 else 0,-27*tw if si==41 else 0),head=(-4-21*rise,3,17*tw),face=102 if si>=44 else 18)
    if si==40:A(Baby,tx+4.51,ty+5.42,0,-9,0,0,ar=(46,50),face=1);A(Vendor,tx+6.6,ty+5.21,0,-38,0,0,ar=(63+12*w,58),face=59);P(banana,tx+5.75,ty+4.5,3.4-1.4*e)
    if si>=46:A(Son,nx+2.83,ny-2.4,0,16-19*e,0,1.4*w,ar=(7,37+39*e),sp=(6,10),head=(1,3,-16*e),face=99 if si==47 else 23)
    if si==37:view((nx,ny,6.25),(.29,-1,.19),12.4)
    elif si==38:view((nx-4.3,ny-4.2,3.24),(.16,-1,.22),8.89)
    elif si==39:view((nx-2.05,ny+.33,3.62),(-.15,-1,.17),8.96)
    elif si==40:view((tx+5.53,ty+5,2.78),(-.29,-1,.19),8.5)
    elif si==41:view((nx-1.89,ny-1.59,4.57),(-.26,-1,.18),12.1)
    elif si in (42,43):view((nx-1.02,ny-1.26,5.2),(.11,-1,.075),9.65)
    elif si==44:view((nx-1.02,ny-1.14,4.18),(-1.20,-1,.19),12.3)
    elif si==45:view((nx,ny-.7,5.5),(.28,-1,.17),12.05+1.25*rise)
    elif si==46:view((nx,ny-.64,4.89),(.07,-1,.35),14.7)
    elif si==47:view((nx+2.15,ny-2.28,3.86),(.16,-1,.13),7.68)
    elif si==48:view((nx,ny-1.3,4.73),(-.08,-1,.31),14)
  if V2:
   # Deliberate restaging: over-shoulders, actor-led reveal, reaction reverses and low angle before the shadow.
   alt=[.32,-.36,.20,-.23,.14][si%5];eye=(eye[0]+alt,eye[1],eye[2]+(.21 if si%3==0 else -.06));height*=.94 if si%2 else 1.07
   target=(target[0]+(.37*tw if si%3==1 else -.33*e),target[1],target[2]+(.3*w if si%4 else -.17*w))
   if si in (11,12,22,23,28,31,43,46):dutch=(-3 if si%2==0 else 2.6)*w;eye=(eye[0]-.26*w,eye[1],eye[2]-.15*w);height*=(1-.075*w)
 if si==44:
  # Cut away from Dad's legs to the injured woman's face and inward-crossed arms. No retaliation.
  A(Woman,nx-1.59,ny-3.05,0,-12+8*e,-4-7*w,5*tw,ar=(62+21*ease(u/.48),48+25*e),sp=(-29,-36),head=(11+5*w,5,-7),face=102 if u<.3 else 116)
  view((nx-1.68,ny-3.27,3.17),(-.23,-1,.16),7.66+.6*e)
 if V2 and si>=5:
  # Independent acting design: a shield beats the incoming kick, baby handles a top-heavy board,
  # the father braces before the heavy lift and checks the attacker's fist prior to standing.
  def refine(actor,dx=0,dy=0,dz=0,yaw=0,tilt=0,roll=0,da=(0,0),ds=(0,0),dl=(0,0),dh=(0,0,0),em=None):
   pp,yv,it,rr,aa,ss,ll,hh,ee,tt=defaults[actor]
   defaults[actor]=((pp[0]+dx,pp[1]+dy,pp[2]+dz),yv+yaw,it+tilt,rr+roll,tuple(v+q for v,q in zip(aa,da)),tuple(v+q for v,q in zip(ss,ds)),tuple(v+q for v,q in zip(ll,dl)),tuple(v+q for v,q in zip(hh,dh)),em or ee,tt)
  if si in (5,6):refine(Son,dx=-.55*w,yaw=-7,da=(27*w,-13*w),dh=(2,0,13*w));refine(Bro,dx=.58*w,dy=-.5,roll=-2*w,da=(15,-9),dh=(0,0,17*tw))
  if si in (9,10,11,12):
   refine(Bro,dx=-.6+.85*e,dy=-.36,roll=4*tw,da=(18*w,-7*w),ds=(19+11*w,13-4*w),dl=(6*w,-7*w),dh=(-9*w,0,19*tw),em=95 if si==12 and u>.6 else None)
  if si in (16,17):refine(Woman,dy=.23,roll=-8*w,da=(-16*w,20*w),dh=(0,-9*w,8*w));refine(Son,dx=.4*e,dy=.24,da=(19*w,26*w))
  if si in (22,23,24):
   refine(Baby,dx=.36*e,dy=-.3,dz=.18*w,roll=-9*tw,da=(5+21*tw,9-13*tw),dh=(0,13*w,18*tw))
   pp,rr=props[back_sign];props[back_sign]=((pp[0]+.27*e,pp[1]-.21,pp[2]+.22*w),(rr[0]-8*w,rr[1]+12*tw,rr[2]-11*w))
  if si in (29,30,31):refine(Dad,dz=.15*w,da=(25*e,13*w),ds=(9*w,12*w),dh=(-8*w,4*w,11*tw))
  if si in (42,43,44,45,46):refine(Woman,dx=-.40,dy=-.22,tilt=5*w,roll=-8*w,da=(15*w,-9*w),dh=(-4,7*w,12*tw));refine(Dad,dh=(11*w,4*w,16*e))
 for a,vals in defaults.items():pose(a,f,*vals)
 for o,(p,angles) in props.items():objpose(o,f,p,angles)
 if si!=4:door.rotation_euler[2]=0;k(door,'rotation_euler',f)
 cam(f,target,eye,height,dutch)
for shell in Ball.children_recursive:
 if shell.type!='MESH':continue
 for ff,hide in [(1,False),(766,False),(767,True)]:shell.hide_render=hide;shell.keyframe_insert(data_path='hide_render',frame=ff)
# Native two-state muscular Dad on SAME armature. Approved meshes unchanged; no scaling limbs to camera.
for f,strong in [(1,False),(1718,False),(1740,True)]:
 for name,o in DadD.items():
  visible=(name=='R6 | Head' or 'Pal Hair' in name or ('Leg | sculpt' in name) or
           (strong and ('Arm | sculpt' in name or 'Hand | sculpt' in name or 'Torso | sculpt' in name or 'charcoal stringer' in name)) or
           (not strong and ('R6 |' in name and ('Arm' in name or 'Torso' in name))))
  o.hide_render=not visible;k(o,'hide_render',f)
# Assemble F-curves with explicit cut boundaries. Sparse native keys interpolate actual actor and prop geometry for every source frame.
for si,(start,end) in enumerate(zip(cuts,cuts[1:])):
 last=end-1;xx=set([start,last,*range(start,last+1,7),*[round(start+(last-start)*u) for u in (.22,.34,.42,.52,.61,.73,.84)]])
 for g in sorted(xx):animate(si,start,last,g)
# Resolve interactions against evaluated native landmarks, preserving all body geometry/rest scales.
# Dominant hand endpoint; for ordinary R6 hand-as-arm use canonical actual end row, not actor root.
from mathutils import Matrix as MAT
deps=B.context.evaluated_depsgraph_get()
def palm(person,side):
 if person==Dad:
  g=Dad.evaluated_get(B.context.evaluated_depsgraph_get());pb=g.pose.bones[side+' Arm'];return g.matrix_world @ (pb.head.lerp(pb.tail,.94))
 q=next((o for o in person.children_recursive if o.type=='MESH' and o.name.split('.')[0]==person.name.split('.')[0]+' | '+side+' Arm'),None)
 if q is None:return person.matrix_world.translation.copy()
 ev=q.evaluated_get(B.context.evaluated_depsgraph_get());vv=[ev.matrix_world@v.co for v in ev.data.vertices]
 coords=[v.co.z for v in ev.data.vertices];mn,mx=min(coords),max(coords)
 v=[a for a,z in zip(vv,coords) if z<mn+.25*(mx-mn)];return sum(v,V((0,0,0)))/max(1,len(v))
def headfront(person):
 hd=next(o for o in person.children_recursive if o.type=='MESH' and (o.name=='R6 | Head' if person==Dad else o.name==person.name+' | Head'))
 ev=hd.evaluated_get(B.context.evaluated_depsgraph_get());pts=[ev.matrix_world@V(v) for v in ev.bound_box];cen=sum(pts,V((0,0,0)))/len(pts);front=(person.matrix_world.to_quaternion()@V((0,-1,0))).normalized();return cen+front*.72+V((0,0,-.20))
contacts=[]
def clearpath(ob,datap,start,end):
 path=ob.path_from_id(datap)
 owner=ob.id_data if hasattr(ob,'id_data') else ob
 anim=owner.animation_data
 if anim and anim.action:
  for fc in anim.action.fcurves:
   if fc.data_path==path:
    for pt in list(fc.keyframe_points)[::-1]:
     if start<=pt.co.x<=end:fc.keyframe_points.remove(pt)
def robust_grip(n,gg,prop,allow_root,dx=0):
 S.frame_set(gg+1);dg=B.context.evaluated_depsgraph_get();person=Dad;D=Dad.evaluated_get(dg);pb=D.pose.bones[n+' Arm'];bo=pb.bone;R=person.matrix_world
 po=prop.evaluated_get(dg);tgt=po.matrix_world.translation+V((dx, -.015,0))
 tipobj=B.data.objects['R6 | '+n+' Arm'].evaluated_get(dg);verts=[v.co for v in tipobj.data.vertices]
 # End is the +Y extremity in native bone space, irrespective of body world yaw.
 inv=(D.matrix_world@pb.matrix).inverted();rel=[inv@(tipobj.matrix_world@v) for v in verts];mx=max(v.y for v in rel);sel=[v for v in rel if v.y>mx-.22];restgrip=sum(sel,V((0,0,0)))/len(sel)
 base=pb.parent.matrix@pb.parent.bone.matrix_local.inverted()@bo.matrix_local if pb.parent else bo.matrix_local.copy()
 start=R@base.translation;amt=(R@base@restgrip-start).length;Dxy=V((tgt.x-start.x,tgt.y-start.y,0));z=tgt.z-start.z
 if allow_root and Dxy.length>.02 and abs(z)<amt*.99:
  extra=Dxy.length-max(.10,amt*amt-z*z)**.5;pan=Dxy.normalized()*max(-1.5,min(1.5,extra))
  person.location.x+=pan.x;person.location.y+=pan.y;k(person,'location',gg+1);B.context.view_layer.update();R=person.matrix_world.copy()
 localtarget=base.inverted()@(R.inverted()@tgt);Qq=restgrip.normalized().rotation_difference(localtarget.normalized())
 dst=person.pose.bones[n+' Arm'];dst.rotation_quaternion=Qq;k(dst,'rotation_quaternion',gg+1)
for g in [*range(0,78,3),77,*range(106,168,3),167]:
 if g<78:robust_grip('Right',g,B.data.objects['DS.fridge grip'],True)
 else:robust_grip('Left',g,B.data.objects['DS.brush handle'],True,.34)
for prop,g0,g1 in [(help_sign,168,235),(back_sign,1227,1405),(banana,1624,1717)]:clearpath(prop,'location',g0+1,g1+1)
for g in list(range(168,236,3))+[235]+list(range(1227,1406,5))+[1405]+list(range(1624,1718,4))+[1717]:
 S.frame_set(g+1)
 if g<236:
  # First part of shaft stays grasped, and sign can roll as the failing arm gives way.
  o=help_sign;pt=palm(Dad,'Right');q=o.rotation_euler.to_quaternion();o.location=pt-q@V((0,0,.42));k(o,'location',g+1);contacts.append([g,'help',list(pt)])
 elif g<1406:
  o=back_sign;pt=palm(Baby,'Right');q=o.rotation_euler.to_quaternion();o.location=pt-q@V((0,0,.34));k(o,'location',g+1);contacts.append([g,'back',list(pt)])
 else:
  u=clamp((g-1624)/51.);pt=palm(Dad,'Right').lerp(headfront(Dad),ease((u-.21)/.54));banana.location=pt+V((0,-.08,-.26));k(banana,'location',g+1);contacts.append([g,'banana',list(pt)])
Path(OUT/'qa'/('hand-target-'+VER+'.json')).write_text(json.dumps(contacts))
# Actual evaluated per-shot frustum fit on storytelling landmarks. Bounds are used for view
# sizing only; narrative interaction is checked separately on pose/vertices.
all_shapes={z:([z] if z.type=='MESH' else [])+[o for o in z.children_recursive if o.type in ('MESH','FONT')] for z in [*roots,help_sign,back_sign,Ball,Truck,banana,door,fridge]}
Ffull=[(Dad,'all'),(fridge,'all')]
focus={
0:Ffull,1:Ffull,2:[(Dad,'all')],3:[(Dad,'all'),(help_sign,'all')],4:[(Son,'all'),(fridge,'all')],
5:[(Dad,'all'),(Son,'all'),(Bro,'all'),(Baby,'all')],6:[(Dad,'all'),(Son,'all'),(Baby,'all'),(Ball,'all')],7:[(Dad,'upper'),(Ball,'all')],8:[(Dad,'all')],9:[(Bro,'all'),(Baby,'all'),(back_sign,'all')],
10:[(Kicker,'all'),(Ball,'all')],11:[(Bro,'upper'),(Ball,'all')],12:[(Bro,'upper'),(Ball,'all')],13:[(Kicker,'all')],
14:[(Woman,'all'),(Son,'upper')],15:[(Woman,'all'),(Dad,'all')],16:[(Woman,'all'),(Dad,'all')],17:[(Dad,'all')],18:[(Son,'upper')],19:[(Son,'all'),(Woman,'all'),(Dad,'all')],20:[(Dad,'all')],21:[(Son,'upper')],22:[(Baby,'all'),(back_sign,'all')],23:[(Baby,'all'),(back_sign,'all')],24:[(Woman,'all'),(Baby,'all'),(back_sign,'all')],25:[(Woman,'all')],
26:[(Truck,'all')],27:[(Truck,'all')],28:[(Dad,'all'),(Truck,'side')],29:[(Dad,'upper'),(banana,'all')],30:[(Dad,'all')],31:[(Dad,'all')],32:[(Dad,'all'),(Truck,'all')],33:[(Dad,'all'),(Truck,'all')],34:[],35:[],36:[(Woman,'all')],
37:[(Dad,'all'),(banana,'all')],38:[(Woman,'upper')],39:[(Dad,'all')],40:[(Baby,'all'),(Vendor,'all')],41:[(Woman,'all'),(Dad,'all')],42:[(Woman,'all'),(Dad,'all')],43:[(Woman,'all'),(Dad,'upper')],44:[(Woman,'upper')],45:[(Dad,'all'),(Woman,'all')],46:[(Dad,'all'),(Woman,'all')],47:[(Son,'upper')],48:[(Dad,'all'),(Woman,'all')]}
saved=[]
for si,(start,end) in enumerate(zip(cuts,cuts[1:])):
 if not focus[si]:continue
 ks=sorted({start,end-1,*range(start,end,12)})
 for g in ks:
  S.frame_set(g+1);dep=B.context.evaluated_depsgraph_get();old=C.matrix_world.copy();q=old.to_quaternion();ri=q@V((1,0,0));up=q@V((0,1,0));fw=q@V((0,0,-1));bounds=[]
  for obj,how in focus[si]:
   if obj.location.z < -22 or (obj==Ball and si==12 and g>=766):continue
   pts=[]
   for o in all_shapes[obj]:
    eo=o.evaluated_get(dep)
    if eo.hide_render or (how=='upper' and ('Leg' in o.name or 'leg' in o.name)):continue
    if obj==Dad and how=='upper' and o.parent_bone in ('Right Leg','Left Leg'):continue
    pts.extend(eo.matrix_world@V(v) for v in eo.bound_box)
   if not pts:continue
   if how=='upper':
    top=max(v.z for v in pts);bottom=min(v.z for v in pts);cutz=top-(top-bottom)*.79;pts=[p for p in pts if p.z>=cutz]
   if how=='side':
    x=min(v.x for v in pts)+1.3;pts=[p for p in pts if p.x<x+.9]
   bounds.extend(pts)
  if not bounds:continue
  rx=[p.dot(ri) for p in bounds];uy=[p.dot(up) for p in bounds];zz=[p.dot(fw) for p in bounds];xmid=(min(rx)+max(rx))/2;ymid=(min(uy)+max(uy))/2;zmid=(min(zz)+max(zz))/2
  # Offset toward lower body by 2 percent when framing the father's gestures; maintain ample margins.
  d=max(max(abs(x-xmid)*2/(.5625*.83),abs(y-ymid)*2/.84)*38/36 + zmid-z for x,y,z in zip(rx,uy,zz))
  if len(focus[si])==1 and focus[si][0][1]=='upper':d=max(d,6.25)
  if si in (25,):d=max(d,14.9)
  saved.append((g+1,ri*xmid+up*ymid+fw*(zmid-max(4,d)*1.035),q))
camact=C.animation_data.action
frameset={f for f,_,_ in saved}
# Replace obsolete prefit keys only for shots with fit; keep native plate cameras (pond inserts).
for fc in camact.fcurves:
 for p in list(fc.keyframe_points)[::-1]:
  fr=int(p.co.x)-1;ind=bisect.bisect_right(cuts,fr)-1
  if 0<=ind<49 and focus[ind]:fc.keyframe_points.remove(p)
for ff,pos,q in saved:
 C.location=pos;C.rotation_euler=q.to_euler();C.keyframe_insert(data_path='location',frame=ff);C.keyframe_insert(data_path='rotation_euler',frame=ff)
for action in B.data.actions:
 for fc in action.fcurves:
  for pt in fc.keyframe_points:
   if ('default_value' in fc.data_path or 'hide_render' in fc.data_path or (int(pt.co[0]) in cuts[1:])):pt.interpolation='CONSTANT'
   else:pt.interpolation='LINEAR'
for n,start in enumerate(cuts[:-1]):
 m=S.timeline_markers.new(f'{VER} K{n+1:02d}',frame=start+1)
S.frame_set(1);S.render.threads_mode='FIXED';S.render.threads=min(2,int(os.getenv('DAD_THREADS','2')))
B.context.view_layer.update()
# Stable native cel lighting: physically traced hard contact shadows from one sun +
# honest view-normal ambient tint. This avoids sampling stochastic area lights without OIDN.
for o in list(S.objects):
 if o.type=='LIGHT' and o.data.type!='SUN':B.data.objects.remove(o,do_unlink=True)
su.data.energy=1.45;su.data.angle=.004
for ff,dv in [(1,(.5,.45,-1.0)),(2654,(.5,.45,-1)),(2655,(-.48,-.69,-.94))]:
 su.rotation_euler=V(dv).to_track_quat('-Z','Y').to_euler();su.keyframe_insert(data_path='rotation_euler',frame=ff)
for fc in su.animation_data.action.fcurves:
 for key in fc.keyframe_points:key.interpolation='CONSTANT'
S.world.node_tree.nodes['Background'].inputs['Color'].default_value=col('76C3EC')
lpt=S.world.node_tree.nodes.new('ShaderNodeLightPath');S.world.node_tree.links.new(lpt.outputs['Is Camera Ray'],S.world.node_tree.nodes['Background'].inputs['Strength'])
S.cycles.max_bounces=1;S.cycles.diffuse_bounces=0;S.cycles.glossy_bounces=0;S.cycles.use_denoising=False
for m in list(B.data.materials):
 if m.users==0:continue
 if not m.use_nodes:
  mc=m.diffuse_color[:];m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mc
 nt=m.node_tree;bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None);outmat=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
 if not bs or not outmat:continue
 if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
 color=bs.inputs['Base Color'];source=color.links[0].from_socket if color.is_linked else None
 amb=nt.nodes.new('ShaderNodeEmission');dif=nt.nodes.new('ShaderNodeBsdfDiffuse');add=nt.nodes.new('ShaderNodeAddShader')
 for slot in (amb.inputs['Color'],dif.inputs['Color']):
  if source:nt.links.new(source,slot)
  else:slot.default_value=color.default_value
 geom=nt.nodes.new('ShaderNodeNewGeometry');dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';nt.links.new(geom.outputs['Normal'],dot.inputs[0]);dot.inputs[1].default_value=(-.28,-.66,.71);bias=nt.nodes.new('ShaderNodeMath');bias.operation='MULTIPLY_ADD';bias.inputs[1].default_value=.21;bias.inputs[2].default_value=.72;nt.links.new(dot.outputs['Value'],bias.inputs[0]);nt.links.new(bias.outputs[0],amb.inputs[1]);nt.links.new(dif.outputs[0],add.inputs[0]);nt.links.new(amb.outputs[0],add.inputs[1]);nt.links.new(add.outputs[0],outmat.inputs[0])
B.ops.file.pack_all()
out=OUT/'out'/('DAD_STRENGTH_'+VER+'.blend')
B.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('DONE MASTER',out, len(S.objects),len(cuts)-1,S.frame_end,flush=True)
