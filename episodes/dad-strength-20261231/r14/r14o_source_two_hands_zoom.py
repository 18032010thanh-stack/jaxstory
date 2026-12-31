import os
import bpy as B, math,json
from pathlib import Path
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];cam=s.camera;brush=B.data.objects['DS.brush handle'];L=B.data.objects['R14.weak sculpt Left Hand'];R=B.data.objects['R14.weak sculpt Right Hand']
def mesh(oo):
 e=oo.evaluated_get(B.context.evaluated_depsgraph_get());m=e.to_mesh();v=[e.matrix_world@q.co for q in m.vertices];f=[p.vertices[:] for p in m.polygons];e.to_mesh_clear();return v,f
def med(oo):
 q,f=mesh(oo);return sum(q,V((0,0,0)))/len(q)
def aim(pb,obj,tar):
 inv=D.matrix_world.inverted();o=pb.head.copy();a=inv@med(obj)-o;b=inv@V(tar)-o
 if a.length>.001 and b.length>.001:
  r=a.rotation_difference(b);pb.matrix=Matrix.Translation(o)@r.to_matrix().to_4x4()@Matrix.Translation(-o)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
def rotate(pb,axis,ang):
 axis=D.matrix_world.to_quaternion().inverted()@V(axis);p=pb.head.copy();pb.matrix=Matrix.Translation(p)@Matrix.Rotation(ang,4,axis)@Matrix.Translation(-p)@pb.matrix;pb.keyframe_insert(data_path='rotation_quaternion',frame=s.frame_current);B.context.view_layer.update()
def plantar(target=.018):
 q=[]
 for o in D.children_recursive:
  if o.type=='MESH' and not o.hide_render:
   a,_=mesh(o);q.extend(p.z for p in a)
 if q:D.location.z+=target-min(q);D.keyframe_insert(data_path='location',frame=s.frame_current);B.context.view_layer.update()
# Source pre-banana lower limbs are also visibly slender; derive displayed weak leg variants from the same approved sculpt,
# preserve raw strong legs / original R6 leg meshes, parent and armature all unchanged.
for side,sg in [('Left',-1),('Right',1)]:
 o=B.data.objects[side+' Leg | sculpt'];q=o.copy();q.data=o.data.copy();q.name='R14.weak slim '+side+' leg display';s.collection.objects.link(q);x0=sum(v.co.x for v in q.data.vertices)/len(q.data.vertices);y0=sum(v.co.y for v in q.data.vertices)/len(q.data.vertices)
 for v in q.data.vertices:v.co.x=x0+(v.co.x-x0)*.80;v.co.y=y0+(v.co.y-y0)*.80
 for a,hide in [(o,True),(q,False)]:
  if a.animation_data:a.animation_data_clear()
  a.hide_render=hide;a.keyframe_insert(data_path='hide_render',frame=1);a.hide_render=not hide;a.keyframe_insert(data_path='hide_render',frame=1740)
  for fc in a.animation_data.action.fcurves:
   for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
# Source lavabo long white slab extends toward foreground, with darker lower cabinet. Preserve original actual basin/sink asset.
sink=B.data.objects['DS.bath sink'];sink.rotation_euler.z=math.pi/2;sink.location.y=.8;sink.location.x=37.8
for a in sink.children_recursive:
 if a.type!='MESH':continue
 for i,m in enumerate(a.data.materials):
  if m and m.name.startswith('wood'):
   b=m.copy();b.name='R14 bath source pale gray cabinet';q=b.node_tree.nodes.get('Principled BSDF')
   for l in list(q.inputs['Base Color'].links):b.node_tree.links.remove(l)
   q.inputs['Base Color'].default_value=(.59,.60,.57,1);q.inputs['Roughness'].default_value=.83;a.data.materials[i]=b
