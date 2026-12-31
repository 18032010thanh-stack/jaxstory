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

# R16E: source shield beat is a stationary Brother, never the kicker. Keep original R6 actors and physical props.
# Only g537..860. All earlier accepted native picture receipts remain frozen.
def mtl(n,c,r=.85):
 m=B.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Specular IOR Level'].default_value=.035;return m
def tube(n,a,b,r,mat):
 a=V(a);b=V(b);v=b-a;B.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=v.length,location=(a+b)/2);o=B.context.object;o.name=n;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.data.materials.append(mat);return o
# Source rigid tubular goal & physical square net aperture, not low fence.
net=mtl('R16E source goal pale blue net',(.54,.69,.74));metal=mtl('R16E source pale goal metal',(.49,.66,.72),.64)
for o in list(B.data.objects):
 if o.name.startswith('DS.goal '):
  o.location.y-=.75
  for i in range(len(o.material_slots)):o.material_slots[i].link='OBJECT';o.material_slots[i].material=net
# Actual visible deep rectangular goal mouth left of stationary Brother.
x0,x1,y0,y1,H=166.55,172.05,5.05,6.75,4.05
for x in (x0,x1):
 tube('R16E goal front post',(x,y0,.06),(x,y0,H),.105,metal)
 tube('R16E goal rear foot',(x,y0,.06),(x,y1,.06),.095,metal)
 tube('R16E goal upper rear side',(x,y0,H),(x,y1,3.76),.09,metal)
 tube('R16E goal rear upright',(x,y1,.06),(x,y1,3.76),.075,metal)
 for k in range(1,8):
  z=.47*k;tube('R16E goal side net horizontal',(x,y0,z),(x,y1,z*.935),.022,net)
 for k in range(1,5):
  y=y0+(y1-y0)*k/5;tube('R16E goal side net vertical',(x,y,.08),(x,y,H-(y-y0)*.17),.021,net)
tube('R16E goal top crossbar',(x0,y0,H),(x1,y0,H),.105,metal)
tube('R16E goal rear crossbar',(x0,y1,3.76),(x1,y1,3.76),.084,metal)
tube('R16E goal rear floor crossbar',(x0,y1,.07),(x1,y1,.07),.084,metal)
for k in range(1,13):
 x=x0+(x1-x0)*k/13;tube('R16E goal roof net',(x,y0,H),(x,y1,3.76),.019,net)
# No need to alter the mapped T1 set or frozen QR frames. Local surface correction for source S03.
m=B.data.materials['R14 source-compatible tiled original grass'];hsv=m.node_tree.nodes['Hue/Saturation/Value']
for name,old,new in [('Hue',.5,.545),('Saturation',1.28,1.05),('Value',.78,.53)]:
 i=hsv.inputs[name]
 for g,v in ((536,old),(537,new),(860,new),(861,old)):i.default_value=v;i.keyframe_insert('default_value',frame=g+1)
m=B.data.materials['DS.walkway'];i=m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
for g,v in ((536,(.66,.60,.48,1)),(537,(.50,.54,.58,1)),(860,(.50,.54,.58,1)),(861,(.66,.60,.48,1))):i.default_value=v;i.keyframe_insert('default_value',frame=g+1)
# Source near-black stays isolated. Tan skin-only local neutral color after donor image, not global brightness/gamma.
for m in set([B.data.objects['Brother | Head'].active_material,B.data.objects['Brother | Left Arm'].active_material,B.data.objects['Brother | Right Arm'].active_material]):
 b=m.node_tree.nodes['Principled BSDF'];i=b.inputs['Base Color']
 if i.is_linked:
  nt=m.node_tree;orig=i.links[0].from_socket
  q=nt.nodes.new('ShaderNodeMixRGB');q.name='R16E local tan skin reference neutral';q.blend_type='MULTIPLY';q.inputs[0].default_value=1;q.inputs[2].default_value=(.74,.69,.86,1);nt.links.new(orig,q.inputs[1]);nt.links.new(q.outputs[0],i)
# Local front hair fringe only, same native swept hair mesh/donor and unchanged attachment/rest rig. Expose source eyebrows.
for o in Bro.children_recursive:
 if o.type=='MESH' and 'tight swept crop' in o.name:
  o.data=o.data.copy()
  for v in o.data.vertices:
   front=smooth((-v.co.y-.26)/.27);v.co.z+=front*max(0,.175-v.co.z)
