import os
import bpy as B,math,json
from pathlib import Path
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];Son=B.data.objects['Son'];cam=s.camera;gr=B.data.objects['DS.fridge grip'];R=B.data.objects['R14.weak sculpt Right Hand'];L=B.data.objects['R14.weak sculpt Left Hand']
skin=B.data.materials['R14.weak sculpt bronze skin']
# Reuse the native-episode existing shoulder piece, ensure visible torso/arm continuity without altering canonical mesh
# or rest bone. A source-story lean appearance uses same frozen donor for all weak frames, never per view.
for side in ['Left','Right']:
 o=B.data.objects['DS.weak cloth shoulder '+side+' Arm'];o.data.materials.clear();o.data.materials.append(skin);o.scale=(.74,.43,.52);o.hide_render=False;o.keyframe_insert(data_path='hide_render',frame=1);o.hide_render=True;o.keyframe_insert(data_path='hide_render',frame=1740)
 for f in o.animation_data.action.fcurves:
  for k in f.keyframe_points:k.interpolation='CONSTANT'
torso=B.data.objects['R14.weak sculpt Torso']
for v in torso.data.vertices:
 u=max(0,min(1,(v.co.z-3.6)/.95));v.co.x*=1+.24*u;v.co.y*=1+.10*u
def geo(o):
 q=o.evaluated_get(B.context.evaluated_depsgraph_get());m=q.to_mesh();a=[q.matrix_world@v.co for v in m.vertices];faces=[p.vertices[:] for p in m.polygons];q.to_mesh_clear();return a,faces
def cent(o):
 a,_=geo(o);return sum(a,V((0,0,0)))/len(a)
def orient_delta(pb,axis,a):
 inv=D.matrix_world.to_quaternion().inverted();p=pb.head.copy();q=Matrix.Rotation(a,4,inv@V(axis));pb.matrix=Matrix.Translation(p)@q@Matrix.Translation(-p)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current)
def aim(pb,ob,tar):
 inv=D.matrix_world.inverted();p=pb.head.copy();delta=(inv@cent(ob)-p).rotation_difference(inv@V(tar)-p);pb.matrix=Matrix.Translation(p)@delta.to_matrix().to_4x4()@Matrix.Translation(-p)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
# Explicit source weak physical motion: face bows to handle in first camera, later rear/side straining pose. 
old={}
for g in range(106):s.frame_set(g+1);old[g]=D.location.copy()
for g in range(81):
 s.frame_set(g+1);B.context.view_layer.update()
 ya=math.radians(79 if g<50 else 118);D.rotation_euler.z=ya;D.keyframe_insert(data_path='rotation_euler',frame=g+1);B.context.view_layer.update()
 axis=(math.cos(ya),math.sin(ya),0);orient_delta(D.pose.bones['Torso'],axis,math.radians(12 if g<50 else 5));B.context.view_layer.update();orient_delta(D.pose.bones['Head'],axis,math.radians(22 if g<50 else 8));B.context.view_layer.update()
 pb=D.pose.bones['Left Arm'];p=D.matrix_world@pb.head
 v=(.2,-.20,-3.0) if g<50 else (-1.4,-.1,1.2+1.2*math.sin(math.pi*(g-50)/34));aim(pb,L,p+V(v))
 pr=D.pose.bones['Right Arm'];tar=cent(gr);tar.x-=.10;tar.y-=.075;tar.z=max(tar.z-.55,min(tar.z+.55,cent(R).z))
 for k in range(4):
  aim(pr,R,tar);d=tar-cent(R);D.location.x+=.90*d.x;D.location.y+=.90*d.y;B.context.view_layer.update()
 D.keyframe_insert(data_path='location',frame=g+1)
# Set raised HELP arm almost vertical above shoulder so board centre is in upper-left of frame, not off-screen.
sg=B.data.objects['DS.help sign']
for g in range(168,236):
 s.frame_set(g+1);B.context.view_layer.update()
 if g<200:
  pb=D.pose.bones['Left Arm'];sh=D.matrix_world@pb.head;aim(pb,L,sh+V((.45,.09,2.65)))
 q=cent(L);sg.location=q-(sg.rotation_euler.to_matrix()@V((0,0,.24)));sg.keyframe_insert(data_path='location',frame=g+1)
