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
def bbox():
 d=B.context.evaluated_depsgraph_get();q=[]
 for o in D.children_recursive:
  if o.type=='MESH' and not o.hide_render:
   e=o.evaluated_get(d);q.extend(e.matrix_world@V(v) for v in e.bound_box)
 return q
def fit(g,az,el,h,x,y,foc):
 s.frame_set(g+1);update();q=bbox();mid=V([(min(p[k] for p in q)+max(p[k] for p in q))/2 for k in range(3)]);az,el=map(math.radians,(az,el));dv=V((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)));ro=(-dv).to_track_quat('-Z','Y');rt=ro@V((1,0,0));up=ro@V((0,1,0));lens=foc/36;height=max(up.dot(p) for p in q)-min(up.dot(p) for p in q);dist=max(3,height*lens/h);shift=V((0,0,0))
 for i in range(8):
  org=mid+dv*dist+shift;proj=[]
  for p in q:
   t=p-org;z=-t.dot(dv);proj.append((.5+t.dot(rt)*lens*1.7777778/z,.5-t.dot(up)*lens/z))
  l,r,t,b=min(v[0] for v in proj),max(v[0] for v in proj),min(v[1] for v in proj),max(v[1] for v in proj);dist*=max(.6,min(1.5,(b-t)/h));unit=dist/lens;shift+=rt*((l+r)/2-x)*unit*.5625*.9+up*(y-(t+b)/2)*unit*.9
 return org,ro.to_euler(),foc
# S02 only. Source g297..536, cuts at 297/385/444/480; actual S01 frozen raw untouched.
Son=B.data.objects['Son'];Bro=B.data.objects['Brother'];Y=B.data.objects['Baby'];ball=B.data.objects['DS.soccer ball'];sg=B.data.objects['DS.back sign'];pole=B.data.objects['DS.back sign pole'];tor=B.data.objects['R14.weak sculpt Torso']
# Source visible front relief: source Dad outside has brown chest relief and slim arms, same identified pre-banana actor.
# Shape keys on existing episode-only display clones, never original raw donor mesh/rig/rest, constant scene scope.
def scene_shape(o,src,fn):
 assert len(o.data.vertices)==len(src.data.vertices)
 if not o.data.shape_keys:o.shape_key_add(name='R15 existing S01 basis')
 k=o.shape_key_add(name='R15 S02 source visible sculpt')
 for i,v in enumerate(src.data.vertices):k.data[i].co=V(fn(v.co,o.data.vertices[i].co))
 for f,t in [(1,0),(297,0),(298,1),(537,1),(538,0),(2916,0)]:k.value=t;k.keyframe_insert('value',frame=f)
 for fc in o.data.shape_keys.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='CONSTANT'
def st(v,old):
 x,y,z=v;u=min(1,max(0,(z-2.06)/3.216));return (old.x*.40+x*(.61+.28*u)*.60,y*.67,old.z)
scene_shape(tor,B.data.objects['Torso | sculpt'],st)
for n,sign in [('Left',-1),('Right',1)]:
 o=B.data.objects['R14.weak sculpt '+n+' Arm']
 def aa(v,old,sign=sign):
  x,y,z=v;cen=sign*(1.48-.05*max(0,min(1,(z-2)/3)));return (cen+(x-cen)*.55,y*.52,old.z)
 scene_shape(o,B.data.objects[n+' Arm | sculpt'],aa)
# Source Babe wears near-black tee with WHITE pale shoes/legs, existing crop hair and actual native shape preserved.
def mat(n,c,rough=.85):
 m=B.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=rough;q.inputs['Specular IOR Level'].default_value=.035;return m
white=mat('R15 source Babe pale lower textile',(.72,.78,.84))
for n in ['Baby | Left Leg','Baby | Right Leg']:
 o=B.data.objects[n];o.material_slots[0].link='OBJECT';o.material_slots[0].material=white
