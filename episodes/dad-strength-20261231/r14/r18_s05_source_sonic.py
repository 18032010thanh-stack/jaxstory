import bpy as B, math,json,os
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];C=s.camera;gr=B.data.objects['DS.fridge grip'];brush=B.data.objects['DS.brush handle'];L=B.data.objects['R14.weak sculpt Left Hand'];R=B.data.objects['R14.weak sculpt Right Hand'];sg=B.data.objects['DS.help sign'];pb=D.pose.bones
cm={}
for o in (L,R,brush,gr):cm[o.name]=sum((v.co for v in o.data.vertices),V((0,0,0)))/len(o.data.vertices)
def centre(o):return o.matrix_world@cm[o.name]
def update():B.context.view_layer.update()
def rotate(b,world_axis,a):
 if abs(a)<1e-6:return
 axis=D.matrix_world.to_quaternion().inverted()@V(world_axis);p=b.head.copy();b.matrix=Matrix.Translation(p)@Matrix.Rotation(a,4,axis)@Matrix.Translation(-p)@b.matrix;update()
def aim(b,o,t):
 inv=D.matrix_world.inverted();p=b.head.copy();a=inv@centre(o)-p;d=inv@V(t)-p
 if a.length>.0001 and d.length>.0001:b.matrix=Matrix.Translation(p)@a.rotation_difference(d).to_matrix().to_4x4()@Matrix.Translation(-p)@b.matrix;update()
def direction(b,w):
 a=b.tail-b.head;d=D.matrix_world.to_quaternion().inverted()@V(w)
 if a.length>.001 and d.length>.001:
  p=b.head.copy();b.matrix=Matrix.Translation(p)@a.rotation_difference(d).to_matrix().to_4x4()@Matrix.Translation(-p)@b.matrix;update()
def shoulder(n):return D.matrix_world@pb[n+' Arm'].head
legs=[B.data.objects['R14.weak slim Left leg display'],B.data.objects['R14.weak slim Right leg display']]
def physical_parts(allbody=False):return [o for o in D.children_recursive if o.type=='MESH' and not o.hide_render] if allbody else legs
def floor(allbody=False):
 z=10000
 for o in physical_parts(allbody):
  m=o.matrix_world;z=min(z,min((m@v.co).z for v in o.data.vertices))
 D.location.z+=.025-z;update();return z
def smooth(u):u=min(1,max(0,u));return u*u*(3-2*u)
def start(f,loc,yaw,rootpitch=0,torlean=0,headlean=0):
 s.frame_set(f+1);D.location=loc;D.rotation_euler=(rootpitch,0,yaw)
 for n in ('Root','Torso','Head','Left Arm','Right Arm','Left Hand','Right Hand','Left Leg','Right Leg'):
  pb[n].rotation_quaternion=(1,0,0,0)
 update();fw=D.matrix_world.to_quaternion()@V((0,-1,0));flat=V((fw.x,fw.y,0)).normalized();axis=V((0,0,1)).cross(flat).normalized()
 if torlean:rotate(pb['Torso'],axis,torlean)
 if headlean:rotate(pb['Head'],axis,headlean)
 return flat,axis
def key():
 D.keyframe_insert('location',frame=s.frame_current);D.keyframe_insert('rotation_euler',frame=s.frame_current)
 for n in ('Root','Torso','Head','Left Arm','Right Arm','Left Hand','Right Hand','Left Leg','Right Leg'):
  pb[n].keyframe_insert('rotation_quaternion',frame=s.frame_current)
def exact(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];f=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return a,f
def surface(a,b):
 v,_=exact(a);q,f=exact(b);tree=BVHTree.FromPolygons(q,f);return min(tree.find_nearest(p)[3] for p in v)
