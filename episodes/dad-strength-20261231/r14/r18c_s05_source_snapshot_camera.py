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

M=B.data.objects['Mom'];Yarm=B.data.objects['Baby | Right Arm'];Yhead=B.data.objects['Baby | Head']
# Snapshot original sparse transforms before changing keys: NEVER recursively accumulate translation on interpolated frames.
ystate={};mrot={}
for g in range(1227,1482):
 s.frame_set(g+1);ystate[g]=(Y.location.copy(),Y.rotation_euler.copy(),sg.location.copy(),sg.rotation_euler.to_quaternion());mrot[g]=M.rotation_euler.copy()
def co(a,b):av,af=geo(a);bv,bf=geo(b);return len(BVHTree.FromPolygons(av,af).overlap(BVHTree.FromPolygons(bv,bf)))
def s_key(g,p,q):
 sg.location=p;sg.rotation_euler=q.to_euler();sg.keyframe_insert('location',frame=g+1);sg.keyframe_insert('rotation_euler',frame=g+1);update()
# Source opening: Baby stands clearly left of Dad's feet, then reaches actual transfer (already verified g1255).
for g in range(1227,1255):
 s.frame_set(g+1);u=1-smooth((g-1243)/12);a,b,_,_=ystate[g];Y.location=a+V((-2.05*u,0,0));Y.rotation_euler=b;Y.rotation_euler.z+=math.radians(75)*u;Y.keyframe_insert('location',frame=g+1);Y.keyframe_insert('rotation_euler',frame=g+1)
# After Dad releases at1261, physically translate/rotate Baby and same carried sign rigidly toward source visible position.
# This preserves genuine grip exactly; no swing at woman and no new contact.
for g in range(1262,1482):
 s.frame_set(g+1);u=smooth((g-1261)/20);d=V((-2.25*u,0,0));old,oldrot,p,q=ystate[g]
 a=math.radians(75)*u if g<1329 else 0;r=Matrix.Rotation(a,3,'Z');Y.location=old+d;Y.rotation_euler=oldrot;Y.rotation_euler.z+=a;Y.keyframe_insert('location',frame=g+1);Y.keyframe_insert('rotation_euler',frame=g+1);s_key(g,Y.location+r@(p-old),r.to_quaternion()@q)
# Source early over-shoulder woman is RIGHT foreground, not blocking Baby. Source cut1329 later returns to original left stage.
for g in (1227,1244,1260,1281,1328):
 s.frame_set(g+1);move(M,(185.4,-3.3,3.05),math.radians(-142),g);ground_cast(M,g);arm_low(M)
# Vocal rings stay centered actual Baby face after rigid translation, never sign strike.
for o in B.data.objects:
 if o.name.startswith('R18 actual vocal ring'):o.location.x-=2.25
# Remove source earlier moving background actors when not in source frame; keep actual source flight spectators.
for n in ('Son','Brother'):
 o=B.data.objects[n]
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   if fc.data_path in ('location','rotation_euler'):
    for q in list(fc.keyframe_points)[::-1]:
     if 1228<=q.co.x<=1482 and round(q.co.x) not in (1228,1406,1407,1482):fc.keyframe_points.remove(q)
# Source Karen acrobatic tumbling in actual supplied source; preserve exact old flight positions and final headfirst sink.
# One full physical extra rotation, final pose +2pi exactly equivalent from source plunge g1458 onward.
anchors=[(1406,.21),(1415,1.75),(1423,3.00),(1432,4.35),(1440,5.72),(1448,7.25),(1455,8.57),(1458,8.933)]
for g in range(1406,1482):
 s.frame_set(g+1);q=mrot[g].copy();x=q.x+2*math.pi
 if g<=1457:
  for (a,b),(c,d) in zip(anchors,anchors[1:]):
   if a<=g<=c:
    t=(g-a)/(c-a);x=b+(d-b)*t;break
 q.x=x;M.rotation_euler=q;M.keyframe_insert('rotation_euler',frame=g+1)
# Existing approved source bench belongs on grass to RIGHT of pond, not hanging over water.
for o in list(B.data.objects):
 if o.name.startswith('R14 near bench donor'):
  old=o.location.copy()
  for g,p in [(1226,old),(1227,old),(1405,old),(1406,old+V((5.6,2.05,0))),(1481,old+V((5.6,2.05,0))),(1482,old)]:o.location=p;o.keyframe_insert('location',frame=g+1)
  for fc in o.animation_data.action.fcurves:
   if fc.data_path=='location':
    for q in fc.keyframe_points:q.interpolation='CONSTANT'
