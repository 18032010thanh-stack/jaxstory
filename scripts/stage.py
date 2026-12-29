H='Head'
import bpy as b,sys,json,math
from math import sin,cos,pi,radians as rad
from mathutils import Vector as V,Quaternion as Q,Matrix as M
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def reset(rig="assets/cast/Dad-V4.blend"):
 global A,S,C,cam,cache,mc
 b.ops.wm.open_mainfile(filepath=str(root/rig),use_scripts=False)
 S=b.context.scene;A=b.data.objects['DAD | R6'];C=S.collection;cam=S.camera;cache={};mc={}
 A.animation_data_clear()
 for p in A.pose.bones:p.matrix_basis=M.Identity(4)
 for o in S.objects:
  for m in o.modifiers:
   if m.type=='SUBSURF':m.show_render=False;m.show_viewport=False
 b.context.preferences.filepaths.save_version=0
 S.render.resolution_x=904;S.render.resolution_y=508;S.display.render_aa='5';S.world.color=(.32,.655,.99)
 S.display.shading.cavity_valley_factor=1.4
 S.timeline_markers.clear()
 S.frame_end=1
def link(o):C.objects.link(o);return o
def mat(n,c):
 m=b.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.58;return m
def bind(o,n,m,p):
 o.data.materials.append(m);o.location=p
 if n:
  o.parent=A;o.parent_type='BONE';o.parent_bone=n;o.matrix_parent_inverse=(A.data.bones[n].matrix_local @ __import__('mathutils').Matrix.Translation((0,A.data.bones[n].length,0))).inverted()
 for f in o.data.polygons:f.use_smooth=True
 return o
def mesh(n,v,f):
 d=b.data.meshes.new(n);d.from_pydata(v,[],f);d.update();return link(b.data.objects.new(n,d))
def decal(pts,c,level=0):
 v=[];f=[];n=len(pts)
 def point(x,z):
  u=x/.54;r=.541+level*.006
  return (sin(u)*r,-cos(u)*r,z+5.435)
 x=sum(p[0] for p in pts)/n;z=sum(p[1] for p in pts)/n
 v.append(point(x,z))
 for k in range(1,8):
  for j,(a,h) in enumerate(pts):
   v.append(point(x+(a-x)*k/7,z+(h-z)*k/7))
   t=1+(k-1)*n+j;q=1+(k-1)*n+(j+1)%n
   f.append((0,t,q) if k==1 else (t-n,t,q,q-n))
 o=bind(mesh(names[i],v,f),H,c or B,(0,0,0))
 for a in ['hide_render','hide_viewport']:
  dr=o.driver_add(a).driver;var=dr.variables.new();var.name='mode';var.targets[0].id=A;var.targets[0].data_path='["Face"]';dr.expression='mode != '+str(i)
def dot(x,z,w,h,c=None,k=2):
 decal([(x+w*cos(j*pi/24),z+h*sin(j*pi/24)) for j in range(48)],c,k)
def line(a,h,x,z,w=.015,c=None,k=5):
 t=math.atan2(z-h,x-a)-pi/2
 decal([(u+w*cos(t+pi*j/10),v+w*sin(t+pi*j/10)) for u,v in [(x,z),(a,h)] for j in range(11) for t in [math.atan2(z-h,x-a)-pi/2+(pi if u==a and v==h else 0)]],c,k)
def bend(a,h,x,z,d,w=.015,c=None,k=5):
 def p(j):
  t=j/10;return a+t*(x-a),h+t*(z-h)+4*t*(1-t)*d
 for j in range(10):line(*p(j),*p(j+1),w,c,k)
def color(k):
 if type(k)!=str:return k
 if k not in mc:mc[k]=mat(k,tuple((int(k[n:n+2],16)/255)**2.2 for n in (0,2,4)))
 return mc[k]
