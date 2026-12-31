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
# Preserve exact source head planted/left palm sign and weak visible sculpt state through Brother shield; no actor redesign.
s.frame_set(537);update();frozen=(D.location.copy(),D.rotation_euler.copy(),{p.name:(p.rotation_quaternion.copy(),p.location.copy()) for p in pb},sg.location.copy(),sg.rotation_euler.copy())
hedges=[o for o in B.data.objects if o.name.startswith('DS.grounded catch hedge.')];hedge_state=[(o,o.location.copy(),o.scale.copy()) for o in hedges]
for o,p,sc in hedge_state:
 for f in [537,607,678,727,794,860]:
  o.location=p;o.scale=sc;o.hide_render=False;o.keyframe_insert('location',frame=f+1);o.keyframe_insert('scale',frame=f+1);o.keyframe_insert('hide_render',frame=f+1)
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:
   if 538<=k.co.x<=861:k.interpolation='CONSTANT'
for name in ['Torso','Left Arm','Right Arm']:
 o=B.data.objects['R14.weak sculpt '+name];k=o.data.shape_keys.key_blocks['R15 S02 source visible sculpt'];val=1 if name=='Torso' else .65
 for f,x in [(538,val),(861,val),(862,0)]:k.value=x;k.keyframe_insert('value',frame=f)
 for fc in o.data.shape_keys.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='CONSTANT'
# Approved source block texture actual front 'don't make me mad' is already on Brother; suppress wrong auxiliary decals only this scene.
for o in Bro.children_recursive:
 if o.type=='FONT' and o.name.startswith('R14.'):
  for f,h in [(537,False),(538,True),(861,True),(862,False)]:o.hide_render=h;o.keyframe_insert('hide_render',frame=f)
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
def mat(n,c,r=.92):
 m=B.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(*c,1);q.inputs['Specular IOR Level'].default_value=.025;q.inputs['Roughness'].default_value=r;return m
blackhair=mat('R16 source deep black hair',(.0011,.00105,.0012),.55)
for root in [Bro,K]:
 for o in root.children_recursive:
  if o.type=='MESH' and ('hair' in o.name.lower() or 'crop' in o.name.lower() or 'curl' in o.name.lower()):
   for slot in o.material_slots:slot.link='OBJECT';slot.material=blackhair
m=B.data.objects['Son | Left Arm'].active_material
for n in ['Student Blond | Left Arm','Student Blond | Right Arm']:o=B.data.objects[n];o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
# Source goal is left of gate pillar with actual kicker to the right, not inside net.
for o in B.data.objects:
 if o.name.startswith('DS.goal '):o.location.x-=3.2
# Original actual source mountain/park trees copied to south horizon behind source medium shield camera.
for o in list(B.data.objects):
 if o.name.startswith('R14 low layered mountain') and o.type=='MESH':q=o.copy();q.data=o.data;q.name='R16 source southern ridge '+o.name;s.collection.objects.link(q);q.location.y-=190
 if o.name.startswith('R14.fir ') and 145<o.location.x<212 and 28<o.location.y<42:
  q=o.copy();q.data=o.data;q.name='R16 source south closer conifer '+o.name;s.collection.objects.link(q);q.location.y=-13.5-(o.location.y-30)*1.05
# Existing approved T1 neighborhood excerpt, source green/red houses remain real physical background. No reference pixels.
# Source local neutral fill at actual source actors/camera, only S03; previous scene raw remains untouched.
def light(n,p,q,energy,size,spans):
 d=B.data.lights.new(n,'AREA');d.shape='DISK';d.size=size;d.color=(1,.96,.90);o=B.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(V(q)-o.location).to_track_quat('-Z','Y').to_euler()
 for lo,hi in spans:
  for f,e in [(1,0),(lo,0),(lo+1,energy),(hi+1,energy),(hi+2,0),(2916,0)]:d.energy=e;d.keyframe_insert('energy',frame=f)
 for fc in d.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