# Move actual blue toothbrush to physical counter near Dad (same item, no copy).
bristles=B.data.objects['DS.bristles'];d=V((.33,-.8,0));brush.location+=d;bristles.location+=d
# Source f106..167 both hands straining toward one tiny brush. Real evaluated hand surfaces and a shared physical target.
proof=[]
for f in range(106,168):
 s.frame_set(f+1);u=max(0,min(1,(f-131)/36));u=u*u*(3-2*u);D.location=(40.12,.25,.72);D.rotation_euler=(0,0,math.radians(-90));D.keyframe_insert(data_path='location',frame=f+1);D.keyframe_insert(data_path='rotation_euler',frame=f+1);B.context.view_layer.update()
 tor=D.pose.bones['Torso'];tor.rotation_quaternion=(1,0,0,0);B.context.view_layer.update();rotate(tor,(0,-1,0),math.radians(-7-14*u))
 plantar(.018);q=med(brush);t1=q+V((.10,-.13,.10));t2=q+V((.17,.13,.24))
 for n in range(5):
  aim(D.pose.bones['Left Arm'],L,t1);aim(D.pose.bones['Right Arm'],R,t2);d=(t1-med(L)+t2-med(R))*.5
  if n<4:D.location.x+=max(-.26,min(.26,d.x))*.78;D.location.y+=max(-.26,min(.26,d.y))*.78;B.context.view_layer.update()
 D.keyframe_insert(data_path='location',frame=f+1);proof.append({'ordinal':f,'left_palm_to_target':(med(L)-t1).length,'right_palm_to_target':(med(R)-t2).length,'body_source_lean':u})
# Actual source Help board is offset to the pole's right (rather than centered mechanically); grip remains pole.
for n in ['DS.help sign face','DS.help sign letters']:
 o=B.data.objects.get(n)
 if o:o.location.x+=1.20
# Ground Dad after source fall/seat now that displayed leg silhouette differs, keep all original arm/body pose keyframes.
for f in list(range(76,106))+list(range(204,236)):
 s.frame_set(f+1);B.context.view_layer.update();plantar(.018)
# Source TV display is colorful blue cartoon exterior; original procedural clean face of screen, no source pixels.
# Add screen surface in native TV donor front plane; retain actual TV and credenza geometry.
t=B.data.objects.get('DS.TV')
if t:
 # Build a 3D thin screen insert with original vector shapes from generic sky and land.
 def mat(n,v):
  m=B.data.materials.new('R14.'+n);m.use_nodes=True;q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*v,1);q.inputs['Emission Color'].default_value=(*v,1);q.inputs['Emission Strength'].default_value=.2;return m
 blue=mat('source TV sky',(0.09,.45,.72));green=mat('source TV grass',(.10,.52,.14));yellow=mat('source TV icon',(.88,.56,.04));dark=mat('source TV frame',(.02,.025,.025))
 q=[]
 for o in t.children_recursive:
  if o.type=='MESH':
   eo=o.evaluated_get(B.context.evaluated_depsgraph_get());q += [eo.matrix_world@V(v) for v in eo.bound_box]
 if q:
  mi=V([min(v[i] for v in q) for i in range(3)]);ma=V([max(v[i] for v in q) for i in range(3)]);cx=(mi.x+ma.x)/2;cz=(mi.z+ma.z)/2;w=(ma.x-mi.x)*.86;h=(ma.z-mi.z)*.69;yy=mi.y-.015
  def rect(n,l,b,r,tt,mat,depth=0):
   m=B.data.meshes.new(n);m.from_pydata([(l,yy-depth,b),(r,yy-depth,b),(r,yy-depth,tt),(l,yy-depth,tt)],[],[(0,1,2,3)]);m.materials.append(mat);o=B.data.objects.new(n,m);s.collection.objects.link(o)
  rect('R14 TV exterior sky',cx-w/2,cz-h/2,cx+w/2,cz+h/2,blue,.01);rect('R14 TV exterior garden',cx-w/2,cz-h/2,cx+w/2,cz-h*.23,green,.02)
  pts=[(cx+w*.22,yy-.03,cz+h*.19)]+[(cx+w*.22+.17*h*math.cos(i*math.pi/8),yy-.03,cz+h*.19+.17*h*math.sin(i*math.pi/8)) for i in range(16)];m=B.data.meshes.new('R14 TV round icon');m.from_pydata(pts,[],[(0,1+i,1+(i+1)%16) for i in range(16)]);m.materials.append(yellow);o=B.data.objects.new(m.name,m);s.collection.objects.link(o)
