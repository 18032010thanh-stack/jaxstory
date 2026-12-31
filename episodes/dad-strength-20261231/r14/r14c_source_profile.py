import os
import bpy as b,math,json
from pathlib import Path
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view
P=Path(os.environ['DAD_ART_ROOT']);s=b.context.scene;D=b.data.objects['DAD | R6'];cam=s.camera;gr=b.data.objects['DS.fridge grip']
# In the source the lean torso is smooth and narrow, so contract the same displayed clone once further;
# original source donor remains unmodified in file, R6 same rest bones and all canonical meshes retained.
for o in D.children_recursive:
 if not o.name.startswith('R14.weak sculpt'):continue
 n=o.name
 if 'Torso' in n:
  for p in o.data.vertices:
   x,y,z=p.co;u=max(0,min(1,(z-2.20)/2.84));p.co.x=x*(.71+.18*u);p.co.y=y*.67
 if 'Arm' in n:
  sign=-1 if 'Left' in n else 1
  for p in o.data.vertices:
   cx=sign*(1.48-.05*max(0,min(1,(p.co.z-2.26)/2.6)));p.co.x=cx+(p.co.x-cx)*.64;p.co.y*=.67
 if 'Hand' in n:
  sign=-1 if 'Left' in n else 1
  for p in o.data.vertices:p.co.x=sign*1.45+(p.co.x-sign*1.45)*.82;p.co.y*=.80
def orient(pb,axis,ang):
 # Rotate the real existing pose bone about its original head in armature coordinates, no translation or extra bones.
 a=(D.matrix_world.to_quaternion().inverted()@V(axis)).normalized()
 q=Matrix.Rotation(ang,4,a);p=pb.head.copy();pb.matrix=Matrix.Translation(p)@q@Matrix.Translation(-p)@pb.matrix
 pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current,group='R14 source side profile')
def to_target(pb,t):
 local=D.matrix_world.inverted()@V(t)-pb.head;delta=(pb.tail-pb.head).rotation_difference(local)
 p=pb.head.copy();pb.matrix=Matrix.Translation(p)@delta.to_matrix().to_4x4()@Matrix.Translation(-p)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current,group='R14 source arm grip')
for g in range(0,105):
 s.frame_set(g+1);b.context.view_layer.update()
 z0=D.rotation_euler.z;base=math.radians(102+13*math.sin(math.pi*min(g,79)/158))
 # Keep the native feet and root scale; rotating around vertical shows actual source profile.
 D.rotation_euler.z=base if g<82 else base+(z0-base)*(g-82)/23;D.keyframe_insert(data_path='rotation_euler',frame=g+1)
 b.context.view_layer.update()
 if g<75:
  axis=(math.cos(base),math.sin(base),0);head=D.pose.bones['Head'];orient(head,axis,math.radians(19 if g<50 else -3));b.context.view_layer.update()
  h=gr.matrix_world.translation.copy();h.z=4.7+.57*abs(math.sin(math.pi*g/127));to_target(D.pose.bones['Right Arm'],h);b.context.view_layer.update()
  pb=D.pose.bones['Left Arm'];q=D.matrix_world@pb.head
  swing=0 if g<50 else math.sin(math.pi*(g-50)/50);q+=V((-1.30*swing,.08,-2.84+2.5*swing));to_target(pb,q)
def bounds():
 dp=b.context.evaluated_depsgraph_get();arr=[]
 for o in D.children_recursive:
  if o.type!='MESH' or o.hide_render:continue
  ob=o.evaluated_get(dp);arr += [ob.matrix_world@V(v) for v in ob.bound_box]
 return arr
keys=[]
for g,az,el,x,y,h in [(0,-101,7,.32,.49,.63),(24,-103,7,.34,.49,.64),(49,-103,7,.34,.49,.64),(50,-133,18,.43,.56,.69),(74,-136,18,.44,.56,.70),(105,-133,19,.42,.60,.64)]:
 s.frame_set(g+1);b.context.view_layer.update();pts=bounds();mid=V([(min(p[i] for p in pts)+max(p[i] for p in pts))/2 for i in range(3)]);az,el=map(math.radians,(az,el));dv=V((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)));ro=(-dv).to_track_quat('-Z','Y');right=ro@V((1,0,0));up=ro@V((0,1,0));height=max(up.dot(p) for p in pts)-min(up.dot(p) for p in pts);dist=height*cam.data.lens/cam.data.sensor_height/h;offset=V((0,0,0))
 for k in range(7):
  cam.location=mid+dv*dist+offset;cam.rotation_euler=ro.to_euler();b.context.view_layer.update();q=[world_to_camera_view(s,cam,k) for k in pts];l,r,b0,t=min(p.x for p in q),max(p.x for p in q),min(p.y for p in q),max(p.y for p in q);dist*=max(.65,min(1.5,(t-b0)/h));e=dist*cam.data.sensor_height/cam.data.lens;offset+=right*((l+r)/2-x)*e*.5625*.9+up*((b0+t)/2-(1-y))*e*.9
 keys.append((g+1,cam.location.copy(),cam.rotation_euler.copy()))
for fc in cam.animation_data.action.fcurves:
 if fc.data_path in ['location','rotation_euler']:
  for pt in list(fc.keyframe_points)[::-1]:
   if pt.co.x<=106:fc.keyframe_points.remove(pt)
for g,l,r in keys:cam.location=l;cam.rotation_euler=r;cam.keyframe_insert(data_path='location',frame=g);cam.keyframe_insert(data_path='rotation_euler',frame=g)
for fc in cam.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
# Source reference fridge is against right wall and blue counter enters frame along the right edge.
s.frame_set(25);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14C.blend'),compress=True,relative_remap=False)