B='101323';W='fff8eb';Y='ffba18';ink='192337';steel='576781';glow='58fcff';wine='ea2d30';teal='127e91';snow='dfebfc';vio='8042bf'
def start(rig='assets/cast/Dad-V4.blend'):
 global H;H="Head"
 global B,W
 reset(rig);B=color('100b14');W=color('ffffff')
def put(o,p,parent=None):
 o.parent=parent;o.location=p;return o
def empty(n,p=(0,0,0),pa=None):
 o=put(link(b.data.objects.new(n,None)),p,pa);o.empty_display_size=.18;return o
def part(pa,p,d,c,r=.04,style='box',name='Plate'):
 key=(style,tuple(d),str(c),r)
 if key not in cache:
  if style=='box':b.ops.mesh.primitive_cube_add(size=1)
  elif style=='ball':b.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.5)
  else:b.ops.mesh.primitive_cylinder_add(vertices=32,radius=.5,depth=1)
  o=b.context.object
  for v in o.data.vertices:v.co=V([v.co[j]*d[j] for j in range(3)])
  o.data.materials.append(color(c))
  if style=='ball':
   for f in o.data.polygons:f.use_smooth=True
  elif r:
   m=o.modifiers.new('Edge','BEVEL');m.width=min(min(d)*.44,r);m.segments=3;o.modifiers.new('Light','WEIGHTED_NORMAL')
  cache[key]=o
 else:o=link(cache[key].copy())
 o.name=name;return put(o,p,pa)
def oval(pa,p,d,c):return part(pa,p,d,c,0,'ball','Detail')
def disc(pa,p,r,h,c,tilt=0):
 o=part(pa,p,(2*r,2*r,h),c,.03,'cyl','Disc');o.rotation_euler.x=rad(tilt);return o
def rod(pa,a,d,w,c,style='cyl'):
 v=V(d)-V(a);o=part(pa,(V(a)+V(d))/2,(w,w,v.length+.016),c,.035,style,'Link');o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def asset(pa,n,p,d,c=None,node=None,rotz=0):
 key=(n,node)
 if key not in cache:
  b.ops.import_scene.gltf(filepath=str(root/'assets/kenney'/(n+'.glb')))
  items=list(b.context.selected_objects)
  src=next(o for o in items if o.type=='MESH' and (not node or o.name.split('.')[0]==node))
  me=src.data.copy();v=[a.co for a in me.vertices];ctr=V([(min(q)+max(q))/2 for q in zip(*v)]);me.transform(M.Translation(-ctr));cache[key]=(me,src.dimensions.copy())
  for o in items:b.data.objects.remove(o,do_unlink=True)
 me,dim=cache[key];o=put(link(b.data.objects.new(node or n,me.copy() if c else me)),p,pa)
 if c:
  o.data.materials.clear();o.data.materials.append(color(c))
 o.scale=tuple(a/max(b,.0001) for a,b in zip(d,dim));o.rotation_euler.z=rad(rotz);return o
def text(pa,p,t,h,c):
 f=b.data.curves.new('Type','FONT');f.body=t;f.size=h;f.align_x='CENTER';f.align_y='CENTER';f.extrude=.006;f.materials.append(color(c))
 o=put(link(b.data.objects.new(t,f)),p,pa);o.rotation_euler.x=pi/2
def shoot(n,target,eye,size,save=False,h=508):
 S.render.resolution_y=h;cam.location=eye;cam.data.ortho_scale=size;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
 S.render.filepath=str(root/'previews'/f'{n}.png')
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   u=area.spaces.active;u.region_3d.view_perspective='CAMERA';u.overlay.show_overlays=False
 b.context.view_layer.update()
 if save:
  for im in b.data.images:
   if im.source=='FILE' and not im.packed_file:im.pack()
  S.render.filepath='//preview.png';b.ops.wm.save_as_mainfile(filepath=str(root/'scenes'/f'{n}.blend'),compress=True)
  S.render.filepath=str(root/'previews'/f'{n}.png')
 b.ops.render.render(write_still=True)