# Source camera dynamically withdraws when he falls. Original actual hard cuts remain exactly as source.
def bbox():
 d=B.context.evaluated_depsgraph_get();p=[]
 for o in D.children_recursive:
  if o.type=='MESH' and not o.hide_render:
   q=o.evaluated_get(d);p += [q.matrix_world@V(v) for v in q.bound_box]
 return p
def fit(g,az,el,h,x,y,foc):
 s.frame_set(g+1);B.context.view_layer.update();q=bbox();mid=V([(min(p[k] for p in q)+max(p[k] for p in q))/2 for k in range(3)]);az,el=map(math.radians,(az,el));dv=V((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)));ro=(-dv).to_track_quat('-Z','Y');rt=ro@V((1,0,0));up=ro@V((0,1,0));lens=foc/36;height=max(up.dot(p) for p in q)-min(up.dot(p) for p in q);dist=height*lens/h;shift=V((0,0,0))
 for i in range(8):
  org=mid+dv*dist+shift;proj=[]
  for p in q:
   t=p-org;z=-t.dot(dv);proj.append((.5+t.dot(rt)*lens*1.7777778/z,.5-t.dot(up)*lens/z))
  l,r,t,b=min(v[0] for v in proj),max(v[0] for v in proj),min(v[1] for v in proj),max(v[1] for v in proj);dist*=max(.6,min(1.5,(b-t)/h));unit=dist/lens;shift+=rt*((l+r)/2-x)*unit*.5625*.9+up*(y-(t+b)/2)*unit*.9
 return g+1,org,ro.to_euler(),foc
aa=[(50,-116,18,.70,.43,.56,26),(74,-116,18,.70,.44,.56,26),(84,-116,20,.49,.45,.62,26),(90,-116,20,.47,.45,.63,26),(105,-116,20,.47,.45,.63,26),(106,-79,22,.68,.62,.43,27),(130,-79,22,.68,.62,.43,27),(167,-79,22,.68,.62,.43,27),(168,-91,3,.61,.51,.56,28),(192,-91,3,.60,.51,.56,28),(198,-91,9,.42,.51,.58,27),(204,-91,19,.29,.50,.61,25),(210,-91,23,.23,.51,.63,24),(235,-91,23,.23,.51,.63,24)]
keys=[fit(*r) for r in aa]
for fc in cam.animation_data.action.fcurves:
 if fc.data_path in ['location','rotation_euler']:
  for p in list(fc.keyframe_points)[::-1]:
   if 51<=p.co.x<=236:fc.keyframe_points.remove(p)
if cam.data.animation_data:
 for fc in cam.data.animation_data.action.fcurves:
  if fc.data_path=='lens':
   for p in list(fc.keyframe_points)[::-1]:
    if 51<=p.co.x<=236:fc.keyframe_points.remove(p)
for fr,org,ro,mm in keys:
 cam.location=org;cam.rotation_euler=ro;cam.data.lens=mm;cam.keyframe_insert(data_path='location',frame=fr);cam.keyframe_insert(data_path='rotation_euler',frame=fr);cam.data.keyframe_insert(data_path='lens',frame=fr)
for fc in cam.animation_data.action.fcurves:
 for p in fc.keyframe_points:p.interpolation='LINEAR'
for fc in cam.data.animation_data.action.fcurves:
 for p in fc.keyframe_points:p.interpolation='LINEAR'
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14O.blend'),compress=True,relative_remap=False);(P/'qa/R14O_two_hand_brush.json').write_text(json.dumps(proof,indent=2))

