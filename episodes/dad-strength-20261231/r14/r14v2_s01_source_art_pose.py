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

# Source Dad's lost-strength silhouette is markedly thinner/tank darker than V: adapt ONLY existing weak display clones before
# banana, leave canonical original strong meshes/rest/parents and native hand contact geometry unchanged.
for o in D.children_recursive:
 if not o.name.startswith('R14.weak sculpt'):continue
 if 'Torso' in o.name:
  for v in o.data.vertices:
   x,y,z=v.co;v.co.x=x*.82;v.co.y=(-.23*math.tanh(-y/.23)) if y<0 else y*.84
 elif 'Arm' in o.name and 'Hand' not in o.name:
  sg0=-1 if 'Left' in o.name else 1;cx=sg0*1.45
  for v in o.data.vertices:v.co.x=cx+(v.co.x-cx)*.70;v.co.y*=.69
for name in ['DS.weak cloth shoulder Left Arm','DS.weak cloth shoulder Right Arm']:
 o=B.data.objects[name];o.scale.x*=1.14
# Source actual dark brown tank med [46,18,0] vs prior pale [97,60,45], source skin orange/bronze not washed. Material-only
# correction separate from black U and all face/room lighting. Preserve exact source strong variant for later scene.
mt=B.data.materials.get('R14.weak source brown tank')
if mt:
 n=mt.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(.024,.0062,.00016,1);n.inputs['Specular IOR Level'].default_value=.015;n.inputs['Roughness'].default_value=.95
ms=B.data.materials.get('R14.weak sculpt bronze skin')
if ms:
 n=ms.node_tree.nodes.get('Principled BSDF');old=n.inputs['Base Color'].default_value[:];n.inputs['Base Color'].default_value=(old[0],old[1]*.84,old[2]*.48,1);n.inputs['Specular IOR Level'].default_value=.13;n.inputs['Roughness'].default_value=.76
# Source camera g50..105 rear three-quarter. Existing feet and right hand contact valid, re-aim only far balancing arm away
# from camera (source left arm behind body) instead of extreme foreshortened close foreground.
for f in range(50,75):
 s.frame_set(f+1);update();fw=D.matrix_world.to_quaternion()@V((0,-1,0));fw.z=0;fw.normalize();axis=V((0,0,1)).cross(fw).normalized();p=shoulder('Left');aim(pb['Left Arm'],L,p-fw*.85+axis*1.35+V((0,0,1.45)));pb['Left Arm'].keyframe_insert('rotation_quaternion',frame=f+1)
# Source bathroom actual toilet immediately behind actor and long white marble counter on left near camera. Retain approved
# sink model and brush, add only source observed counter strips. Move three existing toilet parts together as a fixture.
for name in ['DS.toilet tank','DS.bowl','DS.flush silver']:B.data.objects[name].location.x-=1.63
brush.location.x-=.33;B.data.objects['DS.bristles'].location.x-=.33;update()
mat=B.data.materials.new('R14V2 source pale marble sink extension');mat.use_nodes=True;nt=mat.node_tree;n=nt.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(.70,.73,.72,1);n.inputs['Roughness'].default_value=.7;tc=nt.nodes.new('ShaderNodeTexCoord');no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=5.2;no.inputs['Detail'].default_value=3.2;nt.links.new(tc.outputs['Object'],no.inputs[0]);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.18;r.color_ramp.elements[0].color=(.39,.44,.43,1);r.color_ramp.elements[1].position=.65;r.color_ramp.elements[1].color=(.76,.79,.77,1);nt.links.new(no.outputs['Fac'],r.inputs[0]);nt.links.new(r.outputs[0],n.inputs['Base Color'])
gray=B.data.materials.new('R14V2 source charcoal sink front');gray.use_nodes=True;gray.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.17,.16,1)
def box(n,p,dim,m):
 B.ops.mesh.primitive_cube_add(size=1,location=p);o=B.context.object;o.name='R14V2 '+n;o.dimensions=dim;B.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);b=o.modifiers.new('small real bevel','BEVEL');b.width=.04;b.segments=2;return o