# Source neutral concrete / gray road and saturated daylight, not pale yellow path. Keep original grass texture/native map.
m=B.data.materials['DS.walkway'];nt=m.node_tree;n=nt.nodes['Principled BSDF']
for l in list(n.inputs['Base Color'].links):nt.links.remove(l)
n.inputs['Base Color'].default_value=(.57,.61,.64,1);n.inputs['Roughness'].default_value=.91;n.inputs['Specular IOR Level'].default_value=.035
sun=B.data.objects['DS.direct sunshine'].data
for f,col in [(1,(1,.93,.82)),(297,(1,.93,.82)),(298,(.94,.99,1.0)),(537,(.94,.99,1.0)),(538,(1,.93,.82)),(2916,(1,.93,.82))]:sun.color=col;sun.keyframe_insert('color',frame=f)
for fc in sun.animation_data.action.fcurves:
 if fc.data_path=='color':
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
def box(n,p,d,m):
 B.ops.mesh.primitive_cube_add(size=1,location=p);o=B.context.object;o.name='R15 '+n;o.dimensions=d;B.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);return o
# Source street sidewalk and concrete curb adjacent real gray road at gate. No rebuild of native T1 buildings or original gate.
box('source outside sidewalk',(180.0,12.9,.065),(33.5,4.4,.13),m);box('source curb',(180.0,15.12,.13),(33.5,.23,.26),m)
gold=mat('R15 source mustard park notice',(.55,.37,.015));notice=mat('R15 source pale blue notice insert',(.47,.60,.66))
box('source pillar notice frame',(173.35,10.93,5.37),(1.70,.32,3.12),gold);box('source pillar notice insert',(173.35,11.13,5.37),(1.25,.10,2.55),notice)
green=mat('R15 source emerald park placard',(.025,.18,.055));box('source SUNNY PARK signboard',(180,9.19,12.0),(7.85,.25,1.55),green)
text=B.data.objects['DS.SUNNY PARK'];text.location.z=12.0;text.location.y=8.99;text.data.materials[0]=mat('R15 source warm yellow gate lettering',(.79,.64,.07))
font=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
if font.exists():text.data.font=B.data.fonts.load(str(font));text.data.font.pack()
# Reuse physical native forest meshes as south-side source backdrop for first outside camera, no imported reference pixels.
for o in list(B.data.objects):
 if o.name.startswith('R14.fir ') and 130<o.location.x<220 and 28<o.location.y<43:
  q=o.copy();q.data=o.data;q.name='R15 south source forest '+o.name;s.collection.objects.link(q);q.location.y=-27-(o.location.y-30)*1.2
# Capture existing validated native flight & hedge landing before editing any keys, then remap ONLY its exact source flight shot.
old={}
def trip(f):
 if f<=487:return 485+(f-480)*(7/7)
 if f<=497:return 492+(f-487)*(13/10)
 return 505+(f-497)*(31/39)
for f in range(480,537):
 g=trip(f);s.frame_set(math.floor(g)+1,subframe=g%1);old[f]=(D.location.copy(),D.rotation_euler.copy(),{p.name:(p.rotation_quaternion.copy(),p.location.copy()) for p in pb})
# Actual approved block-cast pivot, preserve native quaternion mode. Source Son gesture near face during walk.
def mesh(ob):
 e=ob.evaluated_get(B.context.evaluated_depsgraph_get());me=e.to_mesh();q=[e.matrix_world@v.co for v in me.vertices];e.to_mesh_clear();return q
def ep(root,name):return next(o for o in root.children if o.type=='EMPTY' and name+' Arm' in o.name)
def palm(root,name):
 piv=ep(root,name);h=B.data.objects[root.name+' | '+name+' Arm'];v=mesh(h);p=piv.matrix_world.translation;q=sorted(v,key=lambda v:(v-p).length,reverse=True)[:max(1,len(v)//3)];return sum(q,V((0,0,0)))/len(q)
def aimcast(root,n,t):
 o=ep(root,n);p=o.matrix_world.translation.copy();a=palm(root,n)-p;b=V(t)-p
 if a.length>.01 and b.length>.01:o.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
def move(o,p,yaw,f):o.location=p;o.rotation_euler.z=yaw;o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1)
fixes=[(n,B.data.objects['R14.weak sculpt '+n+' Arm'],B.data.objects['DS.weak cloth shoulder '+n+' Arm']) for n in ('Left','Right')]
def tree(o):v,f=exact(o);return BVHTree.FromPolygons(v,f)
def reattach(f):
 T=tree(tor)
 for n,arm,o in fixes:
  A=tree(arm);h=shoulder(n);p=A.find_nearest(h)[0];q=T.find_nearest(p)[0];delta=p-q;mid=(p+q)*.5
  if delta.length<.001:delta=V((1,0,0))
  o.matrix_world=Matrix.Translation(mid)@delta.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((.27,.27,delta.length*.5+.17,1));update();o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1);o.keyframe_insert('scale',frame=f+1)
