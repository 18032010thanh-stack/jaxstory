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
# S03 source g537..860, native scene1/2 frozen raw. Five source views: shield / kicks / bounce / eat / goal safe.
Son=B.data.objects['Son'];Bro=B.data.objects['Brother'];Y=B.data.objects['Baby'];K=B.data.objects['Student Blond'];Vendor=B.data.objects['Student White'];ball=B.data.objects['DS.soccer ball'];sg=B.data.objects['DS.back sign'];pole=B.data.objects['DS.back sign pole'];tor=B.data.objects['R14.weak sculpt Torso'];ids=[1,5,8,14,16,17,18,20,23,25,39,44,47,52,59,88,98,99,102,121,133,137,116,95]
def expr(name,i,f):
 m=B.data.materials['DS.Native Misc '+name];v=next(n for n in m.node_tree.nodes if n.type=='MAPPING').inputs['Location'];j=ids.index(i);v.default_value=(j%6/6,(3-j//6)/4,0);v.keyframe_insert('default_value',frame=f+1)
def move(o,p,yaw,f):o.location=p;o.rotation_euler=(0,0,yaw);o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_euler',frame=f+1);update()
def geo(o):
 e=o.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();a=[e.matrix_world@v.co for v in m.vertices];fs=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return a,fs
def mesh(o):return geo(o)[0]
def cent(o):v=mesh(o);return sum(v,V())/len(v)
def tree(o):v,f=geo(o);return BVHTree.FromPolygons(v,f)
def ep(root,n):return next(o for o in root.children if o.type=='EMPTY' and (root.name+' '+n)==o.name.split('.')[0])
def palm(root,n):
 o=ep(root,n+' Arm');h=B.data.objects[root.name+' | '+n+' Arm'];a=mesh(h);p=o.matrix_world.translation;q=sorted(a,key=lambda v:(v-p).length,reverse=True)[:max(1,len(a)//3)];return sum(q,V())/len(q)
def aimcast(root,n,t):
 o=ep(root,n+' Arm');p=o.matrix_world.translation.copy();a=palm(root,n)-p;b=V(t)-p
 if a.length>.01 and b.length>.01:o.matrix_world=Matrix.Translation(p)@a.rotation_difference(b).to_matrix().to_4x4()@Matrix.Translation(-p)@o.matrix_world;o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
def leg(root,n,x):
 o=ep(root,n+' Leg');o.rotation_quaternion=Euler((math.radians(x),0,0),'XYZ').to_quaternion();o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
def ground_cast(root,f):
 z=min(v.z for n in ['Left','Right'] for v in mesh(B.data.objects[root.name+' | '+n+' Leg']));root.location.z+=.06-z;root.keyframe_insert('location',frame=f+1);update()
def arms_out(root,amount=1):
 fw=root.matrix_world.to_quaternion()@V((0,-1,0));r=root.matrix_world.to_quaternion()@V((1,0,0))
 for n,sgn in [('Left',-1),('Right',1)]:
  p=ep(root,n+' Arm').matrix_world.translation;aimcast(root,n,p+r*(sgn*1.78*amount)+fw*.35+V((0,0,.02)))
def arm_low(root):
 for n in ['Left','Right']:
  p=ep(root,n+' Arm').matrix_world.translation;aimcast(root,n,p+V((0,0,-1.9)))

M=B.data.objects['Mom'];MH=B.data.objects['Mom | Head'];Tor=B.data.objects['R14.weak sculpt Torso'];mhead=ep(M,'Head')
# Source cornflower knit texture richer at matched close scale, average color unchanged, no exposure/black wardrobe grade.
m=B.data.materials['R17 source Karen cornflower rib knit'];nt=m.node_tree
r=next(n for n in nt.nodes if n.type=='VALTORGB');r.color_ramp.elements[0].color=(.016,.058,.248,1);r.color_ramp.elements[1].color=(.043,.148,.478,1)
for n in nt.nodes:
 if n.type=='BUMP':n.inputs['Strength'].default_value=.24;n.inputs['Distance'].default_value=.026
 if n.type=='VECT_MATH' and n.operation=='MULTIPLY':n.inputs[1].default_value=(48,15,2.8)
# Source small pale lavender collar petal rather than oversized bright circles.
for o in M.children_recursive:
 if o.name.startswith('R17 source collar petal'):
  o.data=o.data.copy();mid=sum((v.co for v in o.data.vertices),V())/len(o.data.vertices)
  for v in o.data.vertices:v.co=mid+(v.co-mid)*.62
b=B.data.materials['R17 source pale lavender collar'].node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.22,.26,.46,1)
# Existing approved blonde donor bob: source asym swept left/right, only physical front locks/fringe adjusted.
for o in M.children_recursive:
 if o.type=='MESH' and o.name.startswith('R14 Karen source bob'):
  if 'fringe' in o.name or 'face lock' in o.name:
   o.data=o.data.copy()
   for v in o.data.vertices:
    # Sweep frontal strands toward source viewer left and retain scalp/side attachment.
    t=smooth((.60-v.co.z)/.75)
    if 'fringe' in o.name:v.co.x-=.115*t
    elif 'face lock -1:' in o.name:v.co.x+=.065*t;v.co.z-=.075*t
    elif 'face lock 1:' in o.name:v.co.z+=.075*t
# Source final side-eyed smug (narrow asymmetric eye line/pupil, same physical face ink/native head).
for o in MH.children_recursive:
 if 'R17 Karen smug eye' in o.name and o.type=='CURVE':
  for sp in o.data.splines:
   z=sum(p.co.z for p in sp.points)/len(sp.points)
   for p in sp.points:p.co.z=z+(p.co.z-z)*.70
 elif 'R17 Karen pupil smug' in o.name and o.type=='MESH':
  o.location.x-=.035
# Close source first approach/final body 3/4 and angled head: source silent face readable.
def armrest(n,sgn,swing=0):
 o=ep(M,n+' Arm');o.rotation_quaternion=Euler((swing,sgn*.065,0),'XYZ').to_quaternion();o.keyframe_insert('rotation_quaternion',frame=s.frame_current);update()
for g in list(range(861,906))+list(range(1192,1227)):
 s.frame_set(g+1);u=smooth((g-861)/20)
 M.rotation_euler=(0,0,math.radians(48+15*u if g<906 else 30));M.keyframe_insert('rotation_euler',frame=g+1);mhead.rotation_quaternion=Euler((0,0,math.radians(-16 if g<906 else -5)),'XYZ').to_quaternion();mhead.keyframe_insert('rotation_quaternion',frame=g+1);update()
 for n,sgn in [('Left',-1),('Right',1)]:armrest(n,sgn,sgn*.18*math.sin((g-861)*.42)*(1-smooth((g-871)/9)) if g<906 else .015)
 if g>=1192:
  # Source angry Brother visible behind right shoulder, NOT hidden by source Karen's body.
  move(Bro,(182.10,3.8,2.76),.10,g);ground_cast(Bro,g);expr('Brother',18,g);arm_low(Bro)
# Source isolated Son close: black original hair/hoodie, local neutral visible tan face, one distinctive objection gesture.
black=B.data.materials.new('R17E source true black Son hair');black.use_nodes=True;n=black.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(.0007,.0007,.0008,1);n.inputs['Roughness'].default_value=.58;n.inputs['Specular IOR Level'].default_value=.045
for o in Son.children_recursive:
 if o.type=='MESH' and any(a in o.name.lower() for a in ('hair','crop','curl')):
  for z in o.material_slots:z.link='OBJECT';z.material=black
d=B.data.lights.new('R17E source narrator neutral face light','AREA');d.shape='DISK';d.size=5.8;d.color=(1,.98,.92);o=B.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=(171.1,1.1,7.2);o.rotation_euler=(V((171.5,-3.7,3.8))-o.location).to_track_quat('-Z','Y').to_euler()
for g,e in ((1047,0),(1048,1050),(1083,1050),(1084,0)):d.energy=e;d.keyframe_insert('energy',frame=g+1)
for fc in d.animation_data.action.fcurves:
 for p in fc.keyframe_points:p.interpolation='CONSTANT'
for g in range(1048,1084):
 s.frame_set(g+1);o=ep(Son,'Right Arm');o.rotation_quaternion=(1,0,0,0);update();sh=o.matrix_world.translation;fw=Son.matrix_world.to_quaternion()@V((0,-1,0));rr=Son.matrix_world.to_quaternion()@V((1,0,0));aimcast(Son,'Right',sh+V((0,0,-1.85))+fw*.27-rr*.12)
 # Screen-left raised arm maintained from accepted objection beat.
# Source falling sign stays above torso and back from mouth. Preserve root flight and physical timing; only left holder angle/pole position.
for g in range(1020,1048):
 s.frame_set(g+1);update();u=smooth((g-1020)/10);p=centre(L)+V((-.85*u,0,.40*u));aim(pb['Left Arm'],L,p);pb['Left Arm'].keyframe_insert('rotation_quaternion',frame=g+1);update();qr=sg.rotation_euler.to_quaternion();sg.location=centre(L)-qr@V((0,0,1.55));sg.keyframe_insert('location',frame=g+1)
def bounds(root):
 d=B.context.evaluated_depsgraph_get();v=[]
 for o in [root]+list(root.children_recursive):
  if o.type=='MESH' and not o.hide_render:
   e=o.evaluated_get(d);v.extend(e.matrix_world@V(c) for c in e.bound_box)
 return v
def groupfit(g,roots,az,el,h,x,y,foc,wmax=.96):
 s.frame_set(g+1);update();q=[v for root in roots for v in bounds(root)];mid=V([(min(p[k] for p in q)+max(p[k] for p in q))/2 for k in range(3)]);a,e=map(math.radians,(az,el));dv=V((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)));rot=(-dv).to_track_quat('-Z','Y');rt=rot@V((1,0,0));up=rot@V((0,1,0));lens=foc/36;dist=max(3,(max(up.dot(p) for p in q)-min(up.dot(p) for p in q))*lens/h);shift=V()
 for i in range(10):
  org=mid+dv*dist+shift;pr=[]
  for p in q:
   t=p-org;z=max(.5,-t.dot(dv));pr.append((.5+t.dot(rt)*lens*1.7777778/z,.5-t.dot(up)*lens/z))
  l,r,t,b=min(v[0] for v in pr),max(v[0] for v in pr),min(v[1] for v in pr),max(v[1] for v in pr)
  dist*=max(.6,min(1.6,max((b-t)/h,(r-l)/wmax)));unit=dist/lens;shift+=rt*((l+r)/2-x)*unit*.5625*.9+up*(y-(t+b)/2)*unit*.9
 return org,rot.to_euler(),foc
def at(g,p,look,l):
 return(g,V(p),(V(look)-V(p)).to_track_quat('-Z','Y').to_euler(),l)


keys=[]
def k(g,*args):keys.append((g,*groupfit(g,*args)))
# Source camera 3/4 approach, eyes visible and source Dad enters screen-right.
for g in (861,880,905):k(g,[M],-58,7,.43,.49,.49,24,.83)
# Source falling camera from opposite side of actual existing playground, crop gate and don't put shrub across face.
for g in (1000,1014,1028,1047):k(g,[D],-140,14,.60,.37,.61,22,1.08)
# Source Son front three-quarter (face key), real bench behind.
p,r,l=groupfit(1065,[Son],87,7,.60,.48,.58,26,.91);keys +=[(1048,p,r,l),(1083,p,r,l)]
# Source final Mom 3/4, smaller group framing and visibly angry head behind on right.
for g,h in [(1192,.55),(1226,.65)]:k(g,[M],-86,8,h,.43,.54,25,.82)
ranges=[(861,905),(1000,1083),(1192,1226)]
for a,paths in [(C.animation_data.action,('location','rotation_euler')),(C.data.animation_data.action,('lens',))]:
 for fc in a.fcurves:
  if fc.data_path in paths:
   for q in list(fc.keyframe_points)[::-1]:
    if any(lo+1<=q.co.x<=hi+1 for lo,hi in ranges):fc.keyframe_points.remove(q)
for g,p,r,l in keys:C.location=p;C.rotation_euler=r;C.data.lens=l;C.keyframe_insert('location',frame=g+1);C.keyframe_insert('rotation_euler',frame=g+1);C.data.keyframe_insert('lens',frame=g+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for q in fc.keyframe_points:
   if any(lo+1<=q.co.x<=hi+1 for lo,hi in ranges):q.interpolation='LINEAR'
s.frame_set(1227);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R17E_S04.blend'),compress=True,relative_remap=False)