# Exact existing native original bench leg donor reused for source physical support; source-only visible.
src=B.data.objects['DS.bench leg'];center=176.6
for x in (center-3.15,center+3.15):
 for y in (-6.10,-5.0):
  o=src.copy();o.data=src.data;o.animation_data_clear();o.name='R18 source grounded relocated bench support';s.collection.objects.link(o);o.location=(x,y,.84);o.scale.z*=.61
  for g,v in [(1226,True),(1227,True),(1405,True),(1406,False),(1481,False),(1482,True)]:o.hide_render=v;o.keyframe_insert('hide_render',frame=g+1)
  for fc in o.animation_data.action.fcurves:
   for q in fc.keyframe_points:q.interpolation='CONSTANT'
# Source existing conifer was erroneously placed within actual pond ellipse. Relocate whole three-tier/trunk cluster to shore outside pool; no scenery deletion.
for o in B.data.objects:
 if o.name in ('R16 source south closer conifer R14.fir tier.024','R16 source south closer conifer R14.fir tier.025','R16 source south closer conifer R14.fir tier.026','R16 source south closer conifer R14.fir trunk.008'):
  old=o.location.copy();new=old+V((-6.8,-3.1,0))
  for g,p in [(1405,old),(1406,new),(1481,new),(1482,old)]:o.location=p;o.keyframe_insert('location',frame=g+1)
  for fc in o.animation_data.action.fcurves:
   if fc.data_path=='location':
    for q in fc.keyframe_points:q.interpolation='CONSTANT'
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
def at(g,p,look,l):return(g,V(p),(V(look)-V(p)).to_track_quat('-Z','Y').to_euler(),l)
# Source over-the-shoulder Baby visible, Karen cropped RIGHT. Source same sign fully appears during lift.
for g,az,el,h in [(1227,-145,24,.23),(1245,-145,24,.23),(1260,-115,20,.24)]:
 p,r,l=groupfit(g,[Y],az,el,h,.38,.60,24,.75);keys.append((g,p,r,l))
for g in (1281,1328):
 p,r,l=groupfit(g,[Y,sg],-140,22,.57,.42,.46,24,.87);keys.append((g,p,r,l))
p,r,l=groupfit(1345,[Y,sg],-111,8,.65,.47,.43,24,.90);keys +=[(1329,p,r,l),(1359,p,r,l)]
p,r,l=groupfit(1380,[Y,sg],-111,6,.66,.49,.43,24,.90);keys +=[(1360,p,r,l),(1405,p,r,l)]
# Source real high wide tracking from above near park, all south conifers behind camera and water unobstructed.
keys +=[at(1406,(181,-12.5,17.8),(174.8,2.9,5.0),22),at(1425,(178.0,-13.0,18.6),(170.5,-.4,5.1),22),at(1445,(172.8,-15.0,15.7),(166.8,-5.7,2.8),22),at(1463,(170.0,-18.0,13.5),(166.4,-9.05,.7),23)]
keys +=[at(1464,(170.0,-18.0,13.5),(166.0,-9.2,.20),24),at(1481,(170.0,-18.0,13.5),(166.0,-9.2,.20),24)]
for a,paths in [(C.animation_data.action,('location','rotation_euler')),(C.data.animation_data.action,('lens',))]:
 for fc in a.fcurves:
  if fc.data_path in paths:
   for q in list(fc.keyframe_points)[::-1]:
    if 1228<=q.co.x<=1482:fc.keyframe_points.remove(q)
for g,p,r,l in keys:C.location=p;C.rotation_euler=r;C.data.lens=l;C.keyframe_insert('location',frame=g+1);C.keyframe_insert('rotation_euler',frame=g+1);C.data.keyframe_insert('lens',frame=g+1)
for a in (C.animation_data.action,C.data.animation_data.action):
 for fc in a.fcurves:
  for q in fc.keyframe_points:
   if 1228<=q.co.x<=1482:q.interpolation='LINEAR'
# Exact final physical audit at transfer, all hold/voice latching, and actual full sink.
rec=[]
for g in (1227,1245,1255,1256,1260,1261,1265,1275,1281,1303,1328,1329,1359,1360,1372,1385,1405,1406,1419,1448,1458,1464,1467,1470,1479,1481):
 s.frame_set(g+1);q=bounds(M);rec.append({'ordinal':g,'baby_arm_pole':co(Yarm,pole),'dad_hand_pole':co(L,pole),'mom_world_bounds_z':[min(v.z for v in q),max(v.z for v in q)],'mom_location':list(M.location),'sign_rotation':list(sg.rotation_euler)})
(P/'qa/R18C_S05_actual_physical.json').write_text(json.dumps(rec,indent=2))
s.frame_set(1482);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R18C_S05.blend'),compress=True,relative_remap=False)