# S03 source g537..860, native scene1/2 frozen raw. Five source views: shield / kicks / bounce / eat / goal safe.
Son=B.data.objects['Son'];Bro=B.data.objects['Brother'];Y=B.data.objects['Baby'];K=B.data.objects['Student Blond'];Vendor=B.data.objects['Student White'];ball=B.data.objects['DS.soccer ball'];sg=B.data.objects['DS.back sign'];pole=B.data.objects['DS.back sign pole'];tor=B.data.objects['R14.weak sculpt Torso'];ids=[1,5,8,14,16,17,18,20,23,25,39,44,47,52,59,88,98,99,102,121,133,137,116,95]
def expr(name,i,f):
 m=B.data.materials['DS.Native Misc '+name];v=next(n for n in m.node_tree.nodes if n.type=='MAPPING').inputs['Location'];j=ids.index(i);v.default_value=(j%6/6,(3-j//6)/4,0);v.keyframe_insert('default_value',frame=f+1)
def move(o,p,yaw,f):o.location=p;o.rotation_euler=(0,0,yaw);o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1);update()
def geo(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];fs=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return a,fs
def mesh(o):return geo(o)[0]
def cent(o):v=mesh(o);return sum(v,V())/len(v)
def tree(o):v,f=geo(o);return BVHTree.FromPolygons(v,f)
def ep(root,n):return next(o for o in root.children if o.type=='EMPTY' and (root.name+' '+n)==o.name.split('.')[0])
def palm(root,n):
 o=ep(root,n+' Arm');h=B.data.objects[root.name+' | '+n+' Arm'];a=mesh(h);p=o.matrix_world.translation;q=sorted(a,key=lambda v:(v-p).length,reverse=True)[:max(1,len(a)//3)];return sum(q,V())/len(q)
def aimcast(root,n,t):
 o=ep(root,n+' Arm');p=o.matrix_world.translation.copy();a=palm(root,n)-p;b=V(t)-p
 if a.length>.01 and b.length>.01:o.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
def leg(root,n,x):
 o=ep(root,n+' Leg');o.rotation_quaternion=Euler((math.radians(x),0,0),'XYZ').to_quaternion();o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
def ground_cast(root,f):
 z=min(v.z for n in ['Left','Right'] for v in mesh(B.data.objects[root.name+' | '+n+' Leg']));root.location.z+=.06-z;root.keyframe_insert('location',frame=f+1);update()
def arms_out(root,amount=1):
 fw=root.matrix_world.to_quaternion()@V((0,-1,0));r=root.matrix_world.to_quaternion()@V((1,0,0))
 for n,sgn in [('Left',-1),('Right',1)]:
  p=ep(root,n+' Arm').matrix_world.translation;aimcast(root,n,p+r*(sgn*1.78*amount)+fw*.35+V((0,0,.02)))
def arm_low(root):
 for n in ['Left','Right']:
  p=ep(root,n+' Arm').matrix_world.translation;aimcast(root,n,p+V((0,0,-1.9)))

# S05 SOURCE g1227..1481, 255/60. Source Baby takes real same sign, vocal rings (NOT sign attack),
# Karen flies over gate and actually disappears under existing blue pond water.
M=B.data.objects['Mom'];Tor=B.data.objects['R14.weak sculpt Torso'];Yarm=B.data.objects['Baby | Right Arm'];Yhead=B.data.objects['Baby | Head'];Ytor=B.data.objects['Baby | Torso']
s.frame_set(1227);update();dpos=D.location.copy();drot=D.rotation_euler.copy();drig={b.name:(b.rotation_quaternion.copy(),b.location.copy())for b in pb};spos=sg.location.copy();srot=sg.rotation_euler.copy();sq=srot.to_quaternion();yroot0=Y.location.copy()
def co(a,b):av,af=geo(a);bv,bf=geo(b);return len(BVHTree.FromPolygons(av,af).overlap(BVHTree.FromPolygons(bv,bf)))
def remove_keys(o,paths,lo,hi):
 if not o.animation_data or not o.animation_data.action:return
 for fc in o.animation_data.action.fcurves:
  if any(fc.data_path==p or fc.data_path.startswith(p)for p in paths):
   for q in list(fc.keyframe_points)[::-1]:
    if lo+1<=q.co.x<=hi+1:fc.keyframe_points.remove(q)
# Link original accepted S04 weak Dad pose, no reset to old R13 arbitrary location.
remove_keys(D,('location','rotation_euler','pose.bones['),1227,1481)
for g in (1227,1255,1481):
 s.frame_set(g+1);D.location=dpos;D.rotation_euler=drot
 for n,(q,v) in drig.items():pb[n].rotation_quaternion=q;pb[n].location=v;pb[n].keyframe_insert('location',frame=g+1)
 key()
for n,v in [('Torso',.45),('Left Arm',.15),('Right Arm',.15)]:
 k=B.data.objects['R14.weak sculpt '+n].data.shape_keys.key_blocks['R15 S02 source visible sculpt']
 for g,x in [(1227,v),(1481,v),(1482,0)]:k.value=x;k.keyframe_insert('value',frame=g+1)
# Same accepted textured source landscape and source local skin/wardrobe. Source Baby shirt exact white words on near-black.
hsv=B.data.materials['R14 source-compatible tiled original grass'].node_tree.nodes['Hue/Saturation/Value']
for n,v,old in [('Hue',.545,.5),('Saturation',1.05,1.28),('Value',.53,.78)]:
 i=hsv.inputs[n]
 for g,x in [(1227,v),(1481,v),(1482,old)]:i.default_value=x;i.keyframe_insert('default_value',frame=g+1)
i=B.data.materials['DS.walkway'].node_tree.nodes['Principled BSDF'].inputs['Base Color']
for g,x in [(1227,(.43,.43,.40,1)),(1481,(.43,.43,.40,1)),(1482,(.66,.60,.48,1))]:i.default_value=x;i.keyframe_insert('default_value',frame=g+1)
def mat(n,c,rough=.86,spec=.035):
 m=B.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=rough;q.inputs['Specular IOR Level'].default_value=spec;return m
black=mat('R18 source Baby near-black shirt',(.00018,.00018,.00022),.97,.005);white=mat('R18 source Baby white printed words',(.78,.79,.77),.92,.01)
for z in Ytor.material_slots:z.link='OBJECT';z.material=black
old=B.data.objects.get('R14.BABY')
if old:
 for g,v in [(1226,False),(1227,True),(1481,True),(1482,False)]:old.hide_render=v;old.keyframe_insert('hide_render',frame=g+1)
lo=min(v.co.y for v in Ytor.data.vertices);txt=B.data.curves.new('R18 source MY DAD IS GORILLA','FONT');txt.body='MY DAD IS\nGORILLA';txt.align_x='CENTER';txt.align_y='CENTER';txt.size=.158;txt.space_line=.88;txt.extrude=.0008;font=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
if font.exists():ff=B.data.fonts.load(str(font));ff.pack();txt.font=ff
o=B.data.objects.new(txt.name,txt);s.collection.objects.link(o);o.parent=Ytor;o.location=(0,lo-.023,.08);o.rotation_euler=(math.pi/2,0,0);o.scale.x=1.01;txt.materials.append(white)
# Source pale lower shorts and small dark shoe markings, original Baby geometry retained.
shoe=mat('R18 source Baby white lower and dark shoe marks',(.67,.73,.76));nt=shoe.node_tree;b=nt.nodes['Principled BSDF'];tc=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sep.inputs[0]);no=nt.nodes.new('ShaderNodeTexVoronoi');no.distance='EUCLIDEAN';no.inputs['Scale'].default_value=8.5;nt.links.new(tc.outputs['Generated'],no.inputs['Vector']);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.16;r.color_ramp.elements[0].color=(.009,.009,.010,1);r.color_ramp.elements[1].position=.25;r.color_ramp.elements[1].color=(.67,.73,.76,1);nt.links.new(no.outputs['Distance'],r.inputs[0]);m=nt.nodes.new('ShaderNodeMath');m.operation='LESS_THAN';m.inputs[1].default_value=.25;nt.links.new(sep.outputs['Z'],m.inputs[0]);mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.67,.73,.76,1);nt.links.new(m.outputs[0],mix.inputs[0]);nt.links.new(r.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],b.inputs['Base Color'])
for n in ('Baby | Left Leg','Baby | Right Leg'):
 for z in B.data.objects[n].material_slots:z.link='OBJECT';z.material=shoe