def grip_sign(f,angles,g):
 p=centre(R);r=Euler(angles,'XYZ');sg.rotation_euler=r;sg.location=p-r.to_matrix()@V((0,0,g));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update();return (p-sg.matrix_world@V((0,0,g))).length
rec={'sign':[]}
# Source family on sidewalk then gate, proper separate silhouettes/front-to-back. Grandpa retains source physically held sign.
for f in range(297,444):
 if f<385:
  a=(f-297)/87;loc=V((180.8-2.05*a,11.5+.75*a,.74));yaw=math.radians(142);son=loc+V((-2.45,3.1,2.02));bro=loc+V((2.60,-.35,2.02));baby=loc+V((2.5,2.28,.53));cy=math.radians(153)
 else:
  a=(f-385)/58;loc=V((182.0-.20*a,7.45-1.25*a,.74));yaw=math.radians(-4);son=loc+V((-5.1,-1.75,2.02));bro=loc+V((-2.85,.15,2.02));baby=loc+V((2.6,-.4,.53));cy=0
 phase=2*math.pi*(f-297)/36;fw,axis=start(f,loc,yaw,0,0,math.radians(2));direction(pb['Left Leg'],V((0,0,-1))+fw*(.19*math.sin(phase)));direction(pb['Right Leg'],V((0,0,-1))-fw*(.19*math.sin(phase)));floor()
 for n,o,sgn in [('Left',L,-1),('Right',R,1)]:
  sh=shoulder(n);aim(pb[n+' Arm'],o,sh+V((0,0,-3.30))+fw*(.22*math.sin(phase)*sgn)+axis*(.06*sgn))
 key();reattach(f)
 move(Son,son,yaw+(.28 if f<385 else .08),f);move(Bro,bro,yaw,f);move(Y,baby,yaw,f);update()
 # Source Son's hand near temple / eyes, the other native arm rests in a natural down gesture.
 p=ep(Son,'Right').matrix_world.translation;fwS=Son.matrix_world.to_quaternion()@V((0,-1,0));rr=Son.matrix_world.to_quaternion()@V((1,0,0));aimcast(Son,'Right',p+fwS*.65-rr*.15+V((0,0,1.85)))
 p=ep(Son,'Left').matrix_world.translation;aimcast(Son,'Left',p+fwS*.15+V((0,0,-1.95)))
 rec['sign'].append({'ordinal':f,'right_palm_pole_center_gap':grip_sign(f,(.13,math.radians(151),cy),1.55)})
# Source side-on ball hit, raise BOTH long arms AFTER actual contact, source head turns right as source scene.
for f in range(444,480):
 u=smooth((f-461)/16);lift=smooth((f-460)/7);yaw=math.radians(90)
 loc=(181.8+.95*u,6.20-.20*u,.74);fw,axis=start(f,loc,yaw,math.radians(18*u),math.radians(-5*u),math.radians(4*u))
 for n,sgn in [('Left',-1),('Right',1)]:direction(pb[n+' Leg'],V((0,0,-1))+fw*(.12*sgn+.32*u*sgn))
 floor()
 if f>=477:D.location.z+=.10+.20*(f-477);update()
 for n,o,sgn in [('Left',L,-1),('Right',R,1)]:
  p=shoulder(n);low=p+V((0,0,-3.30))+fw*.15;high=p+V((.35,.11*sgn,3.8));aim(pb[n+' Arm'],o,low.lerp(high,lift))
 key();reattach(f);rec['sign'].append({'ordinal':f,'right_palm_pole_center_gap':grip_sign(f,(.13,math.radians(151-35*lift),0),1.55+.35*lift)})
 # Keep exact source scene group nearby, with Son foreground partial, Babe beside Dad.
 move(Son,(174.9,3.75,2.76),.12,f);move(Bro,(177.6,6.8,2.76),.12,f);move(Y,(183.95,4.65,1.27),.12,f)