light('R16 source near shield daylight',(181,-4.5,7.5),(184,1.0,3.0),950,9,[(537,607)])
light('R16 source goal daylight',(173,-3,7.5),(173,6,3),1200,11,[(608,678),(795,860)])
light('R16 source side shield daylight',(183.4,4.5,6.1),(185.2,-.4,3.2),650,7,[(679,727)])
light('R16 source mouth daylight',(184.6,-5.9,6.0),(185.2,-.4,3.5),700,7,[(728,794)])
# Exact source screen protection/stance. Existing block pivot quaternion keys, no replacement.
for f in range(537,795):
 s.frame_set(f+1);D.location=frozen[0];D.rotation_euler=frozen[1]
 for n,(q,l) in frozen[2].items():pb[n].rotation_quaternion=q;pb[n].location=l;pb[n].keyframe_insert('location',frame=f+1)
 key();sg.location=frozen[3];sg.rotation_euler=frozen[4];sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update()
 if f<567:
  u=smooth((f-537)/29);p=V((178.2,3.08,2.76)).lerp(V((185.2,-.40,2.76)),u);yaw=math.radians(78)* (1-smooth((f-561)/6));move(Bro,p,yaw,f)
  wave=math.sin((f-537)*.33);leg(Bro,'Left',-27*wave);leg(Bro,'Right',27*wave);ground_cast(Bro,f)
  if f<544:
   q=cent(B.data.objects['Brother | Head']);rr=Bro.matrix_world.to_quaternion()@V((1,0,0));fw=Bro.matrix_world.to_quaternion()@V((0,-1,0))
   aimcast(Bro,'Left',q-rr*.65+fw*.36+V((0,0,.12)));aimcast(Bro,'Right',q+rr*.65+fw*.36+V((0,0,.12)));expr('Brother',20,f)
  else:
   arm_low(Bro);fw=Bro.matrix_world.to_quaternion()@V((0,-1,0));p=ep(Bro,'Right Arm').matrix_world.translation;aimcast(Bro,'Right',p+fw*.9+V((0,0,-1.6)));expr('Brother',16,f)
 elif f<679:
  move(Bro,(185.2,-.40,2.76),0,f);leg(Bro,'Left',0);leg(Bro,'Right',0);ground_cast(Bro,f);arms_out(Bro);expr('Brother',116,f)
 elif f<728:
  move(Bro,(185.2,-.40,2.76),math.radians(-90),f);leg(Bro,'Left',0);leg(Bro,'Right',0);ground_cast(Bro,f);arms_out(Bro);expr('Brother',98,f)
 else:
  move(Bro,(185.2,-.40,2.76),0,f);leg(Bro,'Left',0);leg(Bro,'Right',0);ground_cast(Bro,f);expr('Brother',116 if f<742 else (121 if f<789 else 5),f)
 if f<=567:
  a=smooth((f-537)/29);move(Y,(183.2+5.4*a,4.70-.58*a,1.27),.33,f)
 else:move(Y,(0,-80,-34.73),0,f)
 if f<=547:move(Son,(175.9-.8*smooth((f-537)/10),2.65,2.76),.12,f)
 else:move(Son,(0,-80,-33.24),0,f)
# Source repeated soccer kicks in actual wide source view. Four native copies plus one ground ball, all actual physical geometry.
def copy_ball(n):
 o=B.data.objects.new(n,None);s.collection.objects.link(o);o.scale=ball.scale.copy()
 for src in ball.children:
  q=src.copy();q.data=src.data;q.animation_data_clear();q.parent=o;q.matrix_parent_inverse=src.matrix_parent_inverse.copy();q.location=src.location.copy();q.rotation_euler=src.rotation_euler.copy();q.scale=src.scale.copy();q.name=n+' | '+src.name;s.collection.objects.link(q)
 return o
# Source actual size from approved S02 stays same in S03 before eating.
s.frame_set(538);base_scale=ball.scale.copy()*1.35
for f,x in [(537,1),(860,1),(861,1/1.35)]:ball.scale=base_scale*x;ball.keyframe_insert('scale',frame=f+1)
copies=[copy_ball('R16 source football %d'%j) for j in range(5)]
for o in copies:o.scale=base_scale.copy()
rad=.83*base_scale.x
for o in [ball,*copies]:o.rotation_mode='XYZ'
def bp(o,f,p,rot=0):
 o.location=p;o.rotation_euler=(rot*.11,rot*.04,rot*.13);o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1)