# Preserve source Karen blue knit/face/hair geometry. Extend exact frown ink during S05 (mostly back / distant flight).
for o in M.children_recursive:
 if o.name.startswith('R17 Karen frown') or o.name.startswith('R17 frown') or o.name.startswith('R17 displeased mouth') or o.name.startswith('R17 Karen pupil frown'):
  for g,v in [(1227,False),(1481,False),(1482,True)]:o.hide_render=v;o.keyframe_insert('hide_render',frame=g+1)
# Source localized Baby face and blue woman's figure daylight, no global brightening black clothes.
def light(n,p,q,energy,size):
 d=B.data.lights.new(n,'AREA');d.shape='DISK';d.size=size;d.color=(.98,.99,1);o=B.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(V(q)-o.location).to_track_quat('-Z','Y').to_euler()
 for g,e in [(1226,0),(1227,energy),(1405,energy),(1406,0)]:d.energy=e;d.keyframe_insert('energy',frame=g+1)
 for fc in d.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
light('R18 source Baby park face fill',(179.2,-3.8,5.6),(183.6,-.4,1.4),400,7)
# Source Mom at left/right foreground as appropriate by source camera, held stationary through voice. Old exact physical R8
# flight/sink trajectory is inherited only g1406 onward (already source plunge), no invented sign swing.
remove_keys(M,('location','rotation_euler'),1227,1405)
for g in (1227,1328,1329,1359,1360,1405):
 s.frame_set(g+1);move(M,(179.4,1.44,3.05),1.15,g);leg(M,'Left',0);leg(M,'Right',0);ground_cast(M,g);arm_low(M)
 if g>=1360:
  sh=ep(M,'Left Arm').matrix_world.translation;fw=M.matrix_world.to_quaternion()@V((0,-1,0));aimcast(M,'Left',sh+fw*.8+V((0,0,.74)))