def pose(face=6,angles=(66,66),head=0,tilt=0,pitch=(0,0)):
 global names,i
 names=list(range(6))+['Strings','Fury','Tears'];A.id_properties_ui('Face').update(max=8,description='6 Bound, 7 Roar, 8 Grief')
 for i in range(6,9):
  for s in [-1,1]:
   dot(s*.185,.017,.165,.177,B,2);dot(s*.185,.017,.142,.158,W if i==6 else color('ff5925') if i==7 else W,3)
   if i==7:line(.035*s,.093,.333*s,.214,.042);dot(s*.189,0,.037,.06,W,5)
   if i==8:
    dot(s*.185,-.054,.066,.073,B,5);line(.176*s,-.108,.217*s,-.368,.044,color('73dbff'),7);line(.085*s,.27,.322*s,.16,.025)
  if i==6:line(-.10,-.248,.10,-.248)
  if i==7:dot(0,-.252,.167,.145);dot(0,-.32,.104,.057,color('d63c48'),5)
  if i==8:bend(-.12,-.285,.12,-.285,.058,.018)
 def rot(n,x,y,z):
  p=A.pose.bones[n];r=p.bone.matrix_local.to_quaternion();p.rotation_mode='QUATERNION';p.rotation_quaternion=r.inverted()@Q((0,0,1),rad(z))@Q((0,1,0),rad(y))@Q((1,0,0),rad(x))@r
 A['Face']=face;A.update_tag();rot('Head',head,0,tilt)
 for j,(s,l) in enumerate([(-1,'Left'),(1,'Right')]):
  rot(l+' Arm',pitch[j],-angles[j]*s,0);A.pose.bones[l+' Hand'].rotation_quaternion=Q((0,1,0),rad(s*80))
 b.context.view_layer.update()
def at(n,p):return A.matrix_world@A.pose.bones[n].matrix@A.data.bones[n].matrix_local.inverted()@V(p)
def hidden():
 for o in list(S.objects):
  if o.parent==A:b.data.objects.remove(o,do_unlink=True)
 b.data.objects.remove(A,do_unlink=True)
def yard():
 part(None,(0,0,-.16),(76,56,.31),'79bf62')
 for j in range(-4,5):
  asset(None,'city-suburban/fence-1x4',(j*6,8,1.32),(6,.27,2.64),'b96c44')
  asset(None,'nature/tree_blocks',(j*5.8,12,4+(j%3)*.5),(5,5,8+j%3))
 for x in [-13,13]:asset(None,'city-suburban/building-type-a',(x,16,4),(12,10,8))
 for j in range(14):
  x=-14+j*2.2;oval(None,(x,6,.38),(2.7,1.9,1.73),'359362')
