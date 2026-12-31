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

# S04 g861..1226 exact original source: Karen approaches/pushes weak Dad, falls like leaf,
# Son objects, overhead weak Dad with actual toothbrush, Karen smug. No preceding scene retakes.
M=B.data.objects['Mom'];Tor=B.data.objects['R14.weak sculpt Torso'];DA=B.data.objects['R14.weak sculpt Left Arm'];DL=B.data.objects['R14.weak sculpt Right Arm'];MH=B.data.objects['Mom | Head'];MA=B.data.objects['Mom | Right Arm'];s.frame_set(861);update();prev=D.location.copy();prevq=D.rotation_euler.copy()
# Approved source weak silhouette from scene2/3 remains visibly slender until actual banana in later scene.
for n in ('Torso','Left Arm','Right Arm'):
 k=B.data.objects['R14.weak sculpt '+n].data.shape_keys.key_blocks['R15 S02 source visible sculpt'];v=1 if n=='Torso' else .65
 for g,x in ((861,v),(1226,v),(1227,0)):k.value=x;k.keyframe_insert('value',frame=g+1)
 for fc in B.data.objects['R14.weak sculpt '+n].data.shape_keys.animation_data.action.fcurves:
  for q in fc.keyframe_points:q.interpolation='CONSTANT'
# Same accepted source local landscape surfaces from S03, only new shot interval keys.
hsv=B.data.materials['R14 source-compatible tiled original grass'].node_tree.nodes['Hue/Saturation/Value']
for n,v,old in [('Hue',.545,.5),('Saturation',1.05,1.28),('Value',.53,.78)]:
 i=hsv.inputs[n]
 for g,x in ((861,v),(1226,v),(1227,old)):i.default_value=x;i.keyframe_insert('default_value',frame=g+1)
i=B.data.materials['DS.walkway'].node_tree.nodes['Principled BSDF'].inputs['Base Color']
for g,x in ((861,(.43,.43,.40,1)),(1226,(.43,.43,.40,1)),(1227,(.66,.60,.48,1))):i.default_value=x;i.keyframe_insert('default_value',frame=g+1)
# Source Karen exact local cloth (rich blue, NOT pale shadow-washed material), blonde donor bob, pale face/jeans.
def mat(n,c,rough=.86,spec=.035):
 m=B.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(*c,1);q.inputs['Roughness'].default_value=rough;q.inputs['Specular IOR Level'].default_value=spec;return m
blue=mat('R17 source Karen cornflower rib knit',(.030,.115,.39));nt=blue.node_tree;bs=nt.nodes['Principled BSDF'];tc=nt.nodes.new('ShaderNodeTexCoord');vec=nt.nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(62,25,5);nt.links.new(tc.outputs['Generated'],vec.inputs[0]);nz=nt.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.8;nz.inputs['Detail'].default_value=2;nt.links.new(vec.outputs['Vector'],nz.inputs['Vector']);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.023,.092,.342,1);r.color_ramp.elements[1].color=(.037,.142,.444,1);nt.links.new(nz.outputs['Fac'],r.inputs[0]);nt.links.new(r.outputs['Color'],bs.inputs['Base Color']);bum=nt.nodes.new('ShaderNodeBump');bum.inputs['Strength'].default_value=.15;bum.inputs['Distance'].default_value=.023;nt.links.new(nz.outputs['Fac'],bum.inputs['Height']);nt.links.new(bum.outputs['Normal'],bs.inputs['Normal'])
white=mat('R17 source cream sleeve and pale shoe',(.70,.76,.78));pants=mat('R17 source Karen pale blue beige lower',(.61,.69,.72));skin=mat('R17 source Karen near ivory face',(.59,.63,.65));collar=mat('R17 source pale lavender collar',(.30,.43,.70));gold=[mat('R17 source warm golden blond '+str(i),c,.52,.045) for i,c in enumerate([(.49,.47,.20),(.58,.55,.25),(.37,.35,.135),(.54,.52,.22)])]
for o in M.children_recursive:
 if o.type!='MESH':continue
 if o.name.startswith('R14 Karen source bob'):
  for k in range(len(o.material_slots)):o.material_slots[k].link='OBJECT';o.material_slots[k].material=gold[(sum(ord(c) for c in o.name)%4)]
 elif o.name in ('Mom | Torso','Mom | Left Arm','Mom | Right Arm','Mom | Left Leg','Mom | Right Leg','Mom | Head'):
  m=skin if 'Head' in o.name else pants if 'Leg' in o.name else blue
  for k in range(len(o.material_slots)):o.material_slots[k].link='OBJECT';o.material_slots[k].material=m
  if 'Arm' in o.name or 'Leg' in o.name:
   o.data=o.data.copy();o.data.materials.append(white);ii=len(o.data.materials)-1;lo=min(v.co.z for v in o.data.vertices);hi=max(v.co.z for v in o.data.vertices)
   for q in o.data.polygons:
    z=sum(o.data.vertices[k].co.z for k in q.vertices)/len(q.vertices)
    if z<lo+(hi-lo)*(.12 if 'Arm' in o.name else .17):q.material_index=ii