# Son/Brother close-source foreground outside, then spectators by source goal in flight wide.
for g in (1227,1405,1406,1481):
 s.frame_set(g+1)
 move(Son,(0,-80,-33.24) if g<=1405 else (177.65,1.80,2.76),0,g)
 move(Bro,(0,-80,-33.24) if g<=1405 else (176.0,3.5,2.76),0,g)
 if g>=1406:
  leg(Son,'Left',0);leg(Son,'Right',0);ground_cast(Son,g);arm_low(Son);expr('Son',20,g)
  leg(Bro,'Left',0);leg(Bro,'Right',0);ground_cast(Bro,g);arm_low(Bro);expr('Brother',20,g)
# Remove old sign and Baby animation only during scene, maintain exact prior sign horizontal.
remove_keys(sg,('location','rotation_euler'),1227,1481);remove_keys(Y,('location','rotation_euler'),1227,1481)
def bkey(g,p,yaw):
 move(Y,p,yaw,g);leg(Y,'Left',0);leg(Y,'Right',0);ground_cast(Y,g);arm_low(Y)
def s_key(g,p,q):
 sg.location=p;sg.rotation_euler=q.to_euler() if hasattr(q,'to_euler') else q;sg.keyframe_insert('location',frame=g+1);sg.keyframe_insert('rotation_euler',frame=g+1);update()
for g in (1227,1244):
 s.frame_set(g+1);bkey(g,(183.60,-.18,1.27),-math.pi/2);expr('Baby',18,g);s_key(g,spos,sq)
# True physical source transfer: Baby approaches actual pole base, Dad still holding until hand contacts. Source g1255.
s.frame_set(1256);bkey(1255,(183.80,-.48,1.27),-math.pi/2);s_key(1255,spos,sq)
piv=ep(Y,'Right Arm');basepos=Y.location.copy();baseq=piv.rotation_quaternion.copy();best=None
for x in [183.8,184.0,183.6,184.2,183.45]:
 for y in [-.48,-.68,-.89,-1.00,-.30]:
  Y.location=(x,y,basepos.z);piv.rotation_quaternion=baseq;update();sh=piv.matrix_world.translation;q=tree(pole).find_nearest(sh+V((.15,-.65,.25)))[0];aimcast(Y,'Right',q);n=co(Yarm,pole);gap=surface(Yarm,pole);score=(0 if n else 60)+gap*15+max(0,n-35)*.12+abs(x-183.8)*.6+abs(y+.48)*.5
  v=(score,Y.location.copy(),piv.rotation_quaternion.copy(),n,gap)
  if best is None or score<best[0]:best=v
  if n and n<40:break
 if best[3] and best[3]<40:break
