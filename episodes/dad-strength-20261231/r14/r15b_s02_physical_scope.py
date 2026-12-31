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
# Bounded source-art/causality group from real R15 canaries, not whole-revision reset.
Son=B.data.objects['Son'];Bro=B.data.objects['Brother'];Y=B.data.objects['Baby'];ball=B.data.objects['DS.soccer ball'];sg=B.data.objects['DS.back sign'];pole=B.data.objects['DS.back sign pole'];tor=B.data.objects['R14.weak sculpt Torso']
# Move the three existing roadside foreground maple clusters BEHIND the source camera. All source-native foliage remains physical.
for i in range(27,36):B.data.objects[f'DS.canopy.{i:03d}'].location.y+=11.0
for i in range(9,12):B.data.objects[f'DS.maple trunk.{i:03d}'].location.y+=11.0
# Real object-level override previously left outdoor path yellow. Assign the already calibrated source concrete to exact path surfaces.
m=B.data.materials['DS.walkway']
for name in ['DS.gate crosspath','DS.path family','R15 source outside sidewalk','R15 source curb']:
 o=B.data.objects[name];o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
m=B.data.materials['R14 source-compatible tiled original grass'];nt=m.node_tree;n=nt.nodes.get('Principled BSDF');l=n.inputs['Base Color'].links[0];src=l.from_socket;nt.links.remove(l);v=nt.nodes.new('ShaderNodeHueSaturation');v.inputs['Saturation'].default_value=1.28;v.inputs['Value'].default_value=.78;nt.links.new(src,v.inputs['Color']);nt.links.new(v.outputs[0],n.inputs['Base Color'])
# Source green turf extends up to small catch bush before the orange playmat, rather than giant bush sitting on orange field.
field=B.data.objects['R14.source playground rubber'];field.location.x=193.0;field.dimensions.x=9.0
for name in ['R14.playground edging x','R14.playground edging y','R14.playground edging y.001']:
 o=B.data.objects[name]
 if name.endswith(' x'):o.location.x=188.48
 else:o.location.x=193.0;o.dimensions.x=9.2
target=V((187.65,4.10,2.45))
hedges=[o for o in B.data.objects if o.name.startswith('DS.grounded catch hedge.')];oldc=sum((o.location for o in hedges),V())/len(hedges)
for o in hedges:
 old=o.location.copy();o.location=V((target.x+(old.x-oldc.x)*.47,target.y+(old.y-oldc.y)*.49,old.z*.66));o.scale.x*=.55;o.scale.y*=.55;o.scale.z*=.66
# Source true sign is in Dad's visible LEFT-side hand, not Baby. Earlier right member covered source Babe and fell behind body.
fixes=[(n,B.data.objects['R14.weak sculpt '+n+' Arm'],B.data.objects['DS.weak cloth shoulder '+n+' Arm']) for n in ('Left','Right')]
def tree(o):v,f=exact(o);return BVHTree.FromPolygons(v,f)
def reattach(f):
 T=tree(tor)
 for n,arm,o in fixes:
  A=tree(arm);h=shoulder(n);p=A.find_nearest(h)[0];q=T.find_nearest(p)[0];d=p-q;mid=(p+q)*.5
  if d.length<.001:d=V((1,0,0))
  o.matrix_world=Matrix.Translation(mid)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((.27,.27,d.length*.5+.17,1));update();o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1);o.keyframe_insert('scale',frame=f+1)