# Source physical petal collar on actual torso front; no new rig/attachment.
mt=B.data.objects['Mom | Torso'];tmin=[min(v.co[k] for v in mt.data.vertices) for k in range(3)];tmax=[max(v.co[k] for v in mt.data.vertices) for k in range(3)]
def oval_mesh(n,parent,cx,cz,rx,rz,y,m,tilt=0):
 pts=[];N=24
 for j in range(N):
  a=j*2*math.pi/N;x=rx*math.cos(a);z=rz*math.sin(a);pts.append((cx+x*math.cos(tilt)-z*math.sin(tilt),y,cz+x*math.sin(tilt)+z*math.cos(tilt)))
 me=B.data.meshes.new(n);me.from_pydata(pts,[],[tuple(range(N))]);me.materials.append(m);o=B.data.objects.new(n,me);s.collection.objects.link(o);o.parent=parent;return o
for j in (-1,1):oval_mesh('R17 source collar petal '+str(j),mt,j*.18,tmax[2]-.13,.20,.21,tmin[1]-.012,collar,-j*.39)
# Source actual simple black face line art, attached to original native head. Distinct frown and smug variant, no raw reference pixels.
ink=mat('R17 source drawn black face',(.002,.002,.003),.97,.005)
hy=min(v.co.y for v in MH.data.vertices)-.016;faces={}
def line(n,pts,mode,closed=False,width=.018):
 cv=B.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.bevel_depth=width;cv.bevel_resolution=3;ss=cv.splines.new('POLY');ss.points.add(len(pts)-1)
 for q,(x,z) in zip(ss.points,pts):q.co=(x,hy,z,1)
 ss.use_cyclic_u=closed;cv.materials.append(ink);o=B.data.objects.new(n,cv);s.collection.objects.link(o);o.parent=MH;faces.setdefault(mode,[]).append(o);return o
def ellipse(cx,cz,rx,rz,rot=0):
 return [(cx+rx*math.cos(t)*math.cos(rot)-rz*math.sin(t)*math.sin(rot),cz+rx*math.cos(t)*math.sin(rot)+rz*math.sin(t)*math.cos(rot))for t in [2*math.pi*j/32 for j in range(32)]]
for mode in ('frown','smug'):
 for sign in (-1,1):
  cx=sign*.20;cz=.12 if sign<0 else .10
  if mode=='frown':line('R17 Karen frown eye '+str(sign),ellipse(cx,cz,.142,.125,-sign*.15),mode,True,.018);o=oval_mesh('R17 Karen pupil frown '+str(sign),MH,cx+.05,cz+.01,.034,.042,hy-.012,ink);faces.setdefault(mode,[]).append(o)
  else:line('R17 Karen smug eye '+str(sign),ellipse(cx,cz,.155,.097,-sign*.11),mode,True,.019);o=oval_mesh('R17 Karen pupil smug '+str(sign),MH,cx-.019,cz,.04,.040,hy-.012,ink);faces.setdefault(mode,[]).append(o)
 if mode=='frown':
  line('R17 frown brows L',[(-.33,.28),(-.25,.30),(-.12,.24)],mode);line('R17 frown brows R',[(.09,.26),(.20,.31),(.31,.24)],mode)
  line('R17 displeased mouth',[(-.20,-.275),(-.13,-.24),(0,-.22),(.14,-.25),(.20,-.29)],mode)
 else:
  line('R17 smug brow L',[(-.32,.25),(-.20,.23),(-.09,.29)],mode,.0 if False else False)
  line('R17 smug raised brow R',[(.08,.16),(.12,.24),(.15,.37),(.17,.42)],mode)
  line('R17 smug smile',[(-.25,-.205),(-.19,-.26),(-.08,-.294),(.07,-.292),(.19,-.251),(.26,-.19)],mode)