_,grabpos,grabrot,_,_=best;Y.location=grabpos;piv.rotation_quaternion=grabrot;Y.keyframe_insert('location',frame=1256);piv.keyframe_insert('rotation_quaternion',frame=1256);update();griplocal=sg.matrix_world.inverted()@palm(Y,'Right');gripz=max(.22,min(2.7,griplocal.z));rec=[{'ordinal':1255,'baby_arm_pole':co(Yarm,pole),'dad_hand_pole':co(L,pole),'grip_z':gripz,'gap':surface(Yarm,pole)}]
# Source reaching pose approach only, board motion starts AFTER real transfer contact. Maintain old Dad pole until then.
for g in range(1245,1255):
 s.frame_set(g+1);u=smooth((g-1244)/11);Y.location=V((183.60,-.18,grabpos.z)).lerp(grabpos,u);Y.rotation_euler=(0,0,-math.pi/2);Y.keyframe_insert('location',frame=g+1);Y.keyframe_insert('rotation_euler',frame=g+1);piv.rotation_quaternion=Quaternion((1,0,0,0)).slerp(grabrot,u);piv.keyframe_insert('rotation_quaternion',frame=g+1);s_key(g,spos,sq);expr('Baby',18,g)
# Real sign rotates from horizontal to upright around Baby's actual hand. Dad releases as sign leaves; no new source strike.
for g in range(1256,1282):
 s.frame_set(g+1);u=smooth((g-1255)/26);Y.location=grabpos.lerp(V((183.15,-.18,grabpos.z)),u);Y.rotation_euler=(0,0,-math.pi/2);Y.keyframe_insert('location',frame=g+1);Y.keyframe_insert('rotation_euler',frame=g+1);update();piv.rotation_quaternion=grabrot;update();sh=piv.matrix_world.translation;fw=Y.matrix_world.to_quaternion()@V((0,-1,0));a=palm(Y,'Right').lerp(sh+fw*.53+V((0,0,.15)),u);aimcast(Y,'Right',a);q=sq.slerp(Euler((0,0,-math.pi/2),'XYZ').to_quaternion(),u);s_key(g,palm(Y,'Right')-q@V((0,0,gripz)),q)
 # Dad's real left arm settles beside source body after release, not moving towards Karen.
 pb['Left Arm'].rotation_quaternion=drig['Left Arm'][0];update();t=smooth((g-1255)/18);p=centre(L).lerp(shoulder('Left')+V((-2.75,.1,.10)),t);aim(pb['Left Arm'],L,p);pb['Left Arm'].keyframe_insert('rotation_quaternion',frame=g+1);update()
 rec.append({'ordinal':g,'baby_arm_pole':co(Yarm,pole),'dad_hand_pole':co(L,pole),'gap':surface(Yarm,pole)})
s.frame_set(1282);holdpos=Y.location.copy();holdrot=piv.rotation_quaternion.copy();dad_hold=pb['Left Arm'].rotation_quaternion.copy()
for g,yaw in [(1282,-math.pi/2),(1328,-math.pi/2),(1329,math.radians(-24)),(1359,math.radians(-24)),(1360,math.radians(-24)),(1405,math.radians(-24)),(1406,math.radians(-24)),(1481,math.radians(-24))]:
 s.frame_set(g+1);Y.location=holdpos;Y.rotation_euler=(0,0,yaw);Y.keyframe_insert('location',frame=g+1);Y.keyframe_insert('rotation_euler',frame=g+1);piv.rotation_quaternion=holdrot;piv.keyframe_insert('rotation_quaternion',frame=g+1);pb['Left Arm'].rotation_quaternion=dad_hold;pb['Left Arm'].keyframe_insert('rotation_quaternion',frame=g+1);update();q=Euler((0,0,yaw),'XYZ').to_quaternion();s_key(g,palm(Y,'Right')-q@V((0,0,gripz)),q);expr('Baby',18 if g<1360 else 137,g);rec.append({'ordinal':g,'baby_arm_pole':co(Yarm,pole),'dad_hand_pole':co(L,pole),'gap':surface(Yarm,pole)})
