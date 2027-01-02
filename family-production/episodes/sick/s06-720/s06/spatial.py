"""Editable, original 3D blocking/constructed scene kit for SICK; no existing maps and no rendering."""
import bpy as b, math, json, pathlib, random
from mathutils import Vector
from math import sin,cos,pi
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.name='SICK · native spatial sets'
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=100; S.render.fps=30
S.view_settings.view_transform='Standard';S.render.engine='CYCLES';S.cycles.samples=16;S.frame_start=1;S.frame_end=1207
P=pathlib.Path.cwd()
M={}
def mat(key,hex):
 m=b.data.materials.new(key);m.use_nodes=True
 rgb=[int(hex[i:i+2],16)/255 for i in (0,2,4)]
 convert=lambda u:((u+.055)/1.055)**2.4 if u>.04045 else u/12.92
 c=tuple(map(convert,rgb))+(1,);m.diffuse_color=c;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=.78;M[key]=m;return m
for s in 'sky:88c9de mint:b9d3a3 cream:fff2d7 bay:257481 cedar:bd7743 oak:e7b782 cherry:b93f3d ochre:e9a644 ink:28344a white:fffaf0 floor:ac6f46 walnut:82523b blush:e79a8d lightpink:f1b8ae aqua:4db6af yellow:f6be43 lime:88b453 coral:d95b49 violet:9571c9 redwood:b25c45 plum:854a85 teal:60aaa5 blue:578bb7 beige:d9c69f porcelain:dcebf0 green:8da85f stone:a6afad dark:f0dfb8 deepblue:687c9e'.split():
 k,v=s.split(':');mat(k,v)
current=None
def group(n):
 global current
 current=b.data.collections.new(n);S.collection.children.link(current)
def adopt(o,n,c):
 o.name=n
 for col in list(o.users_collection):col.objects.unlink(o)
 current.objects.link(o)
 if c:o.data.materials.append(M[c])
 return o
def empty(n,loc):
 o=b.data.objects.new(n,None);current.objects.link(o);o.location=loc;o.empty_display_type='PLAIN_AXES';o.empty_display_size=.35;return o
def box(n,p,sz,c,r=.03):
 b.ops.mesh.primitive_cube_add(size=1,location=p);o=adopt(b.context.object,n,c)
 for v in o.data.vertices:
  for i in range(3):v.co[i]*=sz[i]
 if r:
  m=o.modifiers.new('soft edge cut','BEVEL');m.width=min(r,min(sz)*.4);m.segments=3
  o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
 return o
def cylinder(n,p,r,d,c,axis='Z',verts=32):
 b.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=d,location=p);o=adopt(b.context.object,n,c)
 if axis=='Y':o.rotation_euler.x=pi/2
 if axis=='X':o.rotation_euler.y=pi/2
 m=o.modifiers.new('edge glint','BEVEL');m.width=min(r*.06,d*.13);m.segments=3;o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
 return o
def sphere(n,p,scale,c):
 b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=p);o=adopt(b.context.object,n,c)
 for v in o.data.vertices:
  for i in range(3):v.co[i]*=scale[i]
 for k in o.data.polygons:k.use_smooth=True
 return o
def label(n,body,p,size,c):
 curve=b.data.curves.new(n+' curves','FONT');curve.body=body;curve.size=size;curve.extrude=.012;curve.align_x='CENTER';curve.align_y='CENTER'
 o=b.data.objects.new(n,curve);current.objects.link(o);o.location=p;o.rotation_euler.x=pi/2;curve.materials.append(M[c]);return o
def parent_local(child,pa,offset):
 child.parent=pa;child.location=offset
def floor(x,y,w,d):
 box('room subfloor',(x,y,-.15),(w,d,.3),'floor',0)
 rng=random.Random(315);i=0
 for k in range(round(d/.9)):
  Y=y-d/2+(k+.5)*.9;X=x-w/2
  while X<x+w/2-.01:
   length=min(rng.uniform(2.6,5.),x+w/2-X)
   box('floorboard '+str(i),(X+length/2,Y,-.015),(max(.01,length-.023),.882,.055),['cedar','floor','redwood','oak'][rng.randrange(4)],0);X+=length;i+=1