# Previously sourced four local lamps slightly cool, correct source tan light/white without modifying garment luminance globally.
for n in ('R16 source near shield daylight','R16 source goal daylight','R16 source side shield daylight','R16 source mouth daylight'):
 B.data.lights[n].color=(.96,.98,1)
# Source first shield arms actually spread outward at shoulder level, still walks naturally.
for g in range(567,608):
 s.frame_set(g+1);fwd=Bro.matrix_world.to_quaternion()@V((0,-1,0));rr=Bro.matrix_world.to_quaternion()@V((1,0,0))
 for n,sgn in [('Left',-1),('Right',1)]:
  p=ep(Bro,n+' Arm').matrix_world.translation;aimcast(Bro,n,p+rr*(sgn*1.85)+fwd*.26+V((0,0,.30)))
# Exact source g608..678: no kick action. Incoming balls genuinely touch Brother's torso/forearm, then deflect.
for g in list(range(608,679))+list(range(795,861)):
 s.frame_set(g+1);move(Bro,(173.10,6.15,2.70),math.radians(55 if g<679 else 24),g);leg(Bro,'Left',0);leg(Bro,'Right',0);ground_cast(Bro,g);arm_low(Bro);expr('Brother',98 if g<679 else 20,g)
 move(K,(0,-80,-34.0),0,g)
# Five actual source ball events from decoded 1-frame crop: 622,641,650,662,674. Glancing impact has true normal reversal.
copies=[B.data.objects['R16 source football '+str(j)] for j in range(5)];stationary=copies[-1];a=ball
fifth=B.data.objects.new('R16E fifth real deflected ball',None);s.collection.objects.link(fifth);fifth.scale=copies[0].scale.copy()
for x in copies[0].children:
 q=x.copy();q.data=x.data;q.animation_data_clear();q.parent=fifth;q.matrix_parent_inverse=x.matrix_parent_inverse.copy();q.matrix_basis=x.matrix_basis.copy();q.name='R16E fifth | '+x.name;s.collection.objects.link(q)
actors=copies[:4]+[fifth]
bmesh=next(o for o in actors[0].children if 'ball leather' in o.name);s.frame_set(623);update();rad=bmesh.dimensions.x*.5
hits=[622,641,650,662,674];dirs=[1,1,-1,1,-1];targets={};torso=B.data.objects['Brother | Torso'];rec={}
for j,g in enumerate(hits):
 s.frame_set(g+1);update();fw=Bro.matrix_world.to_quaternion()@V((0,-1,0));rr=Bro.matrix_world.to_quaternion()@V((1,0,0));mid=cent(torso)+V((0,0,[-.25,.05,.14,.1,.18][j]));surf=tree(torso).find_nearest(mid+fw*3)[0];hit=surf+fw*(rad*.94);targets[j]=(hit,fw,rr);rec[str(g)]={'surface':list(surf),'centre':list(hit),'radius':rad,'direction':dirs[j]}
def bp(o,g,p,t=0):
 o.location=p;o.rotation_mode='XYZ';o.rotation_euler=(t*.09,t*.06,t*.16);o.keyframe_insert('location',frame=g+1);o.keyframe_insert('rotation_euler',frame=g+1)
for g in range(537,861):
 s.frame_set(g+1)
 for j,o in enumerate(actors):
  p=V((0,-90,-34))
  if 608<=g<=678:
   hit,fw,rr=targets[j];t=g-hits[j];sign=dirs[j]
   if -8<=t<=0:
    u=(t+8)/8;p=(hit+fw*3.7-rr*sign*7.5+V((0,0,-.5))).lerp(hit,u)
   elif 0<t<=10:
    u=t/10;p=hit+fw*(3.8*u)+rr*(sign*8*u)+V((0,0,.48*math.sin(math.pi*u)-.40*u))
  bp(o,g,p,g-hits[j])
 if 608<=g<=678 or 795<=g<=860:
  p=V((171.0,4.15,rad+.04)) if g>=795 else V((172.32,4.72,rad+.045));bp(stationary,g,p,0)