kick=[614,632,650,667];contacts={}
for f in range(608,679):
 s.frame_set(f+1);move(K,(173.10,6.15,2.70),math.radians(73),f);amp=sum(50*math.exp(-((f-g)/3.2)**2) for g in kick);leg(K,'Right',-amp);leg(K,'Left',4);ground_cast(K,f);arm_low(K);expr('Player',16,f)
 if f in kick:
  foot=B.data.objects['Student Blond | Right Leg'];fw=K.matrix_world.to_quaternion()@V((0,-1,0));v=mesh(foot);q0=sorted(v,key=lambda z:z.z)[:max(1,len(v)//5)];q=sum(q0,V())/len(q0);surface=tree(foot).find_nearest(q+fw*3)[0];contacts[f]=surface+fw*(rad*.93)
rec={'kick_contacts':{str(f):list(p) for f,p in contacts.items()},'mouth':[]}
for f in range(537,861):
 s.frame_set(f+1)
 for i,o in enumerate(copies):
  p=V((0,-90,-34))
  if i==4 and (608<=f<=678 or 795<=f<=860):p=V((168.4,5.20,rad+.055))
  elif i<4 and 608<=f<=678:
   g=kick[i];t=f-g;c=contacts[g]
   if -5<=t<=0:p=V((c.x-.14,c.y+.12,rad+.05)).lerp(c,smooth((t+5)/5))
   elif 0<t<=11:
    z=t/11;p=c.lerp(V((182.2,3.3,4.2)),z)+V((0,0,1.6*math.sin(math.pi*z)))
   elif 11<t<=25:
    z=(t-11)/14;p=V((182.2,3.3,4.2)).lerp(V((166.6,4.7,rad+.04)),z)+V((0,0,1.2*math.sin(math.pi*z)))
  bp(o,f,p,f-g if i<4 and 608<=f<=678 else f*.02)
 if f<=607:bp(ball,f,(178.8,1.70,rad+.06),0)
 elif f<=678:bp(ball,f,(0,-90,-34))
# TRUE source bounce from Brother's face/head g691, then up and back down before catch.
hd=B.data.objects['Brother | Head'];s.frame_set(692);update();fw=Bro.matrix_world.to_quaternion()@V((0,-1,0));q=tree(hd).find_nearest(cent(hd)+fw*4+V((0,0,.05)))[0];hit=q+fw*(rad*.95);rec['head_contact']={'ordinal':691,'actual_head_surface':list(q),'ball_center':list(hit),'radius':rad}
for f in range(679,728):
 s.frame_set(f+1)
 if f<=691:
  t=(f-679)/12;p=(hit+fw*3.1+V((0,0,-.65))).lerp(hit,t)
 else:
  t=(f-691)/36;p=hit+V((.12*t,.05*t,3.8*math.sin(math.pi*t)+.83*t))
 bp(ball,f,p,f*.05)
# Source turns and actually catches the descending ball between both native palms; the 3D ball shrinks at real mouth.
for f in range(728,795):
 s.frame_set(f+1);update();head=cent(hd);fw=Bro.matrix_world.to_quaternion()@V((0,-1,0));rr=Bro.matrix_world.to_quaternion()@V((1,0,0));a=smooth((f-728)/14);eat=smooth((f-748)/20);size=max(.035,1-.95*eat)
 mouth=head+V((0,0,-.27));q=tree(hd).find_nearest(mouth+fw*3)[0];desired=q+fw*(rad*size*.92+.17*(1-eat));p=(head+fw*.55+V((0,0,1.5))).lerp(desired,a)
 if f<771:
  ball.scale=base_scale*size;ball.keyframe_insert('scale',frame=f+1);bp(ball,f,p,f*.07)
  # Source palms open for descent then close to lips as ball becomes smaller.
  for n,sgn in [('Left',-1),('Right',1)]:
   off=(rad*size*.65+.18);target=p+rr*(sgn*off)+fw*.06+V((0,0,-.13));aimcast(Bro,n,target)
  rec['mouth'].append({'ordinal':f,'ball_scale_relative':size,'left_palm_center_distance':(palm(Bro,'Left')-p).length,'right_palm_center_distance':(palm(Bro,'Right')-p).length,'ball_center_to_actual_lip':(p-q).length})
 else:
  bp(ball,f,(0,-90,-34));b=smooth((f-786)/8)
  for n,sgn in [('Left',-1),('Right',1)]:
   sh=ep(Bro,n+' Arm').matrix_world.translation;near=mouth+fw*.43+rr*(sgn*.32);aimcast(Bro,n,near.lerp(sh+V((0,0,-1.80)),b))
# Source two small classmates as background only: duplicate authorized native block student hierarchy (no new hero rig).
def copy_student(source,n,shirt,legs,hairc,p):
 old=[source]+list(source.children_recursive);mp={}
 for x in old:
  o=x.copy();o.animation_data_clear();o.name=n+' | '+x.name;s.collection.objects.link(o);mp[x]=o
 for x,o in mp.items():
  if x.parent in mp:o.parent=mp[x.parent];o.matrix_parent_inverse=x.matrix_parent_inverse.copy();o.matrix_basis=x.matrix_basis.copy()
  if o.type=='MESH':
   if 'sports trim' in x.name.lower():o.hide_render=True;continue
   m=shirt if ('Torso' in x.name or 'Arm' in x.name) else legs if 'Leg' in x.name else hairc if 'hair' in x.name.lower() else None
   if m:
    for z in o.material_slots:z.link='OBJECT';z.material=m
 root=mp[source];root.location=(0,-80,-34)
 for f in [1,795,796,861,862,2916]:
  root.location=p if 796<=f<=861 else (0,-80,-34);root.rotation_euler.z=.11;root.keyframe_insert('location',frame=f);root.keyframe_insert('rotation_euler',frame=f)
 return root
red=mat('R16 source red classmate shirt',(.62,.015,.012));blue=mat('R16 source blue plaid classmate',(.025,.11,.50));lightblue=mat('R16 source pale student trousers',(.21,.45,.78));darkpants=mat('R16 source dark student trousers',(.008,.012,.025));blond=mat('R16 source blond background hair',(.57,.37,.035))
nt=blue.node_tree;n=nt.nodes['Principled BSDF'];tc=nt.nodes.new('ShaderNodeTexCoord');ck=nt.nodes.new('ShaderNodeTexChecker');ck.inputs['Scale'].default_value=5;ck.inputs['Color1'].default_value=(.018,.045,.20,1);ck.inputs['Color2'].default_value=(.12,.31,.72,1);nt.links.new(tc.outputs['Generated'],ck.inputs[0]);nt.links.new(ck.outputs['Color'],n.inputs['Base Color'])
copy_student(K,'R16 source red classmate',red,darkpants,blackhair,(165.3,6.3,2.70));copy_student(Vendor,'R16 source blue classmate',blue,lightblue,blond,(167.05,6.50,2.67))
# Threat stopped: kicker shocked, Brother exits right then weak Dad returns from bush WITH same physically carried sign.
for f in range(795,861):
 s.frame_set(f+1);move(K,(173.10,6.15,2.70),.12,f);leg(K,'Left',0);leg(K,'Right',0);ground_cast(K,f);arm_low(K);p=ep(K,'Right Arm').matrix_world.translation;aimcast(K,'Right',p+V((.3,-.6,1.6)));expr('Player',20,f)
 move(Bro,(186.0+3*smooth((f-795)/8),-.4,2.76) if f<804 else (0,-80,-33.24),math.radians(90),f)
 move(Y,(0,-80,-34.73),0,f);move(Son,(0,-80,-33.24),0,f)
 # Source Dad upright only appears near far right of goal shot at 844+, transition out of view preserves native root.
 if f<821:
  u=smooth((f-795)/26);D.location=frozen[0].lerp(V((187.8,3.4,.74)),u);D.rotation_euler=frozen[1].to_quaternion().slerp(Euler((0,0,math.radians(-90)),'XYZ').to_quaternion(),u).to_euler()
  for n,(q,l) in frozen[2].items():pb[n].rotation_quaternion=q.slerp(Quaternion((1,0,0,0)),u);pb[n].location=l*(1-u);pb[n].keyframe_insert('location',frame=f+1)
  update();key()
 else:
  a=smooth((f-843)/17);fw,axis=start(f,(187.8-6.55*a,3.4,.74),math.radians(-90),0,0,0);wave=.23*math.sin((f-843)*.30)
  direction(pb['Left Leg'],V((0,0,-1))+fw*wave);direction(pb['Right Leg'],V((0,0,-1))-fw*wave);floor()
  aim(pb['Left Arm'],L,shoulder('Left')+fw*2.3+V((0,0,1.4)));aim(pb['Right Arm'],R,shoulder('Right')+V((0,0,-3.0)));key()
 p=centre(L);a=smooth((f-795)/26);r=Euler((.10,-.22*a,.08*a),'XYZ');sg.rotation_euler=r;sg.location=p-r.to_matrix()@V((0,0,1.55*a+.50*(1-a)));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);expr('Dad',16,f)
# Source camera framing exact cut boundaries; uses real evaluated native actor geometry, not source-pixel overlays.
def bounds(root):
 d=B.context.evaluated_depsgraph_get();v=[]
 for o in root.children_recursive:
  if o.type=='MESH' and not o.hide_render:
   e=o.evaluated_get(d);v.extend(e.matrix_world@V(c) for c in e.bound_box)
 return v
def fitactor(f,root,az,el,h,x,y,foc):
 s.frame_set(f+1);update();q=bounds(root);mid=V([(min(p[k] for p in q)+max(p[k] for p in q))/2 for k in range(3)]);a,e=map(math.radians,(az,el));dv=V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)));rot=(-dv).to_track_quat('-Z','Y');rt=rot@V((1,0,0));up=rot@V((0,1,0));lens=foc/36;dist=max(3,(max(up.dot(p) for p in q)-min(up.dot(p) for p in q))*lens/h);shift=V()
 for i in range(8):
  org=mid+dv*dist+shift;pr=[]
  for p in q:
   t=p-org;z=-t.dot(dv);pr.append((.5+t.dot(rt)*lens*1.7777778/z,.5-t.dot(up)*lens/z))
  l,r,t,b=min(v[0] for v in pr),max(v[0] for v in pr),min(v[1] for v in pr),max(v[1] for v in pr);dist*=max(.6,min(1.5,(b-t)/h));unit=dist/lens;shift+=rt*((l+r)/2-x)*unit*.5625*.9+up*(y-(t+b)/2)*unit*.9
 return org,rot.to_euler(),foc
