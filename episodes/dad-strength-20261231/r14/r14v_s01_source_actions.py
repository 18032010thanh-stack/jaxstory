import os
import bpy as B, math,json,os
from pathlib import Path
from mathutils import Vector as V, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;D=B.data.objects['DAD | R6'];C=s.camera;gr=B.data.objects['DS.fridge grip'];brush=B.data.objects['DS.brush handle'];L=B.data.objects['R14.weak sculpt Left Hand'];R=B.data.objects['R14.weak sculpt Right Hand'];sg=B.data.objects['DS.help sign'];pb=D.pose.bones
# Entire S01 source logical scene. Existing U accepted g236..296 unchanged, no global retime. First four source shots authored
# from ordered real source frames (source cuts g0,50,106,168,236), native R6 rest/bones/parents/raw meshes preserved.
# Source bathroom sink original approved CC0 orientation, same gray source cabinet material. Source toothbrush lies on top.
sink=B.data.objects['DS.bath sink'];sink.location=(38.2,1.7,0);sink.rotation_euler.z=0
bristles=B.data.objects['DS.bristles'];brush.location+=V((-.33,.8,0));bristles.location+=V((-.33,.8,0))
# Source first shot has small red/green fruit on a white plate on the far end of the real marble counter, out of outro crop.
fr=[o for o in B.data.objects if o.name.startswith('DS.counter fruit')]
for i,o in enumerate(fr):o.location=(9.20+.22*i,-2.02+.16*(i%2),3.35)
def box(n,loc,dim,mat):
 B.ops.mesh.primitive_cube_add(size=1,location=loc);o=B.context.object;o.name='R14V '+n;o.dimensions=dim;B.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
paper=B.data.materials['DS.porcelain'];blue=B.data.materials.get('DS.glacier cabinet');wood=B.data.materials.get('DS.walnut')
plate=box('source plate',(9.38,-1.98,3.065),(1.32,.89,.11),paper);be=plate.modifiers.new('rounded source plate','BEVEL');be.width=.075;be.segments=3
# Source HELP room: pink seat behind-right, blue rug/short wood coffee table left; actor falls forward of both on real wood.
so=B.data.objects.get('DS.sofa')
if so:so.location=(82.35,4.2,0);so.scale*=.82
if blue and wood:
 box('source blue lounge rug',(75.3,1.65,.042),(5.75,3.85,.045),blue)
 box('source lounge low wood tabletop',(75.5,2.25,1.70),(3.7,1.65,.22),wood)
 for x in [74.0,77.0]:
  for y in [1.63,2.87]:box('source wood coffee table leg',(x,y,.83),(.16,.16,1.66),wood)
# Keep E's accepted local kitchen source-light recipe for both visits to same physical kitchen, no change to exterior g297+.
sun=B.data.objects['DS.direct sunshine'].data
for f,e in [(1,2.1),(106,2.1),(107,2.1),(168,2.1),(169,2.1),(236,2.1),(237,2.1),(297,2.1),(298,3.1)]:sun.energy=e;sun.keyframe_insert('energy',frame=f)
for fc in sun.animation_data.action.fcurves:
 for p in fc.keyframe_points:p.interpolation='CONSTANT'
