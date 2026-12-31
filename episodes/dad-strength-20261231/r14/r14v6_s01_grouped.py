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
# Whole S01 corrective retake. Preserve exact frozen U raw outro; do not edit Son or source-cut clock.
for name in ['DS.weak cloth shoulder Left Arm','DS.weak cloth shoulder Right Arm']:
 o=B.data.objects[name];o.scale=(.27,.19,.23)
o=B.data.objects['R14.weak sculpt Torso'];z0=min(v.co.z for v in o.data.vertices);z1=max(v.co.z for v in o.data.vertices)
for v in o.data.vertices:
 u=(v.co.z-z0)/(z1-z0);v.co.x*=1+.22*max(0,1-u/.60);v.co.y*=1.08;v.co.z-=.40*(1-u)**2
m=B.data.materials['R14.weak source brown tank'];n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(.045,.009,.0004,1);n.inputs['Roughness'].default_value=.94;n.inputs['Specular IOR Level'].default_value=.015
m=B.data.materials['SL.CH.DAD_TANK | existing Pal Hair source textile'];nt=m.node_tree;n=nt.nodes.get('Principled BSDF');tex=next(o for o in nt.nodes if o.type=='TEX_IMAGE' and o.image and 'Pal Hair' in o.image.name)
for l in list(n.inputs['Base Color'].links):nt.links.remove(l)
nt.links.new(tex.outputs['Color'],n.inputs['Base Color']);n.inputs['Roughness'].default_value=.32;n.inputs['Specular IOR Level'].default_value=.18
# Source isolated bathroom and HELP room light; keep kitchen E, source wardrobe and source actor face untouched.
for name in ['R14.interior key.001','R14.interior window bounce.001','R14.interior key.002','R14.interior window bounce.002']:
 o=B.data.objects.get(name)
 if o and o.type=='LIGHT':o.data.energy*=1.52
o=B.data.objects['DS.floor.002'];m=o.data.materials[0].copy();m.name='R14V6 SOURCE reddish wood local';o.data.materials[0]=m;nt=m.node_tree;n=nt.nodes['Principled BSDF'];links=list(n.inputs['Base Color'].links);previous=links[0].from_socket if links else None
mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.74,.30,.14,1)
if previous:nt.links.remove(links[0]);nt.links.new(previous,mix.inputs[1])
else:mix.inputs[1].default_value=n.inputs['Base Color'].default_value[:]
nt.links.new(mix.outputs[0],n.inputs['Base Color']);n.inputs['Specular IOR Level'].default_value=.04;n.inputs['Roughness'].default_value=.75
# Physical TV enlargement and angle match. Existing authored screen surface rides with the same actual TV prop.
tv=B.data.objects['DS.TV'];update()
for name in ['R14 TV exterior sky','R14 TV exterior garden','R14 TV round icon']:
 o=B.data.objects.get(name)
 if o:mat=o.matrix_world.copy();o.parent=tv;o.matrix_world=mat
tv.scale.x*=1.15;tv.scale.z*=1.25;tv.rotation_euler.z=-.17;tv.location.y-=.20
# Same real brush length/readability, maintain its original grip end. Isolate material to this source prop.
s.frame_set(131);update();old=brush.dimensions.x;extra=.65*old;brush.scale.x*=1.65;brush.location.x-=extra*.5
bristles=B.data.objects['DS.bristles'];bristles.location.x-=extra
for o in [brush,bristles]:
 m=o.data.materials[0].copy();m.name='R14V6 SOURCE bright cobalt '+o.name;o.data.materials[0]=m
 n=m.node_tree.nodes['Principled BSDF']
 for l in list(n.inputs['Base Color'].links):m.node_tree.links.remove(l)
 n.inputs['Base Color'].default_value=(.0065,.13,.68,1);n.inputs['Specular IOR Level'].default_value=.08;n.inputs['Roughness'].default_value=.52
# Source first handle motion and balancing arm, make recoil continuous rather than world displacement pop.
s.frame_set(75);a=D.location.copy();s.frame_set(76);d=a-D.location.copy();d.z=0
for f in range(50,82):
 s.frame_set(f+1);update()
 if f<=74:
  fw=D.matrix_world.to_quaternion()@V((0,-1,0));fw.z=0;fw.normalize();axis=V((0,0,1)).cross(fw).normalized();p=shoulder('Left');aim(pb['Left Arm'],L,p-fw*1.3+axis*.6+V((0,0,.65)));pb['Left Arm'].keyframe_insert('rotation_quaternion',frame=f+1)
 else:D.location+=d*(1-smooth((f-75)/6));D.keyframe_insert('location',frame=f+1)