# Restore exact base Son rest root height 2.76. Source Son is in front/right of open fridge, not underground or behind island.
for g in range(236,297):
 s.frame_set(g+1);Son.location=(6.5,.72,2.76);Son.rotation_euler.z=math.radians(-112);Son.keyframe_insert(data_path='location',frame=g+1);Son.keyframe_insert(data_path='rotation_euler',frame=g+1)
# Camera solve to source measured primary plus actual line of sight. For refrigerator final shot check actor pixel visibility.
def bounds(o):
 q=[];d=B.context.evaluated_depsgraph_get()
 for x in [o,*o.children_recursive]:
  if x.type=='MESH' and not x.hide_render:
   x=x.evaluated_get(d);q += [x.matrix_world@V(z) for z in x.bound_box]
 return q
keys=[];proof=[]
for actor,rows in [(D,[(0,-97,12,.32,.49,.64),(24,-97,12,.33,.49,.64),(49,-98,11,.33,.49,.64),(50,-111,19,.43,.57,.70),(74,-111,19,.43,.57,.70),(105,-114,19,.44,.60,.64),(106,-65,22,.62,.44,.67),(130,-65,21,.62,.43,.69),(167,-65,22,.62,.43,.69),(168,-89,5,.51,.56,.61),(192,-89,5,.51,.57,.61),(207,-86,13,.51,.58,.43),(235,-85,15,.48,.6,.43)]),(Son,[(236,-44,13,.64,.54,.45),(260,-44,13,.65,.54,.45),(296,-44,13,.65,.54,.45)])]:
 for f,az,el,x,y,h in rows:
  s.frame_set(f+1);B.context.view_layer.update();pts=bounds(actor);mid=V([(min(p[k] for p in pts)+max(p[k] for p in pts))/2 for k in range(3)]);az0,el0=map(math.radians,(az,el));dv=V((math.cos(el0)*math.cos(az0),math.cos(el0)*math.sin(az0),math.sin(el0)));ro=(-dv).to_track_quat('-Z','Y');rt=ro@V((1,0,0));up=ro@V((0,1,0));span=max(p.dot(up) for p in pts)-min(p.dot(up) for p in pts);distance=span*cam.data.lens/cam.data.sensor_height/h;shift=V((0,0,0))
  for j in range(8):
   cam.location=mid+dv*distance+shift;cam.rotation_euler=ro.to_euler();B.context.view_layer.update();pp=[world_to_camera_view(s,cam,t) for t in pts];l,r,b0,t0=min(t.x for t in pp),max(t.x for t in pp),min(t.y for t in pp),max(t.y for t in pp);distance*=max(.65,min(1.5,(t0-b0)/h));unit=distance*cam.data.sensor_height/cam.data.lens;shift+=rt*((l+r)/2-x)*unit*.5625*.9+up*((b0+t0)/2-(1-y))*unit*.9
  if actor==Son:
   # If a nearer obstacle is in front of the actual head, raise/step camera laterally within same stated shot direction.
   target=B.data.objects['Son | Head'].matrix_world.translation;dg=B.context.evaluated_depsgraph_get()
   for trial in range(5):
    d=target-cam.location;hit,lo,no,idx,ob,mx=s.ray_cast(dg,cam.location,d.normalized(),distance=d.length+.3)
    if not hit or ob==actor or ob in actor.children_recursive:break
    cam.location.x+=1.1;cam.location.z+=.5;cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler();B.context.view_layer.update()
   proof.append({'g':f,'head_first_occluder':ob.name if hit and ob else None,'actor_visible':not hit or ob==actor or ob in actor.children_recursive,'orig_root_z':2.76})
  keys.append((f+1,cam.location.copy(),cam.rotation_euler.copy()))
for fc in cam.animation_data.action.fcurves:
 if fc.data_path in ['location','rotation_euler']:
  for p in list(fc.keyframe_points)[::-1]:
   if p.co.x<=297:fc.keyframe_points.remove(p)
for fr,l,r in keys:cam.location=l;cam.rotation_euler=r;cam.keyframe_insert(data_path='location',frame=fr);cam.keyframe_insert(data_path='rotation_euler',frame=fr)
for fc in cam.animation_data.action.fcurves:
 for p in fc.keyframe_points:p.interpolation='LINEAR'
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14H.blend'),compress=True,relative_remap=False)
(P/'qa/R14H_fridge_son_ray.json').write_text(json.dumps(proof,indent=2));print('actual SON ray',proof,flush=True)

