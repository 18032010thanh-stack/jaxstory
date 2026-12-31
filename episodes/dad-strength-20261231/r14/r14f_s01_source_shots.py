import os
import bpy as b,math,json
from pathlib import Path
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view
P=Path(os.environ['DAD_ART_ROOT']);s=b.context.scene;D=b.data.objects['DAD | R6'];S=b.data.objects['Son'];cam=s.camera;sign=b.data.objects['DS.help sign'];hand=b.data.objects['R14.weak sculpt Left Hand']
def center(ob):
 eo=ob.evaluated_get(b.context.evaluated_depsgraph_get());q=[eo.matrix_world@V(c) for c in eo.bound_box];return sum(q,V((0,0,0)))/8
def orient(n,v):
 pb=D.pose.bones[n];q=(D.matrix_world.to_quaternion().inverted()@V(v));p=pb.head.copy();rot=(pb.tail-p).rotation_difference(q);pb.matrix=Matrix.Translation(p)@rot.to_matrix().to_4x4()@Matrix.Translation(-p)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current,group='R14 HELP source stage')
# Source shot 168..235: Help sign above head in his raised visible left hand, both arms first up; Dad tips backward after.
# Keep exactly native inherited body/pose through fall, move the prop to the real grip every frame.
for g in range(168,236):
 s.frame_set(g+1);b.context.view_layer.update()
 if g<203:
  v=max(0,min(1,(g-195)/8))
  orient('Left Arm',(-1.8,0.12,2.2-1.3*v));orient('Right Arm',(1.3,.12,2.4-1.8*v));b.context.view_layer.update()
 palm=center(hand);normal=sign.rotation_euler.to_matrix()@V((0,0,1));sign.location=palm-normal*.24;sign.keyframe_insert(data_path='location',frame=g+1,group='R14 real HELP anchor')
# Son shows the open fridge with his back toward the audience: correct source layout, not generic front-facing narrator.
for g in range(236,297):
 s.frame_set(g+1);u=(g-236)/60;S.location=(6.56-.20*u,.28+.26*u,.0);S.rotation_euler.z=math.radians(-122-14*u);S.keyframe_insert(data_path='location',frame=g+1,group='source son at refrigerator');S.keyframe_insert(data_path='rotation_euler',frame=g+1,group='source son at refrigerator')
def bbox(r):
 pts=[];dp=b.context.evaluated_depsgraph_get()
 for ob in [r,*r.children_recursive]:
  if ob.type!='MESH' or ob.hide_render:continue
  e=ob.evaluated_get(dp);pts.extend(e.matrix_world@V(v) for v in e.bound_box)
 return pts
keys=[]
for r,rows in [(D,[(0,-102,9,.32,.48,.63),(24,-102,9,.32,.48,.64),(49,-105,8,.33,.49,.64),(50,-132,19,.44,.55,.70),(74,-134,19,.44,.57,.70),(105,-135,19,.44,.59,.64),(106,-37,22,.61,.42,.68),(130,-37,21,.61,.42,.68),(167,-36,23,.61,.42,.68),(168,-90,3,.52,.56,.62),(192,-90,3,.51,.56,.62),(207,-86,13,.51,.58,.42),(235,-84,15,.48,.60,.43)]),(S,[(236,-81,4,.65,.54,.45),(260,-81,4,.64,.54,.44),(296,-80,4,.64,.54,.44)])]:
 for g,az,el,x,y,h in rows:
  s.frame_set(g+1);b.context.view_layer.update();pts=bbox(r);m=V([(min(q[k] for q in pts)+max(q[k] for q in pts))/2 for k in range(3)]);az,el=map(math.radians,(az,el));dv=V((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)));ro=(-dv).to_track_quat('-Z','Y');rt=ro@V((1,0,0));up=ro@V((0,1,0));height=max(up.dot(t) for t in pts)-min(up.dot(t) for t in pts);distance=height*cam.data.lens/cam.data.sensor_height/h;shift=V((0,0,0))
  for j in range(8):
   cam.location=m+dv*distance+shift;cam.rotation_euler=ro.to_euler();b.context.view_layer.update();ps=[world_to_camera_view(s,cam,t) for t in pts];l,r0,b0,t0=min(t.x for t in ps),max(t.x for t in ps),min(t.y for t in ps),max(t.y for t in ps);distance*=max(.65,min(1.5,(t0-b0)/h));one=distance*cam.data.sensor_height/cam.data.lens;shift+=rt*((l+r0)/2-x)*one*.5625*.9+up*((b0+t0)/2-(1-y))*one*.9
  keys.append((g+1,cam.location.copy(),cam.rotation_euler.copy()))
for f in cam.animation_data.action.fcurves:
 if f.data_path in ['location','rotation_euler']:
  for p in list(f.keyframe_points)[::-1]:
   if p.co.x<=297:f.keyframe_points.remove(p)
for fr,l,r in keys:cam.location=l;cam.rotation_euler=r;cam.keyframe_insert(data_path='location',frame=fr);cam.keyframe_insert(data_path='rotation_euler',frame=fr)
for f in cam.animation_data.action.fcurves:
 for p in f.keyframe_points:p.interpolation='LINEAR'
s.frame_set(25);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14F.blend'),compress=True,relative_remap=False)

