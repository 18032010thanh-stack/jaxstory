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

M=B.data.objects['Mom']
# Source tiny shirt print readable on native black textile, no recolor of skin or other wardrobe.
o=B.data.objects['R18 source MY DAD IS GORILLA'];o.data.size=.225;o.scale.x=1.04
# Source first scene Baba and Dad are on grass beside path; native earlier path was too wide under their feet.
p=B.data.objects['DS.path family'];s.frame_set(1227);sc=p.scale.copy();orig=p.location.copy()
for g in (1226,1227,1481,1482):
 a=1 if 1227<=g<=1481 else 0;p.scale=(sc.x*(1-.29*a),sc.y,sc.z);p.location=orig+V((-.85*a,0,0));p.keyframe_insert('scale',frame=g+1);p.keyframe_insert('location',frame=g+1)
for fc in p.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Foreground Karen RIGHT nearer source edge, not masking Baby or the actual handoff.
for g in (1227,1244,1260,1281,1328):
 s.frame_set(g+1);M.location.x=183.85;M.location.y=-2.55;M.keyframe_insert('location',frame=g+1)
# Source wide looks across real park. S03 temporary SOUTH horizon conifers are not foreground geometry in source S05.
# Reposition the actual existing clusters outside camera range only during source wide, not deleting them.
for o in B.data.objects:
 if o.name.startswith('R16 source south closer conifer') and 165<o.location.x<192 and -25<o.location.y<-10:
  old=o.location.copy();new=old+V((0,-25,0))
  for g,p in [(1405,old),(1406,new),(1481,new),(1482,old)]:o.location=p;o.keyframe_insert('location',frame=g+1)
  for fc in o.animation_data.action.fcurves:
   if fc.data_path=='location':
    for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Source pale floating bubbles readable above genuine blue surface.
m=B.data.materials['DS.bubble'];q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(.66,.82,.92,1);q.inputs['Roughness'].default_value=.43;q.inputs['Specular IOR Level'].default_value=.20
def at(g,p,look,l):return(g,V(p),(V(look)-V(p)).to_track_quat('-Z','Y').to_euler(),l)
keys=[at(1406,(185,-21.0,19.5),(175.0,2.8,4.0),22),at(1425,(181,-22.0,21.5),(170.8,-.8,4.7),22),at(1445,(175,-22.0,17.5),(166.9,-5.5,2.6),23),at(1463,(170,-18.0,13.5),(166.4,-9.05,.7),23)]
for a,paths in [(C.animation_data.action,('location','rotation_euler')),(C.data.animation_data.action,('lens',))]:
 for fc in a.fcurves:
  if fc.data_path in paths:
   for k in list(fc.keyframe_points)[::-1]:
    if 1407<=k.co.x<=1464:fc.keyframe_points.remove(k)
for g,p,r,l in keys:C.location=p;C.rotation_euler=r;C.data.lens=l;C.keyframe_insert('location',frame=g+1);C.keyframe_insert('rotation_euler',frame=g+1);C.data.keyframe_insert('lens',frame=g+1)
for a in (C.animation_data.action,C.data.animation_data.action):
 for fc in a.fcurves:
  for k in fc.keyframe_points:
   if 1407<=k.co.x<=1464:k.interpolation='LINEAR'
s.frame_set(1482);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R18D_S05.blend'),compress=True,relative_remap=False)