keys=[]
p0,r0,m0=fitactor(537,Bro,-91,6,.65,.47,.55,27);p1,r1,m1=fitactor(567,Bro,-91,6,.65,.47,.55,27);keys +=[(537,p0,r0,m0),(567,p1,r1,m1),(607,p1,r1,m1)]
p,r,m=fitactor(632,K,-90,5,.24,.65,.41,31);keys +=[(608,p,r,m),(678,p,r,m)]
p,r,m=fitactor(703,Bro,115,4,.64,.45,.58,24);keys +=[(679,p,r,m),(727,p,r,m)]
p,r,m=fitactor(752,Bro,-90,5,.67,.50,.58,28);keys +=[(728,p,r,m),(794,p,r,m)]
p,r,m=fitactor(819,K,-90,5,.23,.64,.41,29);keys +=[(795,p,r,m),(860,p,r,m)]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if 538<=p.co.x<=861:fc.keyframe_points.remove(p)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for p in list(fc.keyframe_points)[::-1]:
   if 538<=p.co.x<=861:fc.keyframe_points.remove(p)
for f,p,r,m in keys:C.location=p;C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for p in fc.keyframe_points:
   if 538<=p.co.x<=861:p.interpolation='LINEAR'
# Native source face atlas expression changes are discrete, not interpolating texture cells.
for name in ['Brother','Player','Dad']:
 m=B.data.materials['DS.Native Misc '+name]
 if m.node_tree.animation_data:
  for fc in m.node_tree.animation_data.action.fcurves:
   for p in fc.keyframe_points:
    if 538<=p.co.x<=861:p.interpolation='CONSTANT'
s.frame_set(562);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R16_S03.blend'),compress=True,relative_remap=False);(P/'qa/R16_S03_source_contact.json').write_text(json.dumps(rec,indent=2))