# Native weak display helpers already in U: original armature untouched; dynamically reset action pose only. Cache local means.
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
rec={'fridge_grip':[],'brush_tug':[],'help_grip':[]};black=D.matrix_world.to_quaternion()
# Kitchen first source pose: feet planted, waist hinge forward independent of leg axis, source side profile and actual lower handle.
yaw=math.radians(108)
for f in range(106):
 u=smooth((f-75)/9)
 if f<=74:
  fw,axis=start(f,(2.05,-1.70,.74),yaw,0,math.radians(16+2*math.sin(f*.13)),math.radians(23))
  direction(pb['Left Leg'],V((0,0,-1))-.05*fw);direction(pb['Right Leg'],V((0,0,-1))+.07*fw);floor()
  t=centre(gr);t.z-=.42;t.y-=.06
  for it in range(5):
   aim(pb['Right Arm'],R,t);d=t-centre(R)
   if it<4:D.location.x+=max(-.44,min(.44,d.x))*.84;D.location.y+=max(-.44,min(.44,d.y))*.84;update()
  sh=shoulder('Left')
  lt=sh+fw*.45+V((0,0,-2.95)) if f<50 else sh-fw*(1.7+.34*math.sin((f-50)*.08))+V((0,0,.82));aim(pb['Left Arm'],L,lt);floor();aim(pb['Right Arm'],R,t);key()
  if f%3==0 or f==74:rec['fridge_grip'].append({'ordinal':f,'surface_gap':surface(R,gr),'feet_min_before_last_ground':min((o.matrix_world@v.co).z for o in legs for v in o.data.vertices)})
 else:
  fw,axis=start(f,(2.2- .85*u,-1.85-.22*u,.70),yaw,0,math.radians(12-24*u),math.radians(12+5*u))
  dd=V((0,0,-1))*(1-u)+fw*u+V((0,0,-.075*u));direction(pb['Left Leg'],dd+V((-.035,0,0)));direction(pb['Right Leg'],dd+V((.035,0,0)));floor()
  lift=1-.28*smooth((f-96)/9)
  for n,o,sgn in [('Left',L,-1),('Right',R,1)]:
   sh=shoulder(n);aim(pb[n+' Arm'],o,sh+fw*(1.55+1.3*(1-lift))+V((0,0,2.65*lift))+axis*(.19*sgn))
  key()
# Actual two hands at one stationary brush near the same physical sink, feet down. Source profile leans AWAY progressively.
for f in range(106,168):
 u=smooth((f-141)/26);fw,axis=start(f,(40.65-.16*u,.12,.74),math.radians(-90),0,math.radians(-6-12*u),math.radians(5+6*u))
 direction(pb['Left Leg'],V((0,0,-1)));direction(pb['Right Leg'],V((0,0,-1)));floor();q=centre(brush);tL=q+V((.21,-.14,.10));tR=q+V((.42,.13,.10))
 for it in range(6):
  aim(pb['Left Arm'],L,tL);aim(pb['Right Arm'],R,tR);d=(tL-centre(L)+tR-centre(R))*.5
  if it<5:D.location.x+=max(-.25,min(.25,d.x))*.78;D.location.y+=max(-.25,min(.25,d.y))*.78;update()
 floor();aim(pb['Left Arm'],L,tL);aim(pb['Right Arm'],R,tR);key()
 if f%3==1 or f in [106,167]:rec['brush_tug'].append({'ordinal':f,'left_surface_gap':surface(L,brush),'right_surface_gap':surface(R,brush),'left_centre_target':(centre(L)-tL).length,'right_centre_target':(centre(R)-tR).length})
# Weak Dad help gag. Native left shoulder action is source raised/balancing, hand holds physical pole before and during real
# backward fall onto wood, source room behind and camera moves out. Sign stays attached by matching actual hand world grip.
for f in range(168,236):
 u=smooth((f-198)/12);yaw0=math.radians(-26*u);fw,axis=start(f,(80-.32*u,-.25-.78*u,.74),yaw0,math.radians(-87*u),math.radians(-5-5*u),math.radians(0))
 if u<.001:
  direction(pb['Left Leg'],V((0,0,-1)));direction(pb['Right Leg'],V((0,0,-1)));floor();p=shoulder('Left');aim(pb['Left Arm'],L,p+V((-2.55,-.1,.32+.32*smooth((f-189)/8))));p=shoulder('Right');aim(pb['Right Arm'],R,p+V((.75,-.05,-2.35+4.1*smooth((f-176)/18))))
 else:
  # World body is laid under source backward fall. Legs follow original native rest axes and hands move up relative torso.
  pb['Left Leg'].rotation_quaternion=Quaternion((0,1,0),.05);pb['Right Leg'].rotation_quaternion=Quaternion((0,1,0),-.06);update()
  p=shoulder('Left');aim(pb['Left Arm'],L,p+V((-1.65,-.15,2.20)));p=shoulder('Right');aim(pb['Right Arm'],R,p+V((1.25,-.05,2.15)));floor(True)
 # Source physical sign pole grip near its lower end, sign face above and slightly offset toward body. Pole follows actual
 # evaluated left palm; root rotations are genuine rigidity, no prop stretch or frame reuse.
 p=centre(L);a=-.47*u;rot=Matrix.Rotation(a,3,'X');offset=rot@V((0,0,.22));sg.location=p-offset;sg.rotation_euler=(a,0,.07*u);sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update();key()
 if f%3==0 or f in [168,197,198,210,235]:rec['help_grip'].append({'ordinal':f,'left_palm_to_pole_local_grip':(centre(L)-(sg.matrix_world@V((0,0,.22)))).length})