# Source vocal concentric rings (source actual white transparent waves g1372–1405), no sign swing/hit.
wave=B.data.materials.new('R18 source translucent vocal ring');wave.use_nodes=True;nt=wave.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');tr=nt.nodes.new('ShaderNodeBsdfTransparent');em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(.72,.91,1,1);em.inputs['Strength'].default_value=1.1;mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.60;nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs['Surface'])
s.frame_set(1373);update();headp=cent(Yhead);fwd=Y.matrix_world.to_quaternion()@V((0,-1,0));wc=headp+fwd*.31
for j in range(4):
 cv=B.data.curves.new('R18 actual vocal ring '+str(j),'CURVE');cv.dimensions='3D';cv.bevel_depth=.018;cv.bevel_resolution=3;sp=cv.splines.new('POLY');sp.points.add(63)
 for k,p in enumerate(sp.points):
  t=k*2*math.pi/64;p.co=(math.cos(t),0,math.sin(t),1)
 sp.use_cyclic_u=True;cv.materials.append(wave);o=B.data.objects.new(cv.name,cv);s.collection.objects.link(o);o.location=wc+fwd*.015*j;o.rotation_euler=(0,0,math.radians(-24))
 for g in (1371,*range(1372,1406),1406):
  o.hide_render=not 1372<=g<=1405;o.keyframe_insert('hide_render',frame=g+1)
  z=.33+j*.18+((g-1372)%12)*.015;o.scale=(z,z,z);o.keyframe_insert('scale',frame=g+1)
 for fc in o.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
# Existing red/blue background students, actual soccer ball props in source high park trajectory.
for n,p in [('R16 source red classmate | Student Blond',(171.2,-2.4,2.70)),('R16 source blue classmate | Student White',(169.4,2.5,2.67))]:
 o=B.data.objects[n]
 for g in (1227,1405,1406,1481,1482):
  s.frame_set(g+1);o.location=p if 1406<=g<=1481 else (0,-80,-34);o.rotation_euler.z=.12;o.keyframe_insert('location',frame=g+1);o.keyframe_insert('rotation_euler',frame=g+1)
for j,p in [(0,(173.2,-2.0,.57)),(1,(171.0,-3.1,.57)),(4,(169.6,1.0,.57))]:
 o=B.data.objects['R16 source football '+str(j)]
 for g in (1227,1405,1406,1481,1482):
  o.location=p if 1406<=g<=1481 else (0,-90,-34);o.keyframe_insert('location',frame=g+1)
# Original source pond material blue Voronoi retained. Real source bubbles rise where woman submerges, source close water only.
bubs=[o for o in B.data.objects if o.name.startswith('DS.pond bubbles ') or o.name.startswith('R14 source smaller pond bubble ')]
for k,o in enumerate(bubs):
 remove_keys(o,('location','scale'),1227,1481);s.frame_set(1465);base=o.scale.copy()
 for g in (1227,1463,1464,1467,1472,1481,1482):
  u=smooth((g-1464)/17);a=k*2.39996323;rad=.34+.18*(k%4);p=(166.55+rad*math.cos(a)+.12*u, -8.75+rad*math.sin(a), .31+.26*math.sin(math.pi*u)+.11*(k%3))
  o.location=p if 1464<=g<=1481 else (0,-90,-34);o.keyframe_insert('location',frame=g+1)
  z=.75+.30*math.sin((g-1464)*.35+k);o.scale=base*z;o.keyframe_insert('scale',frame=g+1)
# Source camera actual matched source groups (source 1406 wide flight pans to pond; source 1464 close water).
def bounds(root):
 d=B.context.evaluated_depsgraph_get();v=[]
 for o in [root]+list(root.children_recursive):
  if o.type=='MESH' and not o.hide_render:
   e=o.evaluated_get(d);v.extend(e.matrix_world@V(c) for c in e.bound_box)
 return v