box('source sink marble left counter',(36.15,.55,3.92),(2.55,3.6,.19),mat);box('source sink near marble lip',(37.2,-.59,3.92),(4.62,.58,.19),mat);box('source sink lower dark panel',(36.6,-.40,1.92),(3.32,.20,3.65),gray)
rec={'brush':[],'help':[]};
# Exact source side/front profile (face visible), same two genuine hand contacts and planted feet. Slightly extended left
# brush visible beyond fingertips and source hips leaning back at climax; no actual prop teleport.
for f in range(106,168):
 u=smooth((f-141)/26);fw,axis=start(f,(40.65-.16*u,.12,.74),math.radians(-70),0,math.radians(-6-12*u),math.radians(5+6*u));direction(pb['Left Leg'],V((0,0,-1)));direction(pb['Right Leg'],V((0,0,-1)));floor();q=centre(brush);tL=q+V((.28,-.18,.10));tR=q+V((.48,.14,.10))
 for it in range(6):
  aim(pb['Left Arm'],L,tL);aim(pb['Right Arm'],R,tR);d=(tL-centre(L)+tR-centre(R))*.5
  if it<5:D.location.x+=max(-.25,min(.25,d.x))*.78;D.location.y+=max(-.25,min(.25,d.y))*.78;update()
 floor();aim(pb['Left Arm'],L,tL);aim(pb['Right Arm'],R,tR);key()
 if f%3==1 or f in [106,167]:rec['brush'].append({'ordinal':f,'left_surface_gap':surface(L,brush),'right_surface_gap':surface(R,brush)})
# Source HELP sign has board near upper-left, real native grip stable; raise far hand near head, not cropped lateral arm.
# Actual previous V g210 showed torso intersecting pink sofa: move entire backward trajectory into real clear floor corridor
# forward of couch, source feet face screen-left. No set asset moved since V and no contact fake.
for name in ['DS.help sign face','DS.help sign letters']:B.data.objects[name].location.x+=.40
for f in range(168,236):
 u=smooth((f-198)/12);yaw0=math.radians(-26*u);fw,axis=start(f,(80-1.45*u,-.25-4.45*u,.74),yaw0,math.radians(-87*u),math.radians(-5-5*u),0)
 if u<.001:
  direction(pb['Left Leg'],V((0,0,-1)));direction(pb['Right Leg'],V((0,0,-1)));floor();p=shoulder('Left');aim(pb['Left Arm'],L,p+V((-1.20,-2.10,.42+.32*smooth((f-189)/8))));p=shoulder('Right');w=smooth((f-176)/18);aim(pb['Right Arm'],R,p+V((.25-1.10*w,-.09,-2.35+4.1*w)))
 else:
  pb['Left Leg'].rotation_quaternion=Quaternion((0,1,0),.05);pb['Right Leg'].rotation_quaternion=Quaternion((0,1,0),-.06);update();p=shoulder('Left');aim(pb['Left Arm'],L,p+V((-1.60,-.15,2.20)));p=shoulder('Right');aim(pb['Right Arm'],R,p+V((.80,-.05,2.15)));floor(True)
 p=centre(L);a=-.40*u;rot=Matrix.Rotation(a,3,'X');sg.location=p-rot@V((0,0,.22));sg.rotation_euler=(a,0,.07*u);sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update();key()
 if f%3==0 or f in [168,197,198,210,235]:rec['help'].append({'ordinal':f,'left_palm_to_pole_local_grip':(centre(L)-(sg.matrix_world@V((0,0,.22)))).length})
# Correct already existing source sweat display to revised actual head positions, no new actor or prop count.
sweat=[B.data.objects.get('R14V source sweat drop '+str(i)) for i in range(4)]
for f in range(48,236):
 s.frame_set(f+1);head=D.matrix_world@pb['Head'].head
 for i,o in enumerate(sweat):
  if o:o.location=head+V((-.47+.31*i,-.24+.10*(i%2),1.48+.45*(i%2)+.14*math.sin(f*.17+i)));o.keyframe_insert('location',frame=f+1)
# Source camera assignments only g0..235. Frozen wardrobe/lighting/outro camera U source ordinals intact.
keys=[]
def still(g,a,z,*args):p,r,m=fit(g,*args);keys.extend([(a,p,r,m),(z,p,r,m)])
still(24,0,49,-63,8,.65,.29,.48,26)
p0,r0,m0=fit(60,-119,20,.69,.43,.55,25);p1,r1,m1=fit(90,-119,20,.48,.44,.62,25);keys +=[(50,p0,r0,m0),(74,p0,r0,m0),(84,p1,r1,m1),(105,p1,r1,m1)]
still(130,106,167,-75,24,.66,.59,.43,20)
p0,r0,m0=fit(192,-90,3,.66,.44,.56,27);p1,r1,m1=fit(198,-90,9,.45,.47,.58,26);p2,r2,m2=fit(204,-90,16,.34,.47,.61,24);p3,r3,m3=fit(210,-90,21,.28,.46,.62,24);keys +=[(168,p0,r0,m0),(197,p0,r0,m0),(198,p1,r1,m1),(204,p2,r2,m2),(210,p3,r3,m3),(235,p3,r3,m3)]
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
s.frame_set(25);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14V2_S01.blend'),compress=True,relative_remap=False);(P/'qa/R14V2_S01_source_contact.json').write_text(json.dumps(rec,indent=2))
