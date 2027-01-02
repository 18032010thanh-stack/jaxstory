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
group('01 • sickroom structure')
floor(0,0,19,16);slab_panel('blue wall north',0,7.8,19,7.7,'sky')
for x in (-9.5,9.5):box('bedroom side wall',(x,0,3.85),(.30,15.6,7.7),'sky',0)
clock(0,7.4,5.90);window(-5.8,7.45,4.60);window(5.8,7.45,4.60)
bed();box('bound rug linen',(0,-.8,.08),(8.9,9.5,.05),'ochre',.03);box('rug center',(0,-.8,.112),(8.61,9.2,.035),'beige',.02)
lamp('bounced daylight',(-4,-5,8),1100,6,(0,2,2));lamp('bedside fill',(5,1,6),650,4,(0,1,1.5))
group('06 • street frontage and neighboring house')
floor(-31,-4,18,10);box('grass verge',(-31,1,-.085),(34,15,.20),'green',0);box('pavement',(-31,-6.8,.01),(35,2.75,.23),'stone',.05);box('street asphalt',(-31,-10.33,-.04),(36,4.55,.18),'ink',.01)
box('front path',(-31,-.2,.07),(3.2,11.0,.19),'stone',.03);box('frontage pink',(-31,6,3.4),(17,6.2,6.8),'lightpink',.07);box('main cream fascia',(-31,2.73,6.6),(17.9,1.1,.4),'cream',.10)
for side in (-1,1):
 box('porch pillar',(-31+6.2*side,2.2,3.2),(.55,.59,6.3),'cream',.047);window(-31+4.1*side,2.79,3.3,3.3,3.2)
 for n in range(4):sphere('flower bed',(-31+side*(2.2+.83*n),2.28,.37),(.5,.5,.52),'lime')
box('front door',(-31,2.72,2.68),(3,.25,5.36),'bay',.05)
for side in (-1,1):
 roof=box('house sloping roof',(-31,6+side*1.76,7.27),(18.2,3.94,.46),'deepblue',.07);roof.rotation_euler.x=math.radians(-side*20)
lamp('exterior daylight',(-35,-5,11),1800,7,(-31,4,2.5))
world=b.data.worlds.new('soft daylight environment');S.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.50,.58,.69,1);world.node_tree.nodes['Background'].inputs[1].default_value=.5
S['producer']='A1';S['stage']='private editable spatial kit; actor staging/camera/physics/witness NOT approved';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(P/'S01-spatial-base.blend'),compress=True)
print('S01 original native set geometry prepared only; no render')
