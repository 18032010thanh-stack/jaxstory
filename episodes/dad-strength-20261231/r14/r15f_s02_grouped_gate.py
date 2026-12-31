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
# Full actual QA R15E scoped two source blockers. Freeze exact physical hit/raised face g460..474 and final landing g497..536.
Son=B.data.objects['Son'];Bro=B.data.objects['Brother'];Y=B.data.objects['Baby'];ball=B.data.objects['DS.soccer ball'];sg=B.data.objects['DS.back sign'];tor=B.data.objects['R14.weak sculpt Torso'];hair=B.data.objects['Pal Hair | 63690008']
# Source-local physical daylight bounce under roadside arch and gate only; no global grade, no change to black wardrobe or scene1.
def area(n,p,target,power,size,col,lo,hi):
 d=B.data.lights.new(n,'AREA');d.shape='DISK';d.size=size;d.color=col;o=B.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
 for f,e in [(1,0),(lo,0),(lo+1,power),(hi+1,power),(hi+2,0),(2916,0)]:d.energy=e;d.keyframe_insert('energy',frame=f)
 for fc in d.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
area('R15F S02 roadside source face fill',(173.4,18.5,8.6),(180,12,5.0),4300,8.5,(1,.94,.88),297,384)
area('R15F S02 gate source face fill',(176,-8,10.0),(181,6.5,4.0),6500,12,(1,.96,.90),385,443)
# Clear the tiny white-haired source child in foreground, and keep the SAME pole from the native Dad LEFT palm, board to child's left.
d1=V((math.cos(math.radians(135)),math.sin(math.radians(135)),0));rt1=V((-d1.y,d1.x,0));rec={'arrival_sign':[],'late_sign':[],'launch':[]}
for f in range(297,444):
 s.frame_set(f+1);update();p=D.location.copy()
 if f<385:
  Y.location=p-rt1*2.7+d1*1.95+V((0,0,.62));cy=math.radians(225)
 else:
  Y.location=p+V((3.15,-1.45,.53));cy=0
 Y.keyframe_insert('location',frame=f+1)
 r=Euler((.13,math.radians(-151),cy),'XYZ');sg.rotation_euler=r;sg.location=centre(L)-r.to_matrix()@V((0,0,1.55));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update()
 rec['arrival_sign'].append({'ordinal':f,'left_palm_pole':(centre(L)-sg.matrix_world@V((0,0,1.55))).length})
# Source bench is stationary on left of path; exact deterministic native prop positions across public/private replay.
for i,n in enumerate(['R14 near bench donor','R14 near bench donor.001','R14 near bench donor.002','R14 near bench donor.003','R14 near bench donor.004','R14 near bench donor.005']):
 o=B.data.objects.get(n)
 if o:o.location=(171.0,(-6.9 if i<3 else -8.42+.55*(i-3)),(2.29+.385*i if i<3 else 1.73))
# Source camera gently trucks right; bench slides out left, actors' full legs and actual ball remain readable.
keys=[]
for f in [385,397,409,421,443]:
 u=smooth((f-385)/47);p=V((174.0+5.0*u,-19.5+2.5*u,7.5));q=V((179.8+1.0*u,7.0-.60*u,5.1));keys.append((f,p,(q-p).to_track_quat('-Z','Y').to_euler(),34))
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if 386<=p.co.x<=444:fc.keyframe_points.remove(p)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for p in list(fc.keyframe_points)[::-1]:
   if 386<=p.co.x<=444:fc.keyframe_points.remove(p)
for f,p,r,m in keys:C.location=p;C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for p in fc.keyframe_points:
   if 386<=p.co.x<=444:p.interpolation='LINEAR'
# From source wide left-hand field entry, continuous trajectory into separately visible left-of-actor at close cut.
# Exact evaluated contact position g460...474 (prior independent pass) preserved byte-identical outside patch.
s.frame_set(461);end=ball.location.copy();az=math.radians(-165);rt=V((-math.sin(az),math.cos(az),0));prev=end-rt*4.25+V((0,0,.58))
for f in range(425,460):
 s.frame_set(f+1)
 if f<=443:
  t=(f-425)/18;p=V((165.1,5.82,1.64)).lerp(prev,t);p.z+=.62*math.sin(math.pi*t)
 else:
  t=(f-443)/17;p=prev.lerp(end,t);p.z+=.12*math.sin(math.pi*t)
 ball.location=p;ball.keyframe_insert('location',frame=f+1)
# Late source sign remains edge-on from same physical left palm while both raised arms and face visible before cut.
for f in range(475,480):
 s.frame_set(f+1);u=smooth((f-475)/4);g=1.90;r=Euler((.10,math.radians(151-25*u),math.radians(15)),'XYZ');sg.rotation_euler=r;sg.location=centre(L)-r.to_matrix()@V((0,0,g));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update();rec['late_sign'].append({'ordinal':f,'left_palm_gap':(centre(L)-sg.matrix_world@V((0,0,g))).length})
# Source launch at 480 starts ALREADY horizontal; then spins head-first across source wide frame; exact frozen inverted endpoint unchanged.
fixes=[(n,B.data.objects['R14.weak sculpt '+n+' Arm'],B.data.objects['DS.weak cloth shoulder '+n+' Arm']) for n in ('Left','Right')]
def tree(o):v,f=exact(o);return BVHTree.FromPolygons(v,f)
def reattach(f):
 T=tree(tor)
 for n,o,h in fixes:
  A=tree(o);p=A.find_nearest(shoulder(n))[0];q=T.find_nearest(p)[0];d=p-q;mid=(p+q)*.5
  if d.length<.001:d=V((1,0,0))
  h.matrix_world=Matrix.Translation(mid)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((.25,.25,d.length*.5+.17,1));update();h.keyframe_insert('location',frame=f+1);h.keyframe_insert('rotation_euler',frame=f+1);h.keyframe_insert('scale',frame=f+1)
def centroid(o):e=o.evaluated_get(B.context.evaluated_depsgraph_get());return sum((e.matrix_world@V(v) for v in e.bound_box),V())/8
s.frame_set(498);endrot=D.rotation_euler.to_quaternion();endhead=centroid(hair)
launch=Euler((-math.pi/2,0,-math.pi/2),'XYZ').to_quaternion()
points=[(480,V((182.0,5.0,10.5))),(485,V((184.5,4.6,9.5))),(490,V((186.55,4.3,6.55))),(497,endhead)]
for f in range(480,497):
 s.frame_set(f+1);u=(f-480)/17;D.rotation_euler=launch.slerp(endrot,u).to_euler();update()
 for (a,p),(z,q) in zip(points,points[1:]):
  if a<=f<=z:target=p.lerp(q,(f-a)/(z-a));break
 D.location+=target-centroid(hair);update();key();reattach(f)
 a=smooth((f-480)/17);g=1.90*(1-a)+.50*a;r=Euler((.12*a-.32*(1-a),math.radians(116*(1-a)+3*a),.03*a),'XYZ');sg.rotation_euler=r;sg.location=centre(L)-r.to_matrix()@V((0,0,g));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update();rec['launch'].append({'ordinal':f,'hair':list(centroid(hair)),'left_palm_gap':(centre(L)-sg.matrix_world@V((0,0,g))).length})
s.frame_set(322);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R15F_S02.blend'),compress=True,relative_remap=False);(P/'qa/R15F_S02_grouped_physical.json').write_text(json.dumps(rec,indent=2))