for mode,objs in faces.items():
 for o in objs:
  for g in (1,860,861,1191,1192,1226,1227,2915):
   o.hide_render=not (861<=g<=1226 and ((g<1192)==(mode=='frown')));o.keyframe_insert('hide_render',frame=g+1)
  for fc in o.animation_data.action.fcurves:
   for q in fc.keyframe_points:q.interpolation='CONSTANT'
# Warm natural local fill only at source faces; region-appropriate source wardrobe not globally graded.
def light(n,p,q,energy,size):
 d=B.data.lights.new(n,'AREA');d.shape='DISK';d.size=size;d.color=(.95,.98,1);o=B.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(V(q)-o.location).to_track_quat('-Z','Y').to_euler()
 for g,e in ((860,0),(861,energy),(1226,energy),(1227,0)):d.energy=e;d.keyframe_insert('energy',frame=g+1)
 for fc in d.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
light('R17 source Karen and family neutral daylight',(177,-5,8),(180,2,3.1),750,10)
light('R17 source grass fall fill',(188,-5,8),(185,-1,2),500,10)
# Copy exact physical cobalt toothbrush and bristles from source S01 asset; source-only prop, not original pixels.
brushRoot=B.data.objects.new('R17 exact recurring toothbrush',None);s.collection.objects.link(brushRoot)
for n in ('DS.brush handle','DS.bristles'):
 src=B.data.objects[n];o=src.copy();o.data=src.data;o.animation_data_clear();o.parent=brushRoot;o.matrix_parent_inverse=Matrix.Identity(4);o.location=src.location-B.data.objects['DS.brush handle'].location;o.rotation_euler=src.rotation_euler.copy();o.name='R17 outdoor '+n;s.collection.objects.link(o)
brushRoot.scale=(.70,.70,.70)
def brushkey(g,p,r):
 brushRoot.location=p;brushRoot.rotation_euler=r;brushRoot.keyframe_insert('location',frame=g+1);brushRoot.keyframe_insert('rotation_euler',frame=g+1)
for g in (1,860,861,1142,1192,1226,1227,2915):brushkey(g,(0,-85,-35),(0,0,0))
# Source Dad action keyed all original frames; coherent fall trajectory with actual mesh floor and carried sign.
def pose_dad(g):
 if g<978:
  a=smooth((g-861)/44);p=prev.lerp(V((183.55,1.88,.75)),a);yaw=-math.pi/2;fw,axis=start(g,p,yaw,0,0,0)
  wave=.22*math.sin((g-861)*.35)*(1-smooth((g-893)/12));direction(pb['Left Leg'],V((0,0,-1))+fw*wave);direction(pb['Right Leg'],V((0,0,-1))-fw*wave);floor()
  # Source forward both palms, sign held left. Ease from entry raised sign into source horizontal arm direction.
  a=smooth((g-861)/35);aim(pb['Left Arm'],L,shoulder('Left')+fw*(2.55+.25*a)+V((0,0,1.15*(1-a)+.06)));aim(pb['Right Arm'],R,shoulder('Right')+fw*2.7+V((0,0,.02)))
 elif g<1000:
  a=smooth((g-978)/22);p=V((183.55+.80*a,1.88-.32*a,.75));fw,axis=start(g,p,-math.pi/2,-.44*a,0,.09*a)
  direction(pb['Left Leg'],V((0,0,-1))+V((.12*a,0,0)));direction(pb['Right Leg'],V((0,0,-1))+V((-.07*a,0,0)));floor(True);D.location.z+=1.02*a;update()
  aim(pb['Left Arm'],L,shoulder('Left')+fw*(2.40*(1-a))+V((0,0,.35+2.1*a)));aim(pb['Right Arm'],R,shoulder('Right')+fw*(2.45*(1-a))+V((0,0,.3+2.1*a)))
 else:
  a=smooth((g-1000)/42);p=V((184.35-2.65*a,1.56-3.14*a,.75));fw,axis=start(g,p,-math.pi/2,-.44-(math.pi/2-.44)*a,0,.09*(1-a));direction(pb['Left Leg'],D.matrix_world.to_quaternion()@V((0,0,-1)));direction(pb['Right Leg'],D.matrix_world.to_quaternion()@V((0,0,-1)))
  floor(True);D.location.z+=1.02*(1-a);update();ch=cent(Tor)
  ltar=(shoulder('Left')+V((0,0,2.7))).lerp(ch+V((-1.30,.25,.40)),a)
  aim(pb['Left Arm'],L,ltar)
  bru=smooth((g-1141)/10)*(1-smooth((g-1182)/8));rtar=(shoulder('Right')+V((0,0,2.7))).lerp(ch+V((-.5,-.80,.62+2.3*bru)),a)
  aim(pb['Right Arm'],R,rtar);floor(True);D.location.z+=1.02*(1-a);update()
 key();expr('Dad',16 if g<978 else 20 if g<=1009 else 116,g)
 # Real physical board is still tied to same palm and pole, then lies face-up across chest.
 t=smooth((g-987)/52);qr=Euler((.10,-.34,-.13),'XYZ').to_quaternion().slerp(Euler((-math.pi/2,0,-math.pi/2),'XYZ').to_quaternion(),t);sg.rotation_euler=qr.to_euler();sg.location=centre(L)-qr@V((0,0,1.55));sg.keyframe_insert('location',frame=g+1);sg.keyframe_insert('rotation_euler',frame=g+1);update()
