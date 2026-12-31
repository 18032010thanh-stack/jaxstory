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
# Match source face/arm ROI, not blown-out general brightness. Existing physical source fill only, no other scene change.
for name,energy,z in [('R15F S02 roadside source face fill',1550,6.35),('R15F S02 gate source face fill',2000,8.0)]:
 o=B.data.objects[name];o.location.z=z;o.data.size=9.0 if 'roadside' in name else 12.0
 for fc in o.data.animation_data.action.fcurves:
  if fc.data_path=='energy':
   for k in fc.keyframe_points:
    if k.co.y>0:k.co.y=energy
Y=B.data.objects['Baby'];sg=B.data.objects['DS.back sign'];ball=B.data.objects['DS.soccer ball'];dv=V((math.cos(math.radians(135)),math.sin(math.radians(135)),0));rt=V((-dv.y,dv.x,0))
# Source Baby at left foreground visible to right of held board, safely inside curb, no adult leg/board in front.
for f in range(297,385):
 s.frame_set(f+1);update();p=D.location.copy();Y.location=p-rt*1.40+dv*2.40+V((0,0,.62));Y.keyframe_insert('location',frame=f+1)
 r=Euler((.13,math.radians(-135),math.radians(225)),'XYZ');sg.rotation_euler=r;sg.location=centre(L)-r.to_matrix()@V((0,0,1.55));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1)
# Source gate full left and right pillars, first bench visible left then slides away, camera only.
for f in [385,397,409,421,443]:
 s.frame_set(f+1);u=smooth((f-385)/47);p=V((174.0+5.0*u,-19.5+2.5*u,7.5));q=V((178.4+1.0*u,7.0-.60*u,5.1));C.location=p;C.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler();C.data.lens=34;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
# Source ball visible separate to screen-left at exact cut 444, approach continues to identical already accepted physical g460.
s.frame_set(461);end=ball.location.copy();az=math.radians(-165);rt=V((-math.sin(az),math.cos(az),0));prev=end-rt*1.05+V((-.26,0,.58))
for f in range(425,460):
 s.frame_set(f+1)
 if f<=443:
  t=(f-425)/18;p=V((165.1,5.82,1.64)).lerp(prev,t);p.z+=.62*math.sin(math.pi*t)
 else:
  t=(f-443)/17;p=prev.lerp(end,t);p.z+=.12*math.sin(math.pi*t)
 ball.location=p;ball.keyframe_insert('location',frame=f+1)
s.frame_set(322);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R15G_S02.blend'),compress=True,relative_remap=False)