def paintings(x,y,z,variant=0):
 box('picture oak',(x,y,z),(1.8,.12,1.47),'oak',.045);box('mat',(x,y-.07,z),(1.6,.035,1.27),'cream',0);box('art horizon',(x,y-.10,z-.11),(1.39,.025,.48),'aqua' if variant else 'blush',0);box('art hill',(x,y-.12,z-.26),(1.39,.025,.27),'blue' if variant else 'lime',0)
def window(x,y,z,w=3.5,h=3.3):
 box('window recess',(x,y,z),(w,.2,h),'bay',0);box('cool daylight glass',(x,y-.12,z),(w-.22,.05,h-.22),'sky',0)
 for dx,dz,sx,sz in [(-w/2,0,.14,h),(w/2,0,.14,h),(0,h/2,w,.14),(0,-h/2,w+.4,.20),(0,0,.11,h),(0,0,w,.08)]:
  box('sash',(x+dx,y-.19,z+dz),(sx,.13,sz),'cream',.014)
 for side in (-1,1):
  for k in range(3):
   box('curtain fold',(x+side*(w/2+.11*k),y-.24-(k%2)*.05,z-.12),(.20,.13,h+.7),'coral' if k%2==0 else 'redwood',.06)
 box('curtain rod',(x,y-.21,z+h/2+.25),(w+1.1,.14,.13),'oak',.05)
def clock(x,y,z):
 cylinder('clock enamel rim',(x,y,z),.88,.19,'cherry','Y');cylinder('clock ivory dial',(x,y-.13,z),.77,.12,'cream','Y')
 for j in range(12):
  t=2*pi*j/12;o=box('clock tick',(x+.63*sin(t),y-.205,z+.63*cos(t)),(.054,.025,.125),'ink',.008);o.rotation_euler.y=t
 box('clock nine hand',(x-.21,y-.23,z),(.43,.06,.09),'ink');box('clock minute hand',(x,y-.24,z+.25),(.08,.06,.51),'ink');cylinder('pin',(x,y-.264,z),.08,.05,'ochre','Y')
def slab_panel(n,x,y,w,h,c):
 box(n,(x,y,h/2),(w,.35,h),c,.02);box(n+' skirting',(x,y-.2,.26),(w,.15,.52),'cream',.025);box(n+' crown',(x,y-.18,h-.16),(w,.16,.28),'cream',.027)
def lamp(n,p,energy,size,target):
 l=b.data.lights.new(n,'AREA');l.energy=energy;l.shape='DISK';l.size=size;o=b.data.objects.new(n,l);current.objects.link(o);o.location=p;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def blanket_stack(prefix,base,colors,w,d,h):
 E=empty(prefix+' ANCHOR',base);E['semantic_id']=prefix
 for i,c in enumerate(colors):
  z=(i+.5)*h;o=box(prefix+' folded %02d'%i,(0,0,0),(w-.03*(i%3),d-.04*(i%4),h),c,.28);parent_local(o,E,((i%3-1)*.055,(i%2-.5)*.06,z));o.rotation_euler.z=(i%4-1.5)*.009
  st=box(prefix+' stitched stripe %02d'%i,(0,0,0),(.20,d+.006,h*.85),'cream',.051);parent_local(st,o,(-w*.32,0,0))
 return E