# Compute actual ball collision at precise source 461 from real evaluated upper-back surface. Physical rebound left/down, not through torso.
s.frame_set(462);update();test=D.location+V((-5.5,-.40,6.15));q=tree(tor).find_nearest(test)[0];radius=ball.dimensions.x*.5;hit=q+V((-radius*.97,0,0));rec['ball_contact']={'ordinal':461,'radius':radius,'actual_torso_contact':list(q),'ball_center':list(hit)}
for f in range(385,480):
 s.frame_set(f+1)
 if f<=424:p=V((164.0,5.75,1.1))
 elif f<=443:
  t=(f-425)/18;p=V((166.8,5.75,1.8)).lerp(hit+V((-3.8,0,.55)),t);p.z+=.80*math.sin(math.pi*t)
 elif f<=461:
  t=(f-443)/18;p=(hit+V((-3.8,0,.55))).lerp(hit,t);p.z+=.26*math.sin(math.pi*t)
 else:
  t=(f-461)/18;p=hit+V((-4.0*t,-.22*t,-5.1*t));p.z=max(radius+.04,p.z)
 ball.location=p;ball.rotation_euler=(.08*(f-385),.03*(f-385),.12*(f-385));ball.keyframe_insert('location',frame=f+1);ball.keyframe_insert('rotation_euler',frame=f+1)
# Reuse source existing actual hedge landing native motion accelerated to observed g497 arrival, no new skeleton.
for f,(p,r,bones) in old.items():
 s.frame_set(f+1);D.location=p;D.rotation_euler=r
 for n,(q,loc) in bones.items():pb[n].rotation_quaternion=q;pb[n].location=loc;pb[n].keyframe_insert('location',frame=f+1)
 update();key();reattach(f);a=smooth((f-480)/17);rec['sign'].append({'ordinal':f,'right_palm_pole_center_gap':grip_sign(f,(.18*a-.32*(1-a),math.radians(116*(1-a)+5*a),.05*a),1.90*(1-a)+.32*a)})
 move(Y,(183.2,4.7,1.27),math.radians(13),f)
# Source shot cameras, no old bench occlusion. Gate introduction both pillars, side hit, full wide flight and hedge.
keys=[]
p0,r0,m0=fit(297,48,5,.47,.36,.48,34);p1,r1,m1=fit(384,48,5,.48,.36,.48,34);keys +=[(297,p0,r0,m0),(384,p1,r1,m1)]
p0,r0,m0=fit(385,-90,7,.34,.65,.45,34);p1,r1,m1=fit(443,-90,7,.39,.65,.45,34);keys +=[(385,p0,r0,m0),(443,p1,r1,m1)]
p0,r0,m0=fit(444,-92,4,.89,.55,.57,31);p1,r1,m1=fit(479,-92,4,.89,.55,.57,31);keys +=[(444,p0,r0,m0),(479,p1,r1,m1)]
# Source g480–536 wide camera fixed relative to gate and physical catch-bush. Flight stays readable inside actual scenery.
p=V((185.5,-20.0,8.4));r=(V((187.8,4.15,5.55))-p).to_track_quat('-Z','Y').to_euler();keys +=[(480,p,r,34),(536,p,r,34)]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if 298<=p.co.x<=537:fc.keyframe_points.remove(p)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for p in list(fc.keyframe_points)[::-1]:
   if 298<=p.co.x<=537:fc.keyframe_points.remove(p)
for f,p,r,m in keys:C.location=p;C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for p in fc.keyframe_points:
   if 298<=p.co.x<=537:p.interpolation='LINEAR'
s.frame_set(322);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R15_S02.blend'),compress=True,relative_remap=False);(P/'qa/R15_S02_source_contact.json').write_text(json.dumps(rec,indent=2))
