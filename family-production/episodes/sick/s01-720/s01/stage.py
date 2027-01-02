"""SICK S01, source F818–1326: native main cast and red-door test. No image/video render, no source media import."""
from pathlib import Path
import bpy as b,math,json,os
from mathutils import Vector,Euler
w=Path.cwd();s=b.context.scene; actors={};idx=json.loads((w/'cast-index.local.json').read_text());root=lambda a:s.objects[{'Dad':'DAD | R6'}.get(a,a)];rad=math.radians
def append(who,source,collection=None):
 with b.data.libraries.load(str(source),link=False) as (have,new):
  if collection:new.collections=[collection]
  else:new.objects=have.objects
  new.images=[n for n in have.images if 'Misc' in n]
 obs=new.objects if not collection else list(new.collections[0].all_objects);col=b.data.collections.new('S01 native '+who);s.collection.children.link(col)
 for o in obs:
  if o:col.objects.link(o)
 for im in new.images:
  if im:im.use_fake_user=True
 actors[who]=[o.name for o in obs]
for who in ['Mom','Redhead','Brother','Dad','Grandpa','BabySister']:
 append(who,w/'donors'/(who+'.blend'), who if who in {'Grandpa','BabySister'} else None)
# Avoid real stock/text. The same source-driven kitchen pajamas & sick props remain with Mom from S02.
groups={k:[s.objects[n] for n in v] for k,v in actors.items()}
def key(o,name,f,val):
 setattr(o,name,val);o.keyframe_insert(name,frame=f)
def rot(o,f,degs):o.rotation_mode='XYZ';key(o,'rotation_euler',f,tuple(map(rad,degs)))
def joint(a,n,f,degs):
 if a=='Dad':
  pb=root(a).pose.bones[n];q=pb.bone.matrix_local.to_quaternion();pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q.inverted()@Euler(tuple(map(rad,degs))).to_quaternion()@q;pb.keyframe_insert('rotation_quaternion',frame=f)
 else:rot(s.objects[a+' '+n],f,degs)
def pose(a,f,location,yaw,angles):
 key(root(a),'location',f,location);rot(root(a),f,(0,0,yaw))
 for n in ['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']:joint(a,n,f,angles.get(n,(0,0,0)))