def bot(k,pos,rot=0,targets=None,hole=False,custom_arms=False):
 label=['MASON','REDLINE','MOLE','ECHO'][k];c=['b55131',wine,Y,'82d9ec'][k];u=empty(label,pos);u.rotation_euler.z=rad(rot)
 def a(p,d,m,r=.06,par=u):return part(par,p,d,m,r)
 def item(n,p,d,m=None,node=None):return asset(u,n,p,d,m,node)
 for s in [-1,1]:
  x=s*.745
  a((x,0,1.6),(.71,.76,2.04),ink)
  a((x,-.14,1.15),(1.04,1.1,1.21),c)
  a((x,-.26,.33),(1.27,1.74,.66),ink,.13)
  a((x,-1.12,.36),(1.08,.1,.25),c)
  a((x,-.73,1.17),(.75,.1,.24),steel)
  disc(u,(x,-.74,1.48),.21,.14,W,90)
  if k==1:
   for z in [1.01,4.2]:item('car/wheel-truck',(s*(1.27 if z<2 else 1.56),0,z),(.46,1.42,1.42))
 a((0,0,2.33),(1.91,1.23,.68),steel)
 if k==0:
  for j in range(6):
   for g in range(5):
    if hole and j in [1,2,3,4] and g in [1,2,3]:continue
    a(((g-2)*.67,0,2.8+j*.435),(.655,1.49,.424),[c,'d97841','c05c34'][(j+g*2)%3],.035)
  for s in (-1,1):a((s*1.56,-.77,3.88),(.19,.19,2.67),ink)
 elif k==1:
  a((0,0,3.83),(2.96,1.68,2.65),c,.24)
  a((0,-.826,4.41),(2.72,.16,.98),ink)
  for s in [-1,1]:
   a((s*.672,-.92,4.4),(1.22,.08,.78),'447392')
   a((s*1.04,-.928,3.53),(.58,.17,.385),'fff7bf')
  for z in (3.17,3.41,3.65):a((0,-.94,z),(1.32,.13,.133),ink)
  a((0,-.84,2.836),(3.15,.5,.32),steel)
 elif k==2:
  item('factory/machine-fortified',(0,0,3.69),(2.94,1.81,2.34),c)
  a((0,-.942,3.82),(2.74,.2,1.6),ink)
  item('platformer/saw',(0,-1.15,3.84),(1.48,1.48,.26),steel).rotation_euler.x=pi/2
  disc(u,(0,-1.36,3.84),.29,.25,Y,90)
 else:
  a((0,0,3.75),(1.99,1.25,2.56),steel,.28)
  for j in range(5):a((0,-.07,2.97+.39*j),(2.26+.17*j,1.43,.23),c)
  for s in (-1,1):disc(u,(s*1.46,.39,4.12),.37,2.46,snow)
  disc(u,(0,-.98,3.93),.59,.37,ink,90);disc(u,(0,-1.18,3.93),.381,.12,glow,90)
 h=empty(label+' | detachable head',(0,0,5.66 if k!=2 else 5.48),u)
 if k==2:
  oval(h,(0,0,0),(2.11,1.96,1.96),steel);asset(h,'prototype/hat-hard',(0,0,.71),(2.31,2.2,.88),Y)
  for s in [-1,1]:oval(h,(s*.446,-.918,.016),(.48,.24,.48),glow)
 else:
  part(h,(0,0,0),(1.87,1.5,1.39),c,.23)
  part(h,(0,-.724,0),(1.74,.19,.74),ink,.14)
  for s in [-1,1]:
   part(h,(s*.393,-.838,0),(.49,.11,.24),glow,.06).rotation_euler.y=-s*.22
   part(h,(s*.96,0,.1),(.24,.77,.7),steel)
  if k==0:part(h,(0,0,.695),(2.25,1.79,.22),'f6cf92')
  if k==1:part(h,(0,0,.728),(1.22,.56,.21),'ffcc31')
  if k==3:
   for s in (-1,1):rod(h,(s*.57,0,.54),(s*.94,0,1.27),.075,W);oval(h,(s*.94,0,1.27),(.22,)*3,glow)
 b.context.view_layer.update()
 for j,s in enumerate([-1,1]):
  if custom_arms:break
  sh=V((s*1.69,0,4.64));end=V((s*2.01,-.72,2.26)) if not targets else u.matrix_world.inverted()@V(targets[j])
  elbow=sh.lerp(end,.48)+V((s*.44,-.38,-.23))
  for v in (sh,elbow,end):oval(u,v,(.81,)*3,ink)
  for v,w in [(sh,elbow),(elbow,end)]:
   rod(u,v,w,.51,steel)
   rod(u,v.lerp(w,.15),v.lerp(w,.74),.81,c,'box')
   rod(u,v.lerp(w,.73),v.lerp(w,.82),.84,ink,'box')
  disc(u,sh+V((0,-.4,0)),.24,.17,W,90)
  if not targets:
   for side in [-1,1]:
    rod(u,end+V((.27*side,0,0)),end+V((.322*side,-.22,-.59)),.203,steel,'box')
 return u
