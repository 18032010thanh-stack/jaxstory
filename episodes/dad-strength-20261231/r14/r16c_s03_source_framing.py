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

# Preserve all R16B contact, pose, timing. Source camera and shirt local ART correction.
Bro=B.data.objects['Brother'];K=B.data.objects['Student Blond']
tor=B.data.objects['Brother | Torso']
m=B.data.materials.new('R16C source near black Brother textile');m.use_nodes=True
q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.00018,.00018,.00022,1);q.inputs['Roughness'].default_value=.97;q.inputs['Specular IOR Level'].default_value=.005
for slot in tor.material_slots:slot.link='OBJECT';slot.material=m
B.data.objects['R16B source words dont make me mad'].scale.x*=1.30
for n in ('DS.back sign face','DS.back sign letters'):
 o=B.data.objects.get(n)
 if o:o.location.y-=.18
# Source background students stand ahead of the goal, both visible and separated. No foreground actor retime.
for n,x,y in [('R16 source red classmate | Student Blond',165.8,4.7),('R16 source blue classmate | Student White',168.1,4.7)]:
 o=B.data.objects[n]
 for f in [795,860]:
  s.frame_set(f+1);o.location.x=x;o.location.y=y;o.keyframe_insert('location',frame=f+1)
# Source shot framing: first walk 3/4 rear; true goal wide with visible path; isolated Brother front 3/4.
keys=[]
p0,r0,m0=fitactor(537,Bro,-110,6,.51,.46,.56,25);p1,r1,m1=fitactor(567,Bro,-110,6,.53,.45,.57,25);keys +=[(537,p0,r0,m0),(567,p1,r1,m1),(607,p1,r1,m1)]
p,r,m=fitactor(632,K,-65,7,.24,.65,.41,20);keys +=[(608,p,r,m),(678,p,r,m)]
p,r,m=fitactor(703,Bro,147,4,.58,.45,.59,22);keys +=[(679,p,r,m),(727,p,r,m)]
p,r,m=fitactor(752,Bro,-164,5,.57,.50,.59,25);keys +=[(728,p,r,m),(794,p,r,m)]
p,r,m=fitactor(819,K,-65,7,.23,.64,.41,20);keys +=[(795,p,r,m),(860,p,r,m)]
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
s.frame_set(562);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R16C_S03.blend'),compress=True,relative_remap=False)