# Small source cyan sweat droplets over native weak head in the three observed struggling beats. Actual 3D props/bob, not
# burned-in source pixels. Off-screen outside S01 weak sequence, no face/rig change.
sm=B.data.materials.new('R14V source cyan sweat');sm.use_nodes=True;sh=sm.node_tree.nodes.get('Principled BSDF');sh.inputs['Base Color'].default_value=(.045,.42,.80,1);sh.inputs['Roughness'].default_value=.27
sweat=[]
for i in range(4):
 B.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1);o=B.context.object;o.name=f'R14V source sweat drop {i}';o.scale=(.10,.10,.18);o.data.materials.append(sm);sweat.append(o)
for f in [0,47]+list(range(48,236))+[236,2915]:
 s.frame_set(f+1);head=D.matrix_world@pb['Head'].head
 for i,o in enumerate(sweat):
  if f<48 or f>=236:o.location=(0,-90,-34)
  else:o.location=head+V((-.47+.31*i,-.24+.10*(i%2),1.48+.45*(i%2)+.14*math.sin(f*.17+i)))
  o.keyframe_insert('location',frame=f+1)
# Exact source camera shot map: actor and source physical landmarks from real source frames. No new shot boundaries.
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
keys=[]
def still(g,a,z,*args):p,r,m=fit(g,*args);keys.extend([(a,p,r,m),(z,p,r,m)])
still(24,0,49,-63,8,.65,.29,.48,26)
p0,r0,m0=fit(60,-73,22,.69,.42,.56,25);p1,r1,m1=fit(90,-73,22,.48,.44,.62,25);keys +=[(50,p0,r0,m0),(74,p0,r0,m0),(84,p1,r1,m1),(105,p1,r1,m1)]
still(130,106,167,-83,25,.67,.62,.42,20)
p0,r0,m0=fit(192,-90,3,.66,.49,.57,27);p1,r1,m1=fit(198,-90,9,.45,.49,.58,26);p2,r2,m2=fit(204,-90,16,.34,.48,.61,24);p3,r3,m3=fit(210,-90,21,.28,.47,.62,24);keys +=[(168,p0,r0,m0),(197,p0,r0,m0),(198,p1,r1,m1),(204,p2,r2,m2),(210,p3,r3,m3),(235,p3,r3,m3)]
for fc in C.animation_data.action.fcurves:
 if fc.data_path in ('location','rotation_euler'):
  for p in list(fc.keyframe_points)[::-1]:
   if p.co.x<=236:fc.keyframe_points.remove(p)
for fc in C.data.animation_data.action.fcurves:
 if fc.data_path=='lens':
  for p in list(fc.keyframe_points)[::-1]:
   if p.co.x<=236:fc.keyframe_points.remove(p)
for f,p,r,m in keys:C.location=p;C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for p in fc.keyframe_points:
   if p.co.x<=236:p.interpolation='LINEAR'
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14V_S01.blend'),compress=True,relative_remap=False);(P/'qa/R14V_S01_source_physical_contact.json').write_text(json.dumps(rec,indent=2))
