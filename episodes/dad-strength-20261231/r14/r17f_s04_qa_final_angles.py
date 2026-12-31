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

import numpy as np
M=B.data.objects['Mom']
# True long-axis vertical sleeve, stock shoulder pivot and genuine source model unchanged.
def axisarm(root,n,target):
 o=ep(root,n+' Arm');a=mesh(B.data.objects[root.name+' | '+n+' Arm']);p=o.matrix_world.translation.copy();pts=np.array([tuple(v)for v in a]);cen=V(pts.mean(axis=0));q=pts-pts.mean(axis=0);_,v=np.linalg.eigh(q.T@q);ax=V(v[:,-1]);ax=-ax if ax.dot(cen-p)<0 else ax;dest=V(target).normalized();o.matrix_world=Matrix.Translation(p)@ax.rotation_difference(dest).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
# Source shoulder column slim and strongly oblique, face still looks toward camera; different opposing Brother expression visible.
for g in range(1192,1227):
 s.frame_set(g+1);M.rotation_euler=(0,0,math.radians(43));M.keyframe_insert('rotation_euler',frame=g+1);h=ep(M,'Head');h.rotation_quaternion=Euler((0,0,math.radians(-16)),'XYZ').to_quaternion();h.keyframe_insert('rotation_quaternion',frame=g+1);update()
 rr=M.matrix_world.to_quaternion()@V((1,0,0))
 for n,sgn in [('Left',-1),('Right',1)]:axisarm(M,n,V((0,0,-1))-rr*sgn*.025)
 expr('Brother',116,g)
# Son neutral source tan, not blown-out face; actual right upper limb aligned downward, not both out sideways.
d=B.data.lights['R17E source narrator neutral face light']
for g,e in [(1047,0),(1048,570),(1083,570),(1084,0)]:d.energy=e;d.keyframe_insert('energy',frame=g+1)
for g in range(1048,1084):
 s.frame_set(g+1);fw=Son.matrix_world.to_quaternion()@V((0,-1,0));axisarm(Son,'Right',V((0,0,-1))+fw*.09)
# Source late falling right hand remains raised, sign stays carried but never hides face from matched side camera.
for g in range(1022,1048):
 s.frame_set(g+1);u=smooth((g-1022)/8);sh=shoulder('Right');p=centre(R).lerp(sh+V((-.45,-.15,3.25)),u);aim(pb['Right Arm'],R,p);pb['Right Arm'].keyframe_insert('rotation_quaternion',frame=g+1)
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
def k(g,*args):keys.append((g,*groupfit(g,*args)))
# Keep early open playground view; late camera eases toward source side-on view to expose actual face.
for g,az,el in [(1000,-140,14),(1014,-137,17),(1028,-105,24),(1047,-100,24)]:k(g,[D],az,el,.57,.40,.61,22,1.08)
for g,h in [(1192,.54),(1226,.63)]:k(g,[M],-91,8,h,.43,.54,25,.81)
ranges=[(1000,1047),(1192,1226)]
for a,paths in [(C.animation_data.action,('location','rotation_euler')),(C.data.animation_data.action,('lens',))]:
 for fc in a.fcurves:
  if fc.data_path in paths:
   for q in list(fc.keyframe_points)[::-1]:
    if any(lo+1<=q.co.x<=hi+1 for lo,hi in ranges):fc.keyframe_points.remove(q)
for g,p,r,l in keys:C.location=p;C.rotation_euler=r;C.data.lens=l;C.keyframe_insert('location',frame=g+1);C.keyframe_insert('rotation_euler',frame=g+1);C.data.keyframe_insert('lens',frame=g+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for q in fc.keyframe_points:
   if any(lo+1<=q.co.x<=hi+1 for lo,hi in ranges):q.interpolation='LINEAR'
s.frame_set(1227);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R17F_S04.blend'),compress=True,relative_remap=False)