def groupfit(g,roots,az,el,h,x,y,foc,wmax=.96):
 s.frame_set(g+1);update();q=[v for root in roots for v in bounds(root)];mid=V([(min(p[k] for p in q)+max(p[k] for p in q))/2 for k in range(3)]);a,e=map(math.radians,(az,el));dv=V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)));rot=(-dv).to_track_quat('-Z','Y');rt=rot@V((1,0,0));up=rot@V((0,1,0));lens=foc/36;dist=max(3,(max(up.dot(p) for p in q)-min(up.dot(p) for p in q))*lens/h);shift=V()
 for i in range(10):
  org=mid+dv*dist+shift;pr=[]
  for p in q:
   t=p-org;z=max(.5,-t.dot(dv));pr.append((.5+t.dot(rt)*lens*1.7777778/z,.5-t.dot(up)*lens/z))
  l,r,t,b=min(v[0] for v in pr),max(v[0] for v in pr),min(v[1] for v in pr),max(v[1] for v in pr)
  dist*=max(.6,min(1.6,max((b-t)/h,(r-l)/wmax)));unit=dist/lens;shift+=rt*((l+r)/2-x)*unit*.5625*.9+up*(y-(t+b)/2)*unit*.9
 return org,rot.to_euler(),foc
def at(g,p,look,l):
 return(g,V(p),(V(look)-V(p)).to_track_quat('-Z','Y').to_euler(),l)


keys=[]
# Source over-shoulder right foreground Karen, source Baby and actual Dad horizontal. Camera tracks sign lift without raw overlays.
def at(g,p,look,l):return(g,V(p),(V(look)-V(p)).to_track_quat('-Z','Y').to_euler(),l)
# First source medium framed Baby initial and huge actual board upright; source over-shoulder Karen right.
for g,h in [(1227,.25),(1260,.24),(1281,.22),(1328,.22)]:
 p,r,l=groupfit(g,[Y],178,7,h,.45,.63,24,.74);keys.append((g,p,r,l))
# Source front side low: same sign fully face-on above Baby and Dad boots horizontal across foreground.
p,r,l=groupfit(1345,[Y,sg],-114,5,.66,.50,.43,24,.92);keys +=[(1329,p,r,l),(1359,p,r,l)]
p,r,l=groupfit(1380,[Y,sg],-114,2,.67,.52,.43,24,.91);keys +=[(1360,p,r,l),(1405,p,r,l)]
# Source high wide flight: preserve old actual flight path, camera pans left to real existing pond.
keys +=[at(1406,(181.0,-16.0,15.8),(174.4,1.8,3.8),22),at(1425,(178.0,-18.0,16.6),(170.2,-.7,4.6),22),at(1445,(173.0,-20.0,15.7),(166.9,-5.2,2.5),23),at(1463,(170.4,-19.7,13.2),(166.35,-8.0,.9),24)]
keys +=[at(1464,(168.2,-20.3,10.6),(166.1,-9.1,.2),25),at(1481,(168.2,-20.3,10.6),(166.1,-9.1,.2),25)]
for a,paths in [(C.animation_data.action,('location','rotation_euler')),(C.data.animation_data.action,('lens',))]:
 for fc in a.fcurves:
  if fc.data_path in paths:
   for q in list(fc.keyframe_points)[::-1]:
    if 1228<=q.co.x<=1482:fc.keyframe_points.remove(q)
for g,p,r,l in keys:C.location=p;C.rotation_euler=r;C.data.lens=l;C.keyframe_insert('location',frame=g+1);C.keyframe_insert('rotation_euler',frame=g+1);C.data.keyframe_insert('lens',frame=g+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for q in fc.keyframe_points:
   if 1228<=q.co.x<=1482:q.interpolation='LINEAR'
# Real plunge geometry proof: source legs/head disappear beneath actual pond plane, not visibility cut.
sink=[]
for g in (1405,1406,1419,1448,1458,1464,1467,1470,1479,1481):
 s.frame_set(g+1);q=bounds(M);sink.append({'ordinal':g,'mom_world_bounds_z':[min(v.z for v in q),max(v.z for v in q)],'root':list(M.location)})
(P/'qa/R18_S05_source_transfer_sink.json').write_text(json.dumps({'transfer':rec,'sink':sink,'source_wave_interval':[1372,1405],'source_no_sign_strike':True},indent=2))
s.frame_set(1482);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R18_S05.blend'),compress=True,relative_remap=False)