def co(a,b):av,af=geo(a);bv,bf=geo(b);return len(BVHTree.FromPolygons(av,af).overlap(BVHTree.FromPolygons(bv,bf)))
receipts=[];drop=None
for g in range(861,1227):
 pose_dad(g)
 # Connected source cast. Karen approaches from gate; visible genuine footsteps; near Dad she points then pushes.
 w=smooth((g-861)/44);x=174.5+5.3*w;y=5.0-3.12*w;yaw=math.radians(58+32*w)
 if g>=906:x=179.80;y=1.88;yaw=math.pi/2
 if 966<=g<=978:x+=.33*smooth((g-966)/12)
 if 979<=g<=991:x+=.33*(1-smooth((g-979)/12))
 if g>=1084:x=180.2;y=2.5;yaw=math.radians(12+30*(1-smooth((g-1084)/40)))
 if g>=1192:x=180.2;y=2.5;yaw=.04
 move(M,(x,y,3.05),yaw,g);a=math.sin((g-861)*.34)*(1-smooth((g-891)/14));leg(M,'Left',-29*a);leg(M,'Right',29*a);ground_cast(M,g);arm_low(M)
 fwd=M.matrix_world.to_quaternion()@V((0,-1,0));r=M.matrix_world.to_quaternion()@V((1,0,0))
 if g<906 and g<898:
  for n,sgn in [('Left',-1),('Right',1)]:
   sh=ep(M,n+' Arm').matrix_world.translation;aimcast(M,n,sh+V((0,0,-1.7))+fwd*(.39*a*sgn))
 elif 906<=g<952:
  sh=ep(M,'Right Arm').matrix_world.translation;aimcast(M,'Right',sh+fwd*1.65+V((0,0,.67)))
 elif 966<=g<978:
  v=smooth((g-966)/11);sh=ep(M,'Right Arm').matrix_world.translation;aimcast(M,'Right',sh+fwd*(1.8*v)+V((0,0,-1.85*(1-v)+.35*v)))
 elif 978<=g<=980:
  # Genuine contact with Dad's source extended arm. Solve fixed-length native block arm by tiny same-path root adjustment.
  for i in range(9):
   sh=ep(M,'Right Arm').matrix_world.translation;q=tree(DA).find_nearest(sh+V((1.5,0,.3)))[0];aimcast(M,'Right',q)
   if co(MA,DA)>0:break
   d=q-palm(M,'Right');d.z=0
   if d.length<.03:break
   M.location+=d.normalized()*.13;M.keyframe_insert('location',frame=g+1);update()
 elif 981<=g<=999:
  v=1-smooth((g-981)/12);sh=ep(M,'Right Arm').matrix_world.translation;aimcast(M,'Right',sh+fwd*(1.78*v)+V((0,0,.3*v-1.9*(1-v))))
 # Son source narrates and addresses Karen, not identical Brother. Black source wardrobe preserved from U.
 if g<873:move(Son,(0,-80,-33.24),0,g)
 else:
  zz=smooth((g-873)/17);move(Son,(174.7+2.15*zz,1.05,2.76),math.radians(12 if g>=1048 else 52),g);leg(Son,'Left',0);leg(Son,'Right',0);ground_cast(Son,g);arm_low(Son);expr('Son',98 if g>=1048 else 16,g)
  if 1048<=g<=1124:
   sh=ep(Son,'Left Arm').matrix_world.translation;fw=Son.matrix_world.to_quaternion()@V((0,-1,0));rr=Son.matrix_world.to_quaternion()@V((1,0,0));aimcast(Son,'Left',sh-rr*1.65+fw*.40+V((0,0,.28)))
 # Brother stays behind Karen, angry. Source avatar/donor outfit exact same since S03.
 q=smooth((g-861)/44);bp0=V((173.10,6.15,2.76)).lerp(V((178.30,5.35,2.76)),q)
 if g>=1084:bp0=V((181.95,4.85,2.76))
 move(Bro,bp0,math.radians(22 if g>=1084 else 45),g);leg(Bro,'Left',0);leg(Bro,'Right',0);ground_cast(Bro,g);arm_low(Bro);expr('Brother',116 if g>=1084 else 98,g)
 # Baby source visible near playground, keeping source identity and approved white shoes.
 move(Y,(186.55,3.38,1.27),math.radians(-15),g);leg(Y,'Left',0);leg(Y,'Right',0);ground_cast(Y,g);arm_low(Y)
 # Source actual recurring blue toothbrush (visible hand tries to lift then slips, falls near face).
 if 1143<=g<=1180:
  a=smooth((g-1143)/8);p=centre(R)+V((0,0,.64));rot=Euler((0,-math.pi/2,.15),'XYZ');brushkey(g,p,rot);drop=(p.copy(),rot.copy())
 elif 1181<=g<=1191:
  u=smooth((g-1181)/7);hd=B.data.objects['R6 | Head'];hp=cent(hd);p=drop[0].lerp(hp+V((.12,-.13,.55)),u)+V((0,0,.22*math.sin(math.pi*u)));brushkey(g,p,drop[1])
 # Current source soccer ball on grass behind narrator, actual existing ball remains visible in wide source composition.
 if 1048<=g<=1124:
  ball.location=(178.95,3.5,.37);ball.keyframe_insert('location',frame=g+1)
 else:
  ball.location=(0,-90,-34);ball.keyframe_insert('location',frame=g+1)
 if 961<=g<=1000:receipts.append({'ordinal':g,'mom_right_arm_vs_dad_left_arm':co(MA,DA),'dad_left_grip_pole':co(L,pole),'root':list(D.location)})