def lineup():
 start();hidden()
 for j in range(4):
  x=(j-1.5)*5.68;bot(j,(x,0,0),-5 if j<2 else 5)
  part(None,(x,0,-.174),(5.45,4,.336),ink)
  text(None,(x,-2.13,-.68),['01  MASON','02  REDLINE','03  MOLE','04  ECHO'][j],.495,W)
 S.world.color=(.04,.075,.143);shoot('robots',(0,0,3.03),(0,-33,7.4),23.2,True,401)
def cuffs(p,axis,r,col):
 z=V(axis).normalized();a=z.orthogonal().normalized();d=z.cross(a)
 for j in range(12):
  def at(q):return V(p)+(cos(q*pi/6)*a+sin(q*pi/6)*d)*r
  rod(None,at(j),at(j+1),.225,col if j%3 else ink,'box')
def pull(step):
 start();pose(6,(54,54),4);yard()
 A.location=(0,-step*.72,0);b.context.view_layer.update()
 for s,side in [(-1,'Left'),(1,'Right')]:
  arm=at(side+' Arm',(s*1.49,0,2.31));leg=at(side+' Leg',(s*.544,0,.86))
  axis=at(side+' Arm',(s*1.49,0,2.02))-arm
  for j,(p,x,y,r,h) in enumerate([(arm,8.86,1,.56,axis),(leg,4.77,3.45,.675,(0,0,1))]):
   k=j*2+int(s>0);co=['c86332',wine,Y,'7ae3ff'][k]
   if step>=1:cuffs(p,h,r,co)
   tg=[p+V((0,.36+(1-step)*1.86 if step<1 else .36,v*.344)) for v in [-1,1]]
   bot(k,(s*x,y-step*.25,0),-s*48,tg)
   if step==2:
    for q in range(4):oval(None,(s*x+.22*q,y+.23*q,.10+q*.12),(.36,.35,.32),'754022')
 shoot('pull'+str(step),(0,0,3.66),(0,-28,13.6),24.1,step==1,412)
def xyz(p):return V((p[0],p[2],p[1]))
def geo(n,k,m,p,scale=(1,1,1),bone=None):
 o=mesh(n,[xyz(a) for a in k['verts']],[a[::-1] for a in k['faces']])
 bind(o,bone,m,p);o.scale=scale;u=o.data.uv_layers.new()
 for l in o.data.loops:
  x,y=k['uvs'][l.vertex_index];u.data[l.index].uv=(x,1-y)
 o.data.normals_split_custom_set_from_vertices([xyz(a) for a in k['normals']])
 return o
def tex(file):
 if file not in cache:
  m=mat(file,(1,1,1));nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=b.data.images.load(str(root/'assets/cast'/file));t.image.pack();nt.links.new(t.outputs[0],nt.nodes.get('Principled BSDF').inputs[0]);nt.nodes.active=t;cache[file]=m
 return cache[file]
