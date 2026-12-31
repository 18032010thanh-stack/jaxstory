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
# Final grouped S02 source framing: near roadside pillar, source side impact with playground right and no obstructing beam.
Son=B.data.objects['Son'];Bro=B.data.objects['Brother'];Y=B.data.objects['Baby'];ball=B.data.objects['DS.soccer ball'];sg=B.data.objects['DS.back sign'];tor=B.data.objects['R14.weak sculpt Torso'];pole=B.data.objects['DS.back sign pole']
# Existing exact source episode arm clones only, not raw rig/rest. Restore source modest front relief but avoid bulky shoulder.
for side in ['Left','Right']:
 o=B.data.objects['R14.weak sculpt '+side+' Arm'];k=o.data.shape_keys.key_blocks['R15 S02 source visible sculpt']
 for f,val in [(298,.65),(537,.65)]:k.value=val;k.keyframe_insert('value',frame=f)
 for fc in o.data.shape_keys.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='CONSTANT'
# Warm-neutral source path, not previous saturated yellow or blue cast.
n=B.data.materials['DS.walkway'].node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(.66,.60,.48,1)
# Same actual native maple tree clusters clear of source roadside camera; keep them behind the capture plane.
for i in range(18,27):
 o=B.data.objects.get(f'DS.canopy.{i:03d}')
 if o:o.location.y+=11
for i in range(6,9):
 o=B.data.objects.get(f'DS.maple trunk.{i:03d}')
 if o:o.location.y+=11
# Source first camera currently faces through gate beam, source sees near right-side pillar and family walking on sidewalk.
# Change camera side with corresponding world actor orientation to preserve front faces and actual gestures/gait.
dv=V((math.cos(math.radians(135)),math.sin(math.radians(135)),0));rr=V((-dv.y,dv.x,0))
def move(o,p,yaw,f):o.location=p;o.rotation_euler.z=yaw;o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1)
for f in range(297,385):
 s.frame_set(f+1);D.rotation_euler.z=math.radians(218);D.keyframe_insert('rotation_euler',frame=f+1);p=D.location.copy()
 move(Son,p+rr*2.5+dv*2.8+V((0,0,2.02)),math.radians(228),f)
 move(Bro,p-rr*2.5-dv*.4+V((0,0,2.02)),math.radians(218),f)
 move(Y,p-rr*1.1+dv*2.55+V((0,0,.53)),math.radians(218),f);update()
 r=Euler((.13,math.radians(151),math.radians(225)),'XYZ');sg.rotation_euler=r;sg.location=centre(L)-r.to_matrix()@V((0,0,1.55));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1)
# Source exact profile faces right in frame while camera looks toward park road, not through gate beam.
# Root yaw only rotates source-local original torso/legs/arm expressions. Sign initially side-edge then physically visible on recoil.
for f in range(444,480):
 s.frame_set(f+1);D.rotation_euler.z=math.radians(40);D.keyframe_insert('rotation_euler',frame=f+1);update();u=smooth((f-460)/7);g=1.55+.35*u
 r=Euler((.13,math.radians(151-35*u),math.radians(40-90*u)),'XYZ');sg.rotation_euler=r;sg.location=centre(L)-r.to_matrix()@V((0,0,g));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1)
# Reattach scaled existing shoulder display helpers to actual surfaces over this one logical scene.
fixes=[(n,B.data.objects['R14.weak sculpt '+n+' Arm'],B.data.objects['DS.weak cloth shoulder '+n+' Arm']) for n in ('Left','Right')]
def tree(o):v,f=exact(o);return BVHTree.FromPolygons(v,f)
for f in range(297,537):
 s.frame_set(f+1);update();T=tree(tor)
 for n,arm,o in fixes:
  A=tree(arm);h=shoulder(n);p=A.find_nearest(h)[0];q=T.find_nearest(p)[0];d=p-q;mid=(p+q)*.5
  if d.length<.001:d=V((1,0,0))
  o.matrix_world=Matrix.Translation(mid)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((.25,.25,d.length*.5+.17,1));update();o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1);o.keyframe_insert('scale',frame=f+1)
# Source ball from left, actual source 461 collision with real torso surface followed by left/down rebound.
s.frame_set(444);previous=ball.location.copy();s.frame_set(462);update();rad=B.data.objects['DS.ball leather'].dimensions.x*.5
az=math.radians(-140);dv=V((math.cos(az),math.sin(az),0));rt=V((-dv.y,dv.x,0));test=D.location-rt*5.5+dv*.68+V((0,0,6.20));q=tree(tor).find_nearest(test)[0];hit=q+(test-q).normalized()*(rad*.94)
for f in range(444,480):
 s.frame_set(f+1)
 if f<=461:
  t=(f-443)/18;p=previous.lerp(hit,t);p.z+=.26*math.sin(math.pi*t)
 else:t=(f-461)/18;p=hit-rt*(4.0*t)+dv*.16*t+V((0,0,-5.1*t));p.z=max(rad+.04,p.z)
 ball.location=p;ball.keyframe_insert('location',frame=f+1)
# Camera source first near right pillar and side-on impact direction. Preserve already corrected wide source shot and head-first landing.
keys=[]
p0,r0,m0=fit(297,135,5,.47,.36,.48,25);p1,r1,m1=fit(384,135,5,.48,.36,.48,25);keys +=[(297,p0,r0,m0),(384,p1,r1,m1)]
p0,r0,m0=fit(444,-140,4,.89,.55,.57,31);p1,r1,m1=fit(479,-140,4,.89,.55,.57,31);keys +=[(444,p0,r0,m0),(479,p1,r1,m1)]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if 298<=p.co.x<=385 or 445<=p.co.x<=480:fc.keyframe_points.remove(p)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for p in list(fc.keyframe_points)[::-1]:
   if 298<=p.co.x<=385 or 445<=p.co.x<=480:fc.keyframe_points.remove(p)
for f,p,r,m in keys:C.location=p;C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for p in fc.keyframe_points:
   if 298<=p.co.x<=537:p.interpolation='LINEAR'
s.frame_set(322);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R15C_S02.blend'),compress=True,relative_remap=False);(P/'qa/R15C_S02_ball_physical.json').write_text(json.dumps({'contact_ordinal':461,'actual_torso_surface':list(q),'ball_center':list(hit),'actual_radius':rad},indent=2))