def centroid(o):e=o.evaluated_get(B.context.evaluated_depsgraph_get());return sum((e.matrix_world@V(v) for v in e.bound_box),V())/8
hair=B.data.objects['Pal Hair | 63690008'];rec={'sign':[],'flight':[]}
for f in range(297,537):
 s.frame_set(f+1);update()
 if f<385:angles=(.13,math.radians(151),math.radians(153));g=1.55
 elif f<444:angles=(.13,math.radians(151),0);g=1.55
 elif f<480:
  u=smooth((f-460)/7);angles=(.13,math.radians(151-35*u),0);g=1.55+.35*u
 else:
  a=smooth((f-480)/17);b=smooth((f-487)/10)
  # Correct actual source head-first plant to one grounded bush, legs still upward, no slide across turf after source arrival.
  if b>0:
   oldhead=centroid(hair);r=D.rotation_euler.copy();nr=Euler((math.radians(-171),.10,.20),'XYZ');D.rotation_euler=r.to_quaternion().slerp(nr.to_quaternion(),b).to_euler();update()
   # same source native legs, now nearly vertical above tree; no rig or geometry editing.
   for n,sgn in [('Left',-1),('Right',1)]:
    v=(D.matrix_world.to_quaternion()@(pb[n+' Leg'].tail-pb[n+' Leg'].head)).normalized().lerp(V((.08*sgn,0,1)),b);direction(pb[n+' Leg'],v)
   desired=oldhead.lerp(target+V((0,0,.14*math.sin((f-497)*.43)*max(0,1-(f-497)/8))),b);D.location+=desired-centroid(hair);update()
   sh=shoulder('Left');p0=centre(L);p1=sh+V((-.18,-2.72,-1.55));aim(pb['Left Arm'],L,p0.lerp(p1,b));key();reattach(f)
   rec['flight'].append({'ordinal':f,'hair_center':list(centroid(hair)),'actual_source_bush_target':list(target)})
  angles=(.12*a-.32*(1-a),math.radians(116*(1-a)+3*a),.03*a);g=1.90*(1-a)+.50*a
 # The real pole always anchored to evaluated left palm.
 p=centre(L);r=Euler(angles,'XYZ');sg.rotation_euler=r;sg.location=p-r.to_matrix()@V((0,0,g));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update();rec['sign'].append({'ordinal':f,'left_grip_gap':(p-sg.matrix_world@V((0,0,g))).length})
# Source ball geometric child sphere, NOT root empty dimensions. Correct to source diameter ~head-width 1.12 world.
s.frame_set(462);scale=ball.scale.copy();ball.scale=scale*1.35;update();body=B.data.objects['DS.ball leather'];radius=body.dimensions.x*.5
for f,t in [(297,1.),(298,1.35),(537,1.35),(538,1.)]:ball.scale=scale*t;ball.keyframe_insert('scale',frame=f)
s.frame_set(462);update();test=D.location+V((-5.5,-1.0,6.20));T=tree(tor);nearest=T.find_nearest(test);q=nearest[0];out=(test-q).normalized();hit=q+out*(radius*.94)
rec['ball_contact']={'ordinal':461,'ball_actual_leather_radius':radius,'actual_torso_surface':list(q),'ball_center':list(hit)}
for f in range(385,480):
 s.frame_set(f+1)
 if f<=424:p=V((164.0,5.75,1.1))
 elif f<=443:
  t=(f-425)/18;p=V((166.8,5.75,1.8)).lerp(hit+V((-3.8,0,.55)),t);p.z+=.80*math.sin(math.pi*t)
 elif f<=461:
  t=(f-443)/18;p=(hit+V((-3.8,0,.55))).lerp(hit,t);p.z+=.26*math.sin(math.pi*t)
 else:
  t=(f-461)/18;p=hit+V((-4.0*t,-.22*t,-5.1*t));p.z=max(radius+.04,p.z)
 ball.location=p;ball.keyframe_insert('location',frame=f+1)
# Source first camera near road, not behind trees. Second camera oblique path with actual bench sliding left.
keys=[]
p0,r0,m0=fit(297,48,5,.47,.36,.48,25);p1,r1,m1=fit(384,48,5,.48,.36,.48,25);keys +=[(297,p0,r0,m0),(384,p1,r1,m1)]
p0,r0,m0=fit(385,-104,7,.34,.65,.45,34);p1,r1,m1=fit(443,-99,7,.39,.65,.45,34);keys +=[(385,p0,r0,m0),(443,p1,r1,m1)]
# Source side impact open camera sees ball to left of Dad and playground to right; keep same lens, slight lower angle.
p0,r0,m0=fit(444,-90,4,.89,.55,.57,31);p1,r1,m1=fit(479,-90,4,.89,.55,.57,31);keys +=[(444,p0,r0,m0),(479,p1,r1,m1)]
# Keep established wide source camera and actual playground context; center inverted source landing and gate.
p=V((183.0,-21.0,8.6));r=(V((186.8,4.1,5.15))-p).to_track_quat('-Z','Y').to_euler();keys +=[(480,p,r,33),(536,p,r,33)]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if 298<=p.co.x<=537:fc.keyframe_points.remove(p)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for p in list(fc.keyframe_points)[::-1]:
   if 298<=p.co.x<=537:fc.keyframe_points.remove(p)
for f,p,r,m in keys:C.location=p;C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for p in fc.keyframe_points:
   if 298<=p.co.x<=537:p.interpolation='LINEAR'
s.frame_set(322);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R15B_S02.blend'),compress=True,relative_remap=False);(P/'qa/R15B_S02_source_physical.json').write_text(json.dumps(rec,indent=2))