def actor(role,loc,sz=1,mood='normal',hair='jax',outfit=None,coat='293249',ch='261e1e'):
 J=json.load(open(root/'assets/cast/jax/avatar.json'));u=empty(role,loc);u.scale=(sz,)*3;skin=color('ffbe8a')
 for n,k in J['parts'].items():
  c=skin if n=='Head' else tex(outfit) if outfit else color(coat if 'Leg' not in n else '22243a')
  joint=empty(role+' '+n,xyz(k['pivot']),u)
  o=geo(role+' | '+n,k,c,xyz(k['center'])-xyz(k['pivot']));o.parent=joint
  if n=='Head':h=empty('Face',(0,0,.5),joint)
  if 'Arm' in n and not outfit:part(joint,(.5 if 'Right' in n else -.5,0,-1.295),(1.007,1.01,.404),skin,.067)
 if hair:
  g=json.load(open(root/'assets/cast'/hair/'avatar.json'))['accessories'][0]
  o=geo(role+' hair',g,tex(hair+'/'+g['texture']) if not ch else color(ch),(0,0,.172 if role in ['Baby','Brother','Puppet Man','Uncle'] else .075),(1.02,)*3);o.parent=h
 for s in [-1,1]:
  x=s*.218
  if mood=='down':rod(h,(s*.113,-.611,.035),(s*.301,-.55,-.01),.043,B)
  else:
   if mood=='wow':oval(h,(x,-.56,.021),(.28,.113,.321),W)
   oval(h,(x,-.607,.02),(.085,.081,.131),B)
   if mood=='evil':rod(h,(s*.068,-.605,.117),(s*.353,-.529,.26),.055,B)
 if mood in ['wow','down']:oval(h,(0,-.599,-.213),(.195,.078,.223 if mood=='wow' else .057),B)
 else:
  for s in [-1,1]:rod(h,(0,-.609,-.258),(s*.189,-.584,-.201+s*.038),.045,B)
 if role in ['Grandpa','Puppet Man']:
  c=Y if role=='Grandpa' else ink
  disc(h,(0,0,.67),.962,.113,c);disc(h,(0,0,1.153),.642,.94,c);disc(h,(0,0,.854),.657,.196,'602085' if role!='Grandpa' else 'e3780e')
 if role in ['Grandma','Uncle']:
  asset(h,'mini-characters/aid-glasses',(0,-.614,.038),(1.27,.26,.503),ink)
 if role=='Uncle':
  part(u,(0,.729,.16),(2.39,1.11,2.46),teal,.126)
  rod(u,(1,.94,.37),(1.574,.55,2.51),.092,steel);oval(u,(1.574,.55,2.51),(.365,)*3,wine)
 if role in ['Bruno','Puppet Man','Grandpa']:
  part(u,(0,-.507,.455),(.56,.047,1.061),W)
  part(u,(0,-.561,.221),(.254,.057,1.4),vio if role=='Puppet Man' else wine)
 if role=='Bruno':
  asset(h,'mini-characters/aid-sunglasses',(0,-.605,.038),(1.27,.26,.503),ink)
  for k in range(6):part(h,((k-2.5)*.089,-.601,-.211),(.082,.091,.15),snow)
 if role=='Grandpa':
  for s in [-1,1]:
   oval(h,(s*.218,-.594,.026),(.245,.12,.273),Y);oval(h,(s*.218,-.67,.023),(.05,.038,.057),W)
 return u
def cast():
 start();pose(4,(20,20));A.location=(-10.9,0,0)
 for x,n,k,h,o,c,d,m in [(-6.04,'Jax',.82,'jax','jax/body.png',ink,None,'wow'),(-2.84,'Mom',.95,'mom','lead_f.png',ink,'efd7ab','evil'),(.72,'Brother',.79,'ben','ziggy.png',ink,'392538','normal'),(3.35,'Baby',.424,'rosa',None,'ff789f','f8e3ab','normal'),(9.51,'Grandma',.86,'rosa',None,'9177ce','eae4de','normal'),(13.56,'Grandpa',.94,None,None,Y,None,'normal'),(18.01,'Uncle',.94,'remy','father_new.png',ink,'252437','wow'),(22.5,'Bruno',1.13,None,None,ink,None,'normal'),(27.1,'Puppet Man',1,'ben',None,'312542','170e20','evil')]:
  actor(n,(x,0,3*k),k,m,h,o,c,d)
  text(None,(x,-1.61,-.6),n,.49,W)
 text(None,(-10.9,-1.61,-.6),'Dad',.49,W)
 S.world.color=(.052,.085,.16)
 for j,x in enumerate([-5.36,18.23]):shoot('cast'+str(j),(x,0,4),(x,-33,6.9),21.7,j==0,457)
def run_jobs():
 for job in sys.argv[sys.argv.index('--')+1:]:
  if job=='bots':lineup()
  elif job[-1].isdigit():globals()[job[:-1]](int(job[-1]))
  else:globals()[job]()