def bed():
 for side in (-1,1):
  for yn in (-2.8,3.5):
   box('bed solid post',(side*2.6,yn,1.0),(.43,.43,2),'oak',.1);cylinder('post cap',(side*2.6,yn,2.04),.25,.15,'cedar')
 box('bed rails',(0,.35,.85),(5.3,6.7,.5),'cedar',.12);box('mattress',(0,.35,1.23),(5.15,6.6,.52),'cream',.18);box('apricot duvet',(0,-.25,1.56),(5.12,5.3,.32),'blush',.14)
 for x in (-1.85,1.85):box('duvet welt',(x,-.25,1.731),(.08,5.12,.025),'cream',.012)
 box('headboard base',(0,3.55,2.25),(5.42,.42,2.92),'cedar',.095)
 for j in range(5):box('cushion headboard',(j-2,3.27,2.52),(.96,.29,2.25),'coral',.12)
 o=box('Mom pillow',(0,2.74,1.77),(3.0,1.45,.47),'cream',.21);o.rotation_euler.x=-.14
def movevis(o,f,hide):
 o.hide_render=hide;o.keyframe_insert('hide_render',frame=f)
group('04 • green living room')
floor(31,0,19,16);box('green living left return',(24.46,7.8,3.85),(5.92,.34,7.70),'mint');box('green living right return',(37.54,7.8,3.85),(5.92,.34,7.70),'mint');box('green living sill',(31,7.8,1.54),(7.17,.34,3.08),'mint');box('living high header',(31,7.8,7.04),(7.17,.34,1.32),'mint');window(31,7.45,4.73,7.16,3.30)
box('couch bottom',(31,2.0,.93),(8.0,3.45,1.3),'coral',.36);box('couch back',(31,3.3,2.25),(8.05,.74,2.75),'coral',.25)
for x in (-3.77,3.77):box('sofa arm',(31+x,1.95,1.79),(.72,3.4,1.6),'coral',.28)
for x in (-2.25,0,2.25):box('sofa seat',(31+x,1.85,1.68),(2.17,2.26,.40),'blush',.16)
blanket_stack('Dad couch stack',(31,-.14,1.71),['sky','yellow','purple' if 'purple' in M else 'violet','blush','blue','lime','coral','yellow','aqua'],5.5,2.1,.27)
e=empty('Dad sign hand anchor',(29.3,1.01,2.6));e['semantic_id']='prop.sign.cough';p=box('cough sign wood stick',(0,0,0),(.14,.13,3),'walnut',.025);parent_local(p,e,(0,0,1.55))
p=box('sign oak frame',(0,0,0),(3.6,.15,1.45),'cedar',.055);parent_local(p,e,(0,0,3.2))
p=box('sign ivory board',(0,0,0),(3.39,.11,1.24),'cream',.035);parent_local(p,e,(0,-.10,3.2))
p=label('sign message','COUGH!',(0,0,0),.75,'cherry');parent_local(p,e,(0,-.18,3.2))
paintings(25.6,7.49,4.35);paintings(36.8,7.49,4.1,1)
lamp('living key',(25,-5,7),1100,6,(31,1,2))
# A physically open sash instead of painting people onto a wall. Distant native house and garden close the actual view.
for obj in list(S.objects):
 if obj.name.startswith(('window recess','cool daylight glass')):b.data.objects.remove(obj,do_unlink=True)
box('window porch', (31,9.6,.08),(13,5.4,.16),'stone')
box('garden wall',(31,15.,3.8),(20,.4,7.6),'sky');box('garden fence',(31,13.2,1.33),(15,.36,2.66),'lightpink');box('street greenery',(31,14.4,.77),(18,1.6,1.5),'green')
for ix in [23.6,27.7,33.8,38.4]:
 box('yard tree stem',(ix,14.2,2.7),(.42,.38,4.6),'cedar');sphere('tree spreading canopy',(ix,14.1,5.05),(1.7,.78,1.38),'lime')
lamp('garden daylight',(28,6.0,9),1100,7,(31,10,3))
world=b.data.worlds.new('soft daylight environment');S.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.50,.58,.69,1);world.node_tree.nodes['Background'].inputs[1].default_value=.5
S['producer']='A1';S['stage']='private editable spatial kit; actor staging/camera/physics/witness NOT approved';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(P/'S06-spatial-base.blend'),compress=True)