# Source strong two-arm counterforce and backward lean through brush gag; solve actual palm contact on the stationary blue prop.
rec={'brush':[],'help':[]}; 
for f in range(106,168):
 u=smooth((f-139)/25);fw,axis=start(f,(40.65-.16*u,.12,.74),math.radians(-70),0,math.radians(-6-27*u),math.radians(5-15*u));direction(pb['Left Leg'],V((0,0,-1)));direction(pb['Right Leg'],V((0,0,-1)));floor();q=centre(brush)+V((extra*.5,0,0));tL=q+V((.28,-.18,.10));tR=q+V((.48,.14,.10))
 for it in range(7):
  aim(pb['Left Arm'],L,tL);aim(pb['Right Arm'],R,tR);d=(tL-centre(L)+tR-centre(R))*.5
  if it<6:D.location.x+=max(-.25,min(.25,d.x))*.78;D.location.y+=max(-.25,min(.25,d.y))*.78;update()
 floor();aim(pb['Left Arm'],L,tL);aim(pb['Right Arm'],R,tR);key()
 rec['brush'].append({'ordinal':f,'left_surface_gap':surface(L,brush),'right_surface_gap':surface(R,brush)})
# Source HELP posture: screen-left right hand is primary, board initially raised overhead and centered on same real pole.
# At falling beat the board rotates back; other hand rises to support, keep real pole and V5 source floor trajectory.
for name in ['DS.help sign face','DS.help sign letters']:B.data.objects[name].location.x=0
for f in range(168,236):
 s.frame_set(f+1);update();a=smooth((f-177)/19);u=smooth((f-198)/12)
 pL,pR=centre(L).copy(),centre(R).copy();shL,shR=shoulder('Left'),shoulder('Right');mid=(shL+shR)*.5
 # Keep the initial gesture and source raised right arm; near tipping both arms above his head.
 early=shR+V((-2.90,-.35,.50));high=mid+V((0,-.10,2.60+.08*math.sin(f*.2)));tR=early.lerp(high,a)
 if u>0:tR=tR.lerp(mid+V((0,-.25,2.40+.08*math.sin(f*.18))),u)
 aim(pb['Right Arm'],R,tR);p=centre(R);g=1.55+1.85*a;r=Euler((-.05*a-1.30*u+.035*math.sin(f*.12)*u,math.radians(8*(1-a)),.03*u),'XYZ')
 sg.rotation_euler=r;sg.location=p-r.to_matrix()@V((0,0,g));sg.keyframe_insert('location',frame=f+1);sg.keyframe_insert('rotation_euler',frame=f+1);update()
 tL=pL.lerp(sg.matrix_world@V((0,0,g-.30)),smooth((f-184)/15));aim(pb['Left Arm'],L,tL)
 for n in ['Left Arm','Right Arm']:pb[n].keyframe_insert('rotation_quaternion',frame=f+1)
 update();rec['help'].append({'ordinal':f,'right_palm_to_pole':(centre(R)-sg.matrix_world@V((0,0,g))).length,'left_near_pole':surface(L,B.data.objects['DS.help sign pole'])})
# Source sweat follows the repaired torso/head transforms. Same native pieces, no source-pixel overlays.
for f in range(106,168):
 s.frame_set(f+1);head=D.matrix_world@pb['Head'].head
 for i in range(4):
  o=B.data.objects['R14V source sweat drop '+str(i)];o.location=head+V((-.47+.31*i,-.24+.10*(i%2),1.48+.45*(i%2)+.14*math.sin(f*.17+i)));o.keyframe_insert('location',frame=f+1)
# Camera source side pan, smooth source pullback rather than arbitrary g198 hard jump. Keep source cuts 0,50,106,168,236.
keys=[]
def k(g,a,z,*args):
 p,r,m=fit(g,*args);keys.extend([(a,p,r,m),(z,p,r,m)])
p0,r0,m0=fit(0,-53,8,.68,.29,.48,32);p1,r1,m1=fit(49,-59,8,.69,.30,.48,34);keys += [(0,p0,r0,m0),(49,p1,r1,m1)]
p0,r0,m0=fit(61,-82,20,.72,.43,.55,28);p1,r1,m1=fit(90,-82,20,.53,.44,.62,28);keys += [(50,p0,r0,m0),(74,p0,r0,m0),(84,p1,r1,m1),(105,p1,r1,m1)]
# Keep source bathroom framing fixed through tug; exact visible counter, hands and toilet as established by V3.
s.frame_set(131);update();keys +=[(106,C.location.copy(),C.rotation_euler.copy(),C.data.lens),(167,C.location.copy(),C.rotation_euler.copy(),C.data.lens)]
p0,r0,m0=fit(192,-90,4,.66,.45,.57,27);p1,r1,m1=fit(210,-90,20,.28,.46,.62,24);keys +=[(168,p0,r0,m0),(191,p0,r0,m0)]
for f in range(192,211):
 u=smooth((f-192)/18);keys.append((f,p0.lerp(p1,u),r0.to_quaternion().slerp(r1.to_quaternion(),u).to_euler(),m0+(m1-m0)*u))
keys.append((235,p1,r1,m1))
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
s.frame_set(193);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14V6_S01.blend'),compress=True,relative_remap=False);(P/'qa/R14V6_S01_source_contacts.json').write_text(json.dumps(rec,indent=2))