def base_room():
 S.world.color=(.05,.069,.12)
 part(None,(0,0,-.18),(43,29,.34),'dad3c4')
 part(None,(0,0,.006),(5,23,.025),'a73842')
 for s in [-1,1]:
  part(None,(s*2.35,0,.045),(.09,23,.022),Y)
  for x in [6,11]:
   part(None,(s*x,4,6),(1.18,1.34,12),'ceb991')
   part(None,(s*x,4,.28),(1.31,1.48,.56),Y)
 for j in range(13):
  x=(j-6)*2.34;part(None,(x,7,6),(2.31,.47,13),'aa9e90')
  part(None,(x,6.73,7.2),(2.326,.1,.14),Y)
 for x in [-7,7]:asset(None,'furniture/bedSingle',(x,2,1.06),(3.8,5.4,2.12))
 for x in [-3,0,3]:asset(None,'factory/screen-wide',(x,6.29,5),(2.79,.41,1.86))
def hold(step):
 start();pose([6,7,8][step],(0,0),[7,-23,21][step],0,(-90,-90));base_room()
 for s,l in [(-1,'Left'),(1,'Right')]:
  A.pose.bones[l+' Hand'].rotation_quaternion=Q((0,1,0),rad(-90*s))
 b.context.view_layer.update()
 if step==2:
  for l in ['Left','Right']:
   p=A.pose.bones[l+' Arm'];r=p.bone.matrix_local.to_quaternion();p.rotation_quaternion=r.inverted()@Q((1,0,0),rad(-70))@r
  b.context.view_layer.update()
 palm=at('Right Hand',(1.49,0,1.815))
 print('PALM',palm)
 j=actor('Jax',(-.23,palm.y-.09,palm.z+.891),.86,'down','jax','jax/body.png',ch=None)
 j.rotation_euler=M(((0,0,-1),(1,0,0),(0,-1,0))).to_euler()
 for partname in ['Right','Left']:
  b.data.objects['Jax '+partname+' Arm'].rotation_euler.x=rad(16)
 if step!=2:
  for s,l in [(-1,'Left'),(1,'Right')]:
   for k,anchor in enumerate([at(l+' Arm',(1.49*s,0,2.2)),at(l+' Arm',(1.49*s,0,3.5)),at(l+' Arm',(1.49*s,0,4.38)),V((s*.6,.4,7.87))]):
    for a in [-1,0,1]:
     p=anchor+V((.22*a,0,.02));end=p+V((.52*a+s*1.63,.5,7))
     if step==1:
      rod(None,p,p.lerp(end,.19)+V((s*.44,0,0)),.033,'ffec74');p=p.lerp(end,.43)+V((a*.45,0,0))
     rod(None,p,end,.028,'ffffdb')
 shoot('hold'+str(step),(0,-1,6.21 if step!=2 else 5.85),(-6,-23,12.4),12.8,step==2,634)
def snap(step):
 start();pose(6,(21+step*6,21+step*6),-7)
 S.world.color=(.29,.6,1)
 for j in range(8):asset(None,'city-commercial/building-i',((j-3.5)*4.34,9,-2.4-j%3),(4,4,11))
 for s,l in [(-1,'Left'),(1,'Right')]:
  o=b.data.objects[l+' Arm | sculpt']
  for v in o.data.vertices:
   f=1+(.35 if step else 0)*math.exp(-((v.co.z-3.85)/.68)**2)
   v.co.x=(v.co.x-s*1.49)*f+s*1.49;v.co.y*=f
 bot(1,(0,2.25,3.81),0,[(-3.41-1.19*step,0,5.3),(3.41+1.19*step,0,5.3)])
 for s in [-1,1]:
  x=3.65 if step==0 else 4.23 if step==1 else 6.05
  a=V((s*x,0,5.31));m=V((s*(x-.38),-1.68,5.31+.38*step*s));p=V((s*[.05,.38,3.86][step],-1.88,m.z))
  rod(None,a,m,.57,wine,'box');rod(None,m,p,.58,wine,'box');part(None,p,(.48,.81,.849),steel)
  if step:
   for j in range(6):
    q=p+V((0,-.5,0));rod(None,q,q+V((cos(j*1.047),0,sin(j*1.047)))*.66,.05,Y)
 shoot('snap'+str(step),(0,0,6.34),(4,-26,8),16.72,step==1)
