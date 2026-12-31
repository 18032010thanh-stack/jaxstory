"""Actual independently investigated mesh interference at breakfast. No rendering."""
import bpy as b, pathlib, math
from mathutils import Vector
s=b.context.scene;j=pathlib.Path.cwd()/'job';D=51.0
# Create a distinct yellow kitchen in this same travel-contiguous family home rather than sharing stair props.
def mat(n,c):
 m=b.data.materials.new(n);m.use_nodes=True
 rgb=[int(c[i:i+2],16)/255 for i in (0,2,4)];v=tuple((u/12.92 if u<.04045 else ((u+.055)/1.055)**2.4) for u in rgb)+(1,)
 m.diffuse_color=v;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=v;return m
yellow=mat('kitchen butter yellow','f3ce58');cream=mat('warm enamel','fff1cf');enamel=mat('fridge gloss','e3e4d8');chrome=mat('charcoal steel','394047');tan=mat('floor honey','d4a570'); blue=mat('ocean book','169ab1');green=mat('apple book','a5b741');red=mat('tomato book','d34c3a');wood=mat('book ledge','a36531')
def box(n,p,sizes,m,bevel=.035):
 x,y,z=[u*.5 for u in sizes];me=b.data.meshes.new(n+' mesh');me.from_pydata([(a*x,c*y,d*z) for a in (-1,1) for c in (-1,1) for d in (-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.update();o=b.data.objects.new(n,me);s.collection.objects.link(o);o.location=p;me.materials.append(m)
 if bevel:mod=o.modifiers.new('finished profile','BEVEL');mod.width=bevel;mod.segments=3
 return o
def disk(n,p,rr,th,m):
 b.ops.mesh.primitive_cylinder_add(vertices=40,radius=rr,depth=th,location=p,rotation=(math.pi/2,0,0));o=b.context.object;o.name=n;o.data.materials.append(m);return o
o=s.objects
for f in range(71,103):
 s.frame_set(f)
 for nn in ['Mom','Grandpa','Redhead','S05 story camera']:
  who=o[nn];who.location.x+=D;who.keyframe_insert('location',frame=f)
# Kitchen chair contact geometry stays intact. Move tabletop in front of outstretched knees.
for who in list(o):
 n=who.name
 if n in ['family breakfast bowl 0','family breakfast bowl 2','soup surface 0','soup surface 2']:
  b.data.objects.remove(who,do_unlink=True);continue
 if n.startswith(('Seat cushion','chair frame ','leg ','honey dining tabletop','table apron foot','family breakfast bowl','soup surface')):
  who.location.x+=D
  if n.startswith(('honey dining tabletop','table apron foot')):who.location.y-=1.88
  elif n.startswith(('family breakfast bowl','soup surface')):who.location.y-=1.44
# Scene recheck: family shot shows one bowl before the elder son, top and blue lower cupboards, real hood and a book shelf.
cx=62.9+D
box('kitchen wood floor',(cx,0,-.12),(23,26,.24),tan);box('kitchen yellow rear wall',(cx,7.9,5.6),(24,.3,11.2),yellow)
box('kitchen cream crown',(cx,7.7,10.95),(24,.25,.24),cream);box('kitchen stove bank',(cx,6.58,1.72),(10.8,1.55,3.44),blue,.08);box('kitchen stove top',(cx,6.55,3.49),(10.95,1.80,.16),cream)
box('kitchen stove apron',(cx,5.65,2.96),(3.25,.10,.69),chrome);box('kitchen extractor stem',(cx-.90,7.38,9.53),(1.85,.70,3.4),cream,.04);box('kitchen extractor hood',(cx-.90,7.12,7.75),(3.6,1.42,.73),cream,.06)
for x in (cx-1.05,cx,cx+1.05):disk('stove dial',(x,5.55,3),.09,.11,cream)
box('fridge shell',(cx+6.25,6.73,3.55),(3.33,2.04,7.1),enamel,.13);box('large fridge handle',(cx+5.18,5.62,3.47),(.11,.21,1.40),chrome);box('decor book ledge',(cx+2.40,7.45,6.15),(2.9,.53,.19),wood)
for t,m in enumerate([blue,green,yellow,red]):box('recipe book '+str(t),(cx+1.40+.62*t,7.43,6.75),(.48,.38,1.04-(t%2)*.16),m,.025)
disk('clock red rim',(cx-5.85,7.62,6.70),1.14,.14,red);disk('clock face',(cx-5.85,7.52,6.70),1.02,.06,cream)
for i in range(12):
 a=i*math.pi/6;q=box('clock time marker',(cx-5.85+.82*math.sin(a),7.47,6.70+.82*math.cos(a)),(.08,.05,.18),chrome,.02);q.rotation_euler.y=a
q=box('clock minute hand',(cx-5.67,7.42,6.88),(.06,.04,.62),chrome,.01);q.rotation_euler.y=.78
q=box('clock hour hand',(cx-6.02,7.42,6.79),(.05,.04,.43),chrome,.01);q.rotation_euler.y=-1.08
ls=b.data.lights.new('warm kitchen softbox','AREA');ls.energy=1600;ls.size=8;ob=b.data.objects.new('warm kitchen softbox',ls);s.collection.objects.link(ob);ob.location=(cx-3,-5,9);ob.rotation_euler=(Vector((cx,1,3))-ob.location).to_track_quat('-Z','Y').to_euler()
# The closet outside the source-motivated landing shot keeps the stair subject framed against the same art wall.
box('stairs extended mint return',(69.7,7.85,4.25),(3.75,.32,8.5),b.data.materials['mint'])
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(j/'native.blend'),compress=True)
