import os
import bpy as B, math,json
from pathlib import Path
from mathutils import Vector as V
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];C=s.camera;sg=B.data.objects['DS.help sign']
def update():B.context.view_layer.update()
def smooth(u):u=min(1,max(0,u));return u*u*(3-2*u)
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

# Verified all-frame native BVH found hair/head/sofa intersection g207..235. Exact source obstacle bounds at g207 rear
# hair maxY4.658, sofa near face Y2.949; maintain >0.10 world clearance by a smooth physical 1.90-world forward slide during
# fall, start exactly same g198 pose, preserve native body rotation/height/ground, sign contact and source camera zoom rhythm.
old={}
for f in range(198,236):
 s.frame_set(f+1);old[f]=(D.location.copy(),sg.location.copy(),[(o,o.location.copy()) for o in B.data.objects if o.name.startswith('R14V source sweat drop ')])
for f,(p,q,drops) in old.items():
 s.frame_set(f+1);u=smooth((f-198)/9);d=V((0,-1.90*u,0));D.location=p+d;sg.location=q+d;D.keyframe_insert('location',frame=f+1);sg.keyframe_insert('location',frame=f+1)
 for o,p0 in drops:o.location=p0+d;o.keyframe_insert('location',frame=f+1)
# Same source wide fall camera angles, fit new exact native actor position during already authored source zoom-out.
keys=[];p0,r0,m0=fit(198,-90,9,.45,.47,.58,26);p1,r1,m1=fit(204,-90,16,.34,.47,.61,24);p2,r2,m2=fit(210,-90,21,.28,.46,.62,24);keys=[(198,p0,r0,m0),(204,p1,r1,m1),(210,p2,r2,m2),(235,p2,r2,m2)]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if 199<=p.co.x<=236:fc.keyframe_points.remove(p)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for p in list(fc.keyframe_points)[::-1]:
   if 199<=p.co.x<=236:fc.keyframe_points.remove(p)
for f,p,r,m in keys:C.location=p;C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for p in fc.keyframe_points:
   if 199<=p.co.x<=236:p.interpolation='LINEAR'
s.frame_set(211);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14V5_S01.blend'),compress=True,relative_remap=False)