def hole():
 start();hidden();yard();bot(0,(0,0,0),hole=True)
 u=actor('Dave',(0,5.26,2.73),.78,'normal','ben','lead_m.png',ch='b7bacc')
 b.data.objects['Dave Right Arm'].rotation_euler.y=rad(-150)
 shoot('hole',(0,0,3.91),(0,-19,3.91),4.75,True)
def reveal():
 start();hidden();base_room()
 for s in [-1,1]:
  part(None,(s*3.86,0,4),(7.71,.265,8.13),ink,.08)
  part(None,(s*3.86,-.17,4),(7.38,.08,7.79),'293854')
  text(None,(s*3.86,-.26,7.12),('03    DECOY' if s<0 else '04    FAMILY'),.62,glow)
  u=actor('Copy' if s<0 else 'Real',(s*3.72,-1.77,2.96),.94,'down' if s<0 else 'wow','jax','jax/body.png',ch=None)
  u.rotation_euler.z=rad(-12*s)
  asset(None,'food/banana',(s*2.36,-2.6,2.04),(1.54,.48,.705))
  part(None,(s*3.86,-2,.088),(7.29,4,.16),steel)
 shoot('reveal',(0,0,4.09),(0,-25,5.5),16.99,True)
def floor():
 start();pose(8,(24,24),-23,0,(-97,-97));base_room()
 # The straight R6 legs fold back from the hip as one piece.
 for name,angle in [('Torso',47),('Left Leg',40),('Right Leg',40)]:
  p=A.pose.bones[name];r=p.bone.matrix_local.to_quaternion()
  p.rotation_mode='QUATERNION';p.rotation_quaternion=r.inverted()@Q((1,0,0),rad(angle))@r
 for s,l in [(-1,'Left'),(1,'Right')]:
  A.pose.bones[l+' Hand'].rotation_quaternion=Q((0,1,0),rad(-90*s))
 b.context.view_layer.update()
 A.location.z+=.97-at('Right Leg',(.544,0,2.27)).z
 b.context.view_layer.update()
 palm=at('Right Hand',(1.49,0,1.815))
 print('FLOOR',palm)
 j=actor('Jax',(-.27,-5.17,.543),.86,'down','jax','jax/body.png',ch=None)
 j.rotation_euler=M(((0,0,-1),(1,0,0),(0,-1,0))).to_euler()
 shoot('floor',(0,-2.6,2.33),(-6,-19,9.4),12.3,True,634)

def strings():
 start();pose(6,(25,25),-12);base_room()
 part(None,(0,0,14.55),(31,28,.45),'3e3848')
 for x in [-5,0,5]:
  part(None,(x,0,14.2),(.2,22,.15),'fcd576')
 for s,l in [(-1,'Left'),(1,'Right')]:
  for k,anchor in enumerate([at(l+' Arm',(1.49*s,0,2.1)),at(l+' Arm',(1.49*s,0,4.38)),at('Head',(.48*s,.09,5.7))]):
   end=V(((5.7-2.26*k)*s,-.5*k,14.31))
   disc(None,end,.32,.13,ink)
   for a in [-1,0,1]:
    delta=V((.133*a,0,0))
    rod(None,anchor+delta,end+delta,.041,'fff6a2')
 shoot('strings',(0,0,9.53),(-2.5,-10,6.2),15.5,True,768)
if __name__=='__main__':run_jobs()