# Real source cut camera fits, not source image backgrounds. Actual projected native bounds.
def bounds(root):
 d=B.context.evaluated_depsgraph_get();v=[]
 for o in root.children_recursive:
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
# source entrance medium Karen; family appears around her through approach.
for g in (861,884,905):k(g,[M],-66,7,.44,.47,.48,24,.91)
# side order Dad taller right, source playground backdrop. Both figures and physical hand/pole readable.
p,r,l=groupfit(928,[D,M],-97,4,.68,.50,.57,23,.92);keys +=[(906,p,r,l),(951,p,r,l)]
p,r,l=groupfit(960,[D,M],-103,10,.60,.51,.56,22,.94);keys +=[(952,p,r,l),(999,p,r,l)]
# Dad alone falling with exact native body tracking. Source slide and grass edge behind.
for g in (1000,1014,1028,1047):k(g,[D],-94,16,.62,.44,.62,21,1.08)
# Source Son medium foreground reaction.
p,r,l=groupfit(1065,[Son],-74,8,.60,.48,.58,27,.96);keys +=[(1048,p,r,l),(1083,p,r,l)]
# Source overhead whole group: Dad foreground bottom right, Mom centre, Son left.
keys +=[at(1084,(181,-8.8,15.9),(180.4,2.1,1.1),23),at(1124,(181,-8.8,15.9),(180.4,2.1,1.1),23)]
# Source overhead close actual Dad/head and sign across chest; brush rises clearly.
p,r,l=groupfit(1155,[D],-100,56,.62,.48,.61,23,1.02);keys +=[(1125,p,r,l),(1191,p,r,l)]
# Source smug Karen close gradually advances, Brother behind right.
for g,h in [(1192,.57),(1226,.70)]:k(g,[M],-81,8,h,.48,.55,25,.94)
for a,paths in [(C.animation_data.action,('location','rotation_euler')),(C.data.animation_data.action,('lens',))]:
 for fc in a.fcurves:
  if fc.data_path in paths:
   for q in list(fc.keyframe_points)[::-1]:
    if 862<=q.co.x<=1227:fc.keyframe_points.remove(q)
for g,p,r,l in keys:C.location=p;C.rotation_euler=r;C.data.lens=l;C.keyframe_insert('location',frame=g+1);C.keyframe_insert('rotation_euler',frame=g+1);C.data.keyframe_insert('lens',frame=g+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for q in fc.keyframe_points:
   if 862<=q.co.x<=1227:q.interpolation='LINEAR'
(P/'qa/R17_S04_source_contact.json').write_text(json.dumps(receipts,indent=2))
s.frame_set(1227);B.context.preferences.filepaths.save_version=0;B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R17_S04.blend'),compress=True,relative_remap=False)