def mat(n,c):
 m=b.data.materials.get(n)
 if m:return m
 m=b.data.materials.new(n);m.use_nodes=True;rgb=tuple((int(c[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1.,);m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=rgb;m.diffuse_color=rgb;return m
def bx(n,loc,dim,color,parent=None):
 x,y,z=(v*.5 for v in dim);me=b.data.meshes.new(n+'mesh');me.from_pydata([(i*x,q*y,h*z) for i in (-1,1) for q in (-1,1) for h in (-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.update();o=b.data.objects.new(n,me);s.collection.objects.link(o);o.parent=parent;o.location=loc;o.data.materials.append(mat(n+' pigment',color));mod=o.modifiers.new('quarter-round furniture edge','BEVEL');mod.width=.025;mod.segments=2;return o
# New sequence reuses ONE Mom actor with authentic original day garment → authored story PJs via native image mixing.
with b.data.libraries.load(str(w/'donors/Mom-daywear.blend'),link=False) as (have,lib):
 lib.images=['mint_torso.png','mint_arm.png','mint_legs.png']
lookup={n:im for n,im in zip(['mint_torso.png','mint_arm.png','mint_legs.png'],lib.images)}
for part,src in [('Torso','mint_torso.png'),('Left Arm','mint_arm.png'),('Right Arm','mint_arm.png'),('Left Leg','mint_legs.png'),('Right Leg','mint_legs.png')]:
 m=s.objects['Mom | '+part].active_material;ns=m.node_tree.nodes;ln=m.node_tree.links;orig=next(n for n in ns if n.type=='TEX_IMAGE');outputs=[x.to_socket for x in orig.outputs['Color'].links];other=ns.new('ShaderNodeTexImage');other.image=lookup[src];other.name='Exact original daywear';sw=ns.new('ShaderNodeMixRGB');sw.name='Sick-morning wardrobe switch';ln.new(other.outputs[0],sw.inputs[1]);ln.new(orig.outputs[0],sw.inputs[2])
 if orig.inputs['Vector'].is_linked:ln.new(orig.inputs['Vector'].links[0].from_socket,other.inputs['Vector'])
 for sock in outputs:ln.new(sw.outputs[0],sock)
 for f,v in [(1,0),(32,0),(33,1)]:sw.inputs[0].default_value=v;sw.inputs[0].keyframe_insert('default_value',frame=f)
def empty(n,par=None):o=b.data.objects.new(n,None);s.collection.objects.link(o);o.parent=par;return o
def uv(n,xyz,scale,col,par=None):
 b.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=14);g=b.context.object;g.name=n;g.parent=par;g.location=xyz;g.scale=scale;g.data.materials.append(mat('original '+col,col))
 for p in g.data.polygons:p.use_smooth=True
 return g
# Germ/held pink slipper reference callback is modeled with same source-specific design as S05. Never import rasterized source.
G=empty('SICK original callback germ');uv('germ body',(0,0,0),(.59,.52,.60),'84b91d',G)
for i in range(13):
 a=math.pi*2*i/13;v=Vector((math.sin(a),.26*math.sin(3*a),math.cos(a))).normalized();b.ops.mesh.primitive_cone_add(vertices=12,radius1=.11,radius2=.046,depth=.47);x=b.context.object;x.name='germ flexible stem '+str(i);x.parent=G;x.location=v*.71;x.rotation_euler=v.to_track_quat('Z','Y').to_euler();x.data.materials.append(mat('germ stems','71af21'))
for side in (-1,1):
 uv('germ whites',(side*.20,-.47,.13),(.14,.07,.145),'fff8db',G);uv('germ dark pupils',(side*.20,-.53,.12),(.056,.035,.065),'222331',G)
gshoe=empty('Same pink slipper grip',s.objects['Mom Left Arm']);gshoe.location=(-.41,-.22,-1.46);uv('S1 soft cream sole',(0,0,.06),(.47,.58,.13),'ffedcb',gshoe);uv('S1 pink upper',(0,-.11,.25),(.43,.40,.20),'dc7d95',gshoe)
# Thermometer mouth-to-tip native medical prop. It is only stage geometry, not advice.
therm=empty('Thermometer acting grip',s.objects['Mom Head']);therm.location=(-.12,-.695,.45);therm.rotation_euler.y=.33;bar=bx('ivory thermometer body',(-.31,0,.00),(.76,.069,.10),'fff3ce',therm);uv('thermometer bulb',(-.69,0,.00),(.095,.073,.075),'e54b45',therm)
for i in range(5):bx('thermometer drawn tick',(-.19-.071*i,-.039,.015),(.012,.01,.045),'735943',therm)
# Pillow shape: tailored scalloped sides, folded corners, stitched edge, all own meshes for Dad to hold before burst.
pa=empty('Dad cotton pillow grip');g=bx('Dad ivory duvet pillow',(0,0,0),(2.10,.58,2.42),'fff2d0',pa);g.modifiers[0].width=.27;g.modifiers[0].segments=6
for i in (-1,1):
 for h in (-1,1):
  t=uv('pillow soft folded corner',(i*.88,-.015,h*1.05),(.23,.20,.24),'fff1cf',pa);t.rotation_euler.y=i*h*.46
# Feathers individually curved and different widths, visible only after a justified pressure burst. Their centers advect with launch velocity then drag/gravity; no added audio.
import random
rng=random.Random(184);fe=[];feparent=empty('Pillow released down')
for i in range(45):
 L=rng.uniform(.22,.51);W=rng.uniform(.065,.126);vs=[];fs=[]
 for k in range(8):
  t=k/7;half=W*max(.025,math.sin(math.pi*t)**.74)*(1+.1*(k%2));xx=L*.25*math.sin(math.pi*t);zz=(t-.5)*L;vs.extend([(xx-half,-.009-rng.random()*.012,zz),(xx,.027,zz),(xx+half,-.011,zz)])
 for k in range(7):
  for q in range(2):i0=k*3+q;fs.append((i0,i0+1,i0+4,i0+3))
 me=b.data.meshes.new('cotton feather');me.from_pydata(vs,[],fs);me.update();o=b.data.objects.new('Pillow feather '+str(i),me);s.collection.objects.link(o);o.parent=feparent;me.materials.append(mat('down ivory' if i%3 else 'down soft cream','fff5dc' if i%3 else 'eee1ba'));fe.append((o,Vector((rng.uniform(-.67,.67),rng.uniform(-.16,.17),rng.uniform(-.57,.57))),Vector((rng.uniform(-5,5),rng.uniform(-2.3,1.9),rng.uniform(2,7))),rng.uniform(-5,6),rng.uniform(-6,6)))
C=b.data.objects.new('S01 source camera',b.data.cameras.new('S01 30Hz articulated camera'));s.collection.objects.link(C);s.camera=C;C.rotation_mode='QUATERNION';C.data.sensor_fit='VERTICAL';C.data.sensor_height=32;C.data.clip_start=.05;C.data.clip_end=180
def cam(f,pos,aim,lens):key(C,'location',f,pos);key(C,'rotation_quaternion',f,(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y'));key(C.data,'lens',f,lens)
def hide(ob,f,hidden):ob.hide_render=hidden;ob.keyframe_insert('hide_render',frame=f)
def holdpoint(name,d,xf):
 m=s.objects[name].evaluated_get(d);mesh=m.to_mesh()
 try:
  ps=[m.matrix_world@v.co for v in mesh.vertices];zlo=min(p.z for p in ps);zhi=max(p.z for p in ps);vs=[p for p in ps if p.z < zlo+.28*(zhi-zlo)];return Vector((sum(v.x for v in vs)/len(vs),min(v.y for v in vs),sum(v.z for v in vs)/len(vs)))
 finally:m.to_mesh_clear()
def grounded(who,f,h):
 r=root(who);d=b.context.evaluated_depsgraph_get();b.context.view_layer.update();meshes=[s.objects[x+' Leg | sculpt' if who=='Dad' else who+' | '+x+' Leg'].evaluated_get(d) for x in ('Left','Right')];zlo=1e6
 for m in meshes:
  me=m.to_mesh()
  try:zlo=min(zlo,*[(m.matrix_world@v.co).z for v in me.vertices])
  finally:m.to_mesh_clear()
 pos=r.location.copy();pos.z+=h-zlo;key(r,'location',f,pos);b.context.view_layer.update()
for n in range(184):
 f=n+1;u=.5+.5*math.sin(n*.36);intro=n<32;b.context.scene.frame_set(f)
 for nm in ('SICK real fabric ice bag','SICK twist stopper','SICK flushed nose'):hide(s.objects[nm],f,intro)
 for ob in [*gshoe.children,*G.children]:hide(ob,f,not intro)
 for ob in therm.children:hide(ob,f,intro)
 for ob in pa.children:hide(ob,f,n<61 or n>=141)
 for ob,*_ in fe:hide(ob,f,n<141)
 if intro:
  for who,x,y in [('Mom',-31.,-2.0),('Redhead',-34.10,-.93),('Brother',-28.50,-.77)]:
   ang={'Head':(-4+12*u,0,7*math.sin(n*.55)),'Left Arm':(-81+59*math.cos(n*.24),-11,6),'Right Arm':(-39-31*math.cos(n*.28),13,-9)} if who=='Mom' else {'Head':(-8,0,14 if who=='Redhead' else -14),'Right Arm':(-36-22*u,18,0),'Left Arm':(-52-23*u,-12,-10)}
   pose(who,f,(x,y,3*root(who).scale.z),0,ang);grounded(who,f,.174 if who=='Mom' else .035)
  for x,who in enumerate(['Grandpa','BabySister','Dad']):pose(who,f,(55+7*x,26,4),0,{})
  b.context.view_layer.update();gr=s.objects['S1 soft cream sole'].matrix_world.translation;power=math.sin(2*math.pi*(n-4)/23);key(G,'location',f,(gr.x-2.7*math.sin(n*.32)-1.0,gr.y-.3-.62*abs(power),gr.z+.17+1.28*abs(math.sin(n*.25))));rot(G,f,(12*power,26*power,15*power));cam(f,(-31.1,-15.1+.045*n,4.46),(-31.1,-1.19,3.18),31)
 else:
  pose('Mom',f,(0,1.16,1.73+1.5*root('Mom').scale.z),0,{'Left Leg':(-88,0,0),'Right Leg':(-88,0,0),'Head':(-5+4*u+(7 if n>=141 else 0),1,(-7 if n<115 else 13)*u),'Left Arm':(-71+6*u,-7,-12),'Right Arm':(-75+8*u,8,14)})
  bq=.5+.5*math.sin((n-110)*.20)
  for who,x,y,yaw,ah in [('Dad',4.44,1.01,-12,{'Head':(6+8*u,0,6),'Left Arm':(-27-25*bq,-12,-9),'Right Arm':(-38-37*bq,14,8)}),('Redhead',-4.52,.05,38,{'Head':(7,0,7),'Right Arm':(-51+10*u,13,0),'Left Arm':(-34,-9,0)}),('Brother',3.86,-1.96,-51,{'Head':(8,1,-9),'Left Arm':(-39,-12,0),'Right Arm':(-43+7*u,9,0)}),('Grandpa',-5.88,1.75,42,{'Head':(9,0,10),'Left Arm':(-31,-13,0)}),('BabySister',2.82,1.43,-47,{'Head':(-10,0,-11),'Right Arm':(-53-12*u,10,-4)})]:
   if who=='Dad' and n>=141:ah.update({'Left Arm':(-74+min(n-141,26)*1.65,-23,-15),'Right Arm':(-80+min(n-141,26)*1.90,25,14),'Head':(-13+min(n-141,22)*.80,0,8)})
   pose(who,f,(x,y, 1 if who=='Dad' else 3*root(who).scale.z),yaw,ah);grounded(who,f,.137 if abs(x)<4.30 else .017)
  b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();A=holdpoint('Right Arm | sculpt',dg,-1);B=holdpoint('Left Arm | sculpt',dg,1);point=(A+B)*.5;point.y-=.04;point.z+=.31;key(pa,'location',f,point);key(pa,'scale',f,(max(.85,min(1.80,abs(A.x-B.x)/2.02)),1,1-.20*(bq if n>=118 else 0)))
  if n<=140:burst=point.copy()
  if n>=141:
   tt=(n-140)/30;key(feparent,'location',f,burst)
   for o,base,vv,wx,wy in fe:
    v=base+vv*((1-math.exp(-1.55*tt))/1.55)+Vector((.15*math.sin(tt*6+wx),0,-2.6*tt*tt));key(o,'location',f,v);rot(o,f,(math.degrees(wx*tt),math.degrees(wy*tt),wx*18))
  if n<61:cam(f,(.0,-6.95+.012*(n-32),4.40),(0,1.72,3.91),34)
  elif n<103:cam(f,(-.05,-15.35+.008*(n-61),5.08),(0,.8,3.22),24.5)
  elif n<163:cam(f,(4.16,-10.77+.010*(n-103),4.45),(2.65,.63,3.25),29)
  else:cam(f,(1.55,-12.4+.01*(n-163),4.26),(2.45,.66,3.45),26)
s.name='SICK S01 • The family mobilizes';s.frame_start=1;s.frame_end=184;s.frame_set(1);s['production_approval']='none; V1.1 physical and visual source checks outstanding';b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(w/'native.blend'),compress=True);(w/'members.json').write_text(json.dumps(actors,indent=2));print('Native S01 184 editable poses built. No rendered media.')