# The source catch begins with open arms, ball descends then contact. Real palms below eye-line and visible small ball.
hd=B.data.objects['Brother | Head'];raw={}
for g in range(728,795):
 s.frame_set(g+1);update();q=ball.location.copy();raw[g]=(q,ball.scale.copy())
for g in range(728,795):
 s.frame_set(g+1);update();head=cent(hd);fw=Bro.matrix_world.to_quaternion()@V((0,-1,0));rr=Bro.matrix_world.to_quaternion()@V((1,0,0));p,sc=raw[g]
 if g<771:
  # Real sphere is lowered by .16 only after descent; actual face remains behind and eyes above.
  p.z-=.16*smooth((g-735)/7);bp(ball,g,p,g*.07)
  u=smooth((g-728)/14);diam=next(o for o in ball.children if 'ball leather' in o.name).dimensions.x;ra=diam/2
  for n,sgn in [('Left',-1),('Right',1)]:
   sh=ep(Bro,n+' Arm').matrix_world.translation;opened=sh+rr*(sgn*1.76)+fw*.30+V((0,0,.19))
   target=p+rr*(sgn*(ra*.68+.20))+fw*.06+V((0,0,-.29));aimcast(Bro,n,opened.lerp(target,u))
 else:
  a=smooth((g-782)/12)
  for n,sgn in [('Left',-1),('Right',1)]:
   sh=ep(Bro,n+' Arm').matrix_world.translation;near=head+fw*.40+rr*(sgn*.36)+V((0,0,-.64));aimcast(Bro,n,near.lerp(sh+V((0,0,-1.85)),a))
 # The actual sign is face-on behind Brother as source. Rotate whole board/pole rigidly about Dad's actual left palm.
 hand=centre(L);delta=math.radians(-74)-sg.rotation_euler.z;m=Matrix.Rotation(delta,3,'Z');sg.location=hand+m@(sg.location-hand);sg.rotation_euler=(m@sg.rotation_euler.to_matrix()).to_euler();sg.keyframe_insert('location',frame=g+1);sg.keyframe_insert('rotation_euler',frame=g+1)
# Dad late reappearance remains far-right, not blocking the stationary shield. Preserve left-palm pole contact, move both rigidly.
for g in range(821,861):
 s.frame_set(g+1);u=smooth((g-821)/30);d=V((1.3*u,.9*u,0));D.location+=d;sg.location+=d;D.keyframe_insert('location',frame=g+1);sg.keyframe_insert('location',frame=g+1)
# Source medium shots: full incoming/rebound top margin; actual face and BACK OFF behind. Wide path diagonal and deep goal.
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
p0,r0,m0=fitactor(537,Bro,-55,6,.51,.43,.56,25);p1,r1,m1=fitactor(567,Bro,-65,6,.53,.42,.57,25);keys +=[(537,p0,r0,m0),(567,p1,r1,m1),(607,p1,r1,m1)]
p,r,m=fitactor(641,Bro,-45,11,.245,.59,.38,20);keys +=[(608,p,r,m),(678,p,r,m)]
p,r,m=fitactor(703,Bro,147,4,.50,.45,.685,22);keys +=[(679,p,r,m),(727,p,r,m)]
p,r,m=fitactor(752,Bro,-156,4,.57,.50,.59,25);keys +=[(728,p,r,m),(794,p,r,m)]
p,r,m=fitactor(819,Bro,-45,11,.23,.60,.38,20);keys +=[(795,p,r,m),(860,p,r,m)]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if 538<=p.co.x<=861:fc.keyframe_points.remove(p)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for p in list(fc.keyframe_points)[::-1]:
   if 538<=p.co.x<=861:fc.keyframe_points.remove(p)
for g,p,r,m in keys:C.location=p;C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=g+1);C.keyframe_insert('rotation_euler',frame=g+1);C.data.keyframe_insert('lens',frame=g+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for p in fc.keyframe_points:
   if 538<=p.co.x<=861:p.interpolation='LINEAR'
(P/'qa/R16E_source_actual_body_impacts.json').write_text(json.dumps(rec,indent=2))
s.frame_set(562);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R16E_S03.blend'),compress=True,relative_remap=False)
