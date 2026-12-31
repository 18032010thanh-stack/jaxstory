import os
import bpy as B, math,json
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion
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

# Internal V2 canary actual g74/90 rear camera projected fridge LEFT; source right. Shift only same original camera shot into
# source three-quarter side direction; pose timing/contact remain. Source bathroom physical counter lips join real sink edges,
# eliminating accidental slit from overlapping/adjacent slabs. No new scene/actor work.
for name,loc,dim in [('R14V2 source sink marble left counter',(35.0,1.20,3.92),(1.20,3.80,.19)),('R14V2 source sink near marble lip',(37.30,-.18,3.92),(4.60,.66,.19)),('R14V2 source sink lower dark panel',(37.15,-.54,1.92),(4.28,.20,3.65))]:
 o=B.data.objects[name];o.location=loc;o.dimensions=dim
# Source HELP placard nearer torso in frame while still physically held: slight inward tilt about real lower grip,
# not moving board independent of its pole. Source source red board and TV visible in same frame.
for name in ['DS.help sign face','DS.help sign letters']:B.data.objects[name].location.x+=.20
rec=[]
for f in range(168,236):
 s.frame_set(f+1);update();u=smooth((f-198)/12);p=centre(L);angles=V((-.40*u,math.radians(18*(1-u)),.07*u));from mathutils import Euler
 r=Euler(angles,'XYZ');sg.rotation_euler=r;sg.location=p-r.to_matrix()@V((0,0,.22));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update()
 if f%3==0 or f in [168,197,198,210,235]:rec.append({'ordinal':f,'left_palm_to_pole_local_grip':(centre(L)-(sg.matrix_world@V((0,0,.22)))).length})
# Only replace the two relevant original physical shot camera paths, no changes to source cuts, accepted U outro or
# bathroom camera. Source g74 profile with fridge screen-right and source g192 actor center closer to 0.44.
p0,r0,m0=fit(60,-82,22,.69,.43,.55,25);p1,r1,m1=fit(90,-82,22,.48,.44,.62,25);p2,r2,m2=fit(192,-90,3,.66,.36,.56,27);keys=[(50,p0,r0,m0),(74,p0,r0,m0),(84,p1,r1,m1),(105,p1,r1,m1),(168,p2,r2,m2),(197,p2,r2,m2)];spans=[(51,106),(169,198)]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for k in list(fc.keyframe_points)[::-1]:
   if any(a<=k.co.x<=z for a,z in spans):fc.keyframe_points.remove(k)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for k in list(fc.keyframe_points)[::-1]:
   if any(a<=k.co.x<=z for a,z in spans):fc.keyframe_points.remove(k)
for f,p,r,m in keys:C.location=p;C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for k in fc.keyframe_points:
   if any(x<=k.co.x<=y for x,y in spans):k.interpolation='LINEAR'
s.frame_set(75);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14V3_S01.blend'),compress=True,relative_remap=False);(P/'qa/R14V3_S01_help_grip.json').write_text(json.dumps(rec,indent=2))
