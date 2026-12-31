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
# Source lean weak-arm silhouette must NEVER have a dislocated shoulder. Correct only episode display helper geometry.
# Fixed approved R6 armature, arm skin and torso geometry are not modified; helpers follow actual surface attachment.
tor=B.data.objects['R14.weak sculpt Torso'];fixes=[(n,B.data.objects['R14.weak sculpt '+n+' Arm'],B.data.objects['DS.weak cloth shoulder '+n+' Arm']) for n in ['Left','Right']]
saved=[(o,o.location.copy(),o.rotation_euler.copy(),o.scale.copy(),o.rotation_mode) for n,arm,o in fixes]
for o in legs:
 q=sum((v.co for v in o.data.vertices),V((0,0,0)))/len(o.data.vertices)
 for v in o.data.vertices:v.co.x=q.x+(v.co.x-q.x)*.68;v.co.y=q.y+(v.co.y-q.y)*.80
# Use source rust-brown shoulder strap color rather than a visible orange cap; slim the existing episode trousers upper shell.
for _,_,o in fixes:
 o.data.materials[0]=B.data.materials['R14.weak source brown tank']
waist=B.data.objects['R14 approved weak pants waist display']
for v in waist.data.vertices:v.co.x*=.86
def tree(o):
 v,f=exact(o);return BVHTree.FromPolygons(v,f)
rec=[]
for f in range(236):
 s.frame_set(f+1);update();T=tree(tor)
 for n,arm,o in fixes:
  A=tree(arm);h=shoulder(n);p=A.find_nearest(h)[0];q=T.find_nearest(p)[0];delta=p-q;mid=(p+q)*.5
  if delta.length<.001:delta=V((1,0,0))
  world=Matrix.Translation(mid)@delta.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((.25,.25,delta.length*.5+.19,1))
  o.matrix_world=world;update();o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1);o.keyframe_insert('scale',frame=f+1)
  rec.append({'ordinal':f,'side':n,'source_surfaces_gap':(p-q).length,'connector_world_length':delta.length+.38})
# Restore original local attachment keys after S01; accepted U is existing frozen raw and has no Dad anyway.
s.frame_set(237)
for o,p,r,sc,mode in saved:o.location=p;o.rotation_euler=r;o.scale=sc;o.keyframe_insert('location',frame=237);o.keyframe_insert('rotation_euler',frame=237);o.keyframe_insert('scale',frame=237)
# Board front sits ahead of actual pole, not pole visible over the source red lettering. Do not alter rigid palm contact.
for name in ['DS.help sign face','DS.help sign letters']:B.data.objects[name].location.y-=.22
# Camera correction source countertop diagonals and side silhouette. Exact source clock and physical contact poses retained.
keys=[]
p0,r0,m0=fit(0,-53,8,.68,.29,.48,32);p1,r1,m1=fit(49,-59,8,.69,.30,.48,34);keys +=[(0,p0,r0,m0),(49,p1,r1,m1)]
p,r,m=fit(130,-100,25,.67,.62,.42,23);keys +=[(106,p,r,m),(167,p,r,m)]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if p.co.x<=50 or 107<=p.co.x<=168:fc.keyframe_points.remove(p)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for p in list(fc.keyframe_points)[::-1]:
   if p.co.x<=50 or 107<=p.co.x<=168:fc.keyframe_points.remove(p)
for f,p,r,m in keys:C.location=p;C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for p in fc.keyframe_points:
   if p.co.x<=236:p.interpolation='LINEAR'
s.frame_set(193);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14V8_S01.blend'),compress=True,relative_remap=False);(P/'qa/R14V8_S01_weak_arm_attachment.json').write_text(json.dumps(rec,indent=2))
