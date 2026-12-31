"""Native keyframing and camera only; no render/secrets/network. All local output is editable, private."""
import bpy as b,math,json,pathlib,hashlib,sys
from mathutils import Vector
from math import pi,sin,cos,radians as rad
import os
P=pathlib.Path.cwd(); J=P/'job';S=b.context.scene
b.context.preferences.filepaths.save_version=0
def import_all(path,who,all_obj=True):
 with b.data.libraries.load(str(path),link=False) as (a,z):
  z.images=[i for i in a.images if 'Misc' in i or i.startswith('Family Misc')]
  if all_obj:z.objects=list(a.objects)
  else:z.collections=[who]
 coll=b.data.collections.new('SICK actor '+who);S.collection.children.link(coll)
 selected=z.objects if all_obj else [o for c in z.collections for o in c.all_objects]
 for o in selected:
  if o and o.name not in coll.objects:coll.objects.link(o)
 for im in z.images:
  if im:im.use_fake_user=True
 return list(selected)
groups={}
groups['Redhead']=import_all(J/'donors/Family-Redhead-Actor-Only.blend','Redhead')
groups['Mom']=import_all(J/'donors/Family-Mom-Actor-Only.blend','Mom')
groups['Grandpa']=import_all(J/'donors/Family-Spelling-Support.blend','Grandpa',False)
import runpy
controls_report=runpy.run_path(str(pathlib.Path(__file__).resolve().with_name('face_controls.py')))['controls'](S,not J.name.startswith('S05-donor'))
owner={o.name:k for k,objs in groups.items() for o in objs}
M={m.name:m for m in b.data.materials}
for name,v in dict(teal='60aaa5',blush='e79a8d',cream='fff2d7',lime='88b453',white='fffaf0',ink='28344a',ochre='e9a644',mint='b9d3a3',blue='578bb7',coral='d95b49',aqua='4db6af').items():
 if name in M:continue
 m=b.data.materials.new(name);m.use_nodes=True;c=tuple(((int(v[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,);m.diffuse_color=c;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=c;M[name]=m
def addmesh(n,p,scale,c,typ='uv'):
 if typ=='uv': b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=p)
 elif typ=='ico':b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,location=p)
 elif typ=='cone':b.ops.mesh.primitive_cone_add(vertices=14,radius1=1,radius2=.05,depth=2,location=p)
 o=b.context.object;o.name=n;o.scale=scale;o.data.materials.append(M[c]);return o
def e(n,p):
 o=b.data.objects.new(n,None);S.collection.objects.link(o);o.location=p;return o
def attach(o,pa,p):
 o.parent=pa;o.location=p
def k(o,field,f,v):
 setattr(o,field,v);o.keyframe_insert(data_path=field,frame=f)
def rot(o,f,xyz):k(o,'rotation_euler',f,tuple(rad(a) for a in xyz))
def root(w):return S.objects[w]
def joint(w,part):return S.objects[w+' '+part]
def pose(w,f,xyz,yaw,angles):
 o=root(w);k(o,'location',f,xyz);rot(o,f,(0,0,yaw))
 for pn in ['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']:rot(joint(w,pn),f,angles.get(pn,(0,0,0)))
# Orient the set's dining side: existing staging chairs were decor-sized; move furniture and pads to true seated R6 supports.
def box(n,p,s,c,r=.03):
 vs=[(x*s[0],y*s[1],z*s[2]) for x in (-.5,.5) for y in (-.5,.5) for z in (-.5,.5)]; fs=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
 me=b.data.meshes.new(n+' geom');me.from_pydata(vs,[],fs);me.update();o=b.data.objects.new(n,me);S.collection.objects.link(o);o.location=p;me.materials.append(M[c])
 if r:mo=o.modifiers.new('edge round','BEVEL');mo.width=r;mo.segments=3
 return o
for o in list(S.objects):
 if o.name.startswith(('breakfast chair seat','chair back','chair foot','breakfast tabletop','table leg')):b.data.objects.remove(o,do_unlink=True)
# Rebuild the actual green corridor for the last run, physically separate from staircase.
box('passage floor',(93,2,-.12),(18,15,.24),'oak',.014);box('green gallery wall',(93,7.5,4),(18,.34,8),'mint',.012);box('gallery skirting',(93,7.28,.275),(18,.14,.55),'cream',.02)
for ix,(px,shade) in enumerate([(88.6,'aqua'),(92.2,'blue'),(95.8,'coral')]):
 box('gallery frame '+str(ix),(px,7.22,5.35),(2.1,.12,1.65),'oak',.035);box('gallery mat '+str(ix),(px,7.14,5.35),(1.88,.055,1.43),'cream');box('gallery image '+str(ix),(px,7.10,5.05),(1.72,.03,.63),shade,.01)
l=b.data.lights.new('passage softbox','AREA');l.energy=1250;l.shape='DISK';l.size=7;o=b.data.objects.new('passage softbox',l);S.collection.objects.link(o);o.location=(90,-5,9);o.rotation_euler=(Vector((92,3,2))-o.location).to_track_quat('-Z','Y').to_euler()
for j,(x,w) in enumerate([(59.0,'Grandpa'),(62.9,'Redhead'),(66.8,'Mom')]):
 box('Seat cushion '+w,(x,1.0,2.0),(2.38,2.2,.26),'teal',.1);box('chair frame '+w,(x,2.13,2.64),(2.4,.19,2.7),'cedar',.07)
 for side in (-1,1):
  for along in (-1,1):box('leg '+w,(x+side*.95,1.+along*.76,.91),(.19,.22,1.82),'walnut',.03)
box('honey dining tabletop',(62.9,-1.13,2.77),(12.15,2.62,.26),'oak',.11)
for x in (57.4,68.4):
 for y in (-2.1,-.1):box('table apron foot',(x,y,1.32),(.34,.34,2.65),'walnut',.04)
for i,x in enumerate([59,62.9,66.8]):
 # Lathed bowl with real hollow, rim/foot; no copied model or texture.
 verts=[];faces=[];ring=[(.28,0),(.35,.05),(.67,.38),(.65,.43),(.59,.41),(.32,.12),(.12,.1)]
 for rr,z in ring:
  for j in range(32):verts.append((rr*cos(j*2*pi/32),rr*sin(j*2*pi/32),z))
 for a in range(len(ring)-1):
  for j in range(32):faces.append((32*a+j,32*a+(j+1)%32,32*(a+1)+(j+1)%32,32*(a+1)+j))
 me=b.data.meshes.new('bowl ring mesh');me.from_pydata(verts,[],faces);me.update();o=b.data.objects.new('family breakfast bowl '+str(i),me);S.collection.objects.link(o);o.location=(x,-.74,2.90);me.materials.append(M['walnut']);addmesh('soup surface '+str(i),(x,-.74,3.22),(.57,.57,.025),'ochre')
# Private, original slipper (house slipper not canonical flip-flop). Rigid anchor in Mom's hand, no screenshot used.
sl=e('sick.pink-slipper.anchor',(0,0,0));attach(sl,joint('Mom','Right Arm'),(0,-.02,-1.75))
for n,offset,scale,c in [('cream felt sole',(0,0,.07),(.49,.55,.16),'cream'),('pink felt upper',(0,-.08,.23),(.43,.37,.19),'blush')]:
 o=addmesh(n,(0,0,0),scale,c);attach(o,sl,offset)
g=e('sick.germ.callback',(0,0,0))
o=addmesh('germ round body',(0,0,0),(.56,.54,.58),'lime','ico');attach(o,g,(0,0,0))
for j in range(12):
 t=j*2*pi/12;v=Vector((sin(t),.15*cos(3*t),cos(t))).normalized();o=addmesh('germ blunt spike',(0,0,0),(.095,.095,.21),'lime','cone');attach(o,g,v*.64);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
for side in (-1,1):
 o=addmesh('germ eye',(0,0,0),(.16,.052,.145),'white');attach(o,g,(side*.22,-.49,.13));o=addmesh('germ pupil',(0,0,0),(.064,.037,.065),'ink');attach(o,g,(side*.20,-.538,.13))
# Store props well away from scene when absent: this is animation placement, no new characters or render claim.
def shiftable(node,f,loc):k(node,'location',f,loc)
props={'slipper':sl.name,'germ':g.name}
camera_data=b.data.cameras.new('S05 story lens');C=b.data.objects.new('S05 story camera',camera_data);S.collection.objects.link(C);S.camera=C;C.rotation_mode='QUATERNION';C.data.sensor_fit='VERTICAL';C.data.sensor_height=32;C.data.clip_start=.035;C.data.clip_end=180;C.data.lens=32
def cam(f,pos,aim,lens):
 k(C,'location',f,pos);q=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y');k(C,'rotation_quaternion',f,q);C.data.lens=lens;C.data.keyframe_insert('lens',frame=f)
# Local f=1 maps output907/src1814, f134 =1040/src2080. Source cut at odd frame rounds to next covered ordinal.
def Sstep(f):
 # Six deliberate short land/step phases. Alternating R6 legs and actual tread-top elevations. Physical gate reviews per-frame support; no claim before output.
 scale=.95; run=1.32; drop=.36; half=.5*scale; length=2*scale; R=math.hypot(half,length); alpha=math.atan2(half,length)
 t=(f-1)/9; j=min(4,int(t)); u=t-j; phi=math.atan2(drop,run); dd=math.hypot(run,drop)
 start=-run*.5+math.sin(phi)*math.sqrt(R*R-dd*dd*.25)
 dx=start+run*u
 standang=math.degrees(alpha+math.asin(dx/R));ztoe=4.23-j*drop
 toe=52.6+j*run+.46;hipx=toe+dx;hipz=ztoe+math.sqrt(R*R-dx*dx)
 # Swing from previous toe to next. The side rotation creates genuine clearance without translating native pivots.
 xrel=-run+2*run*(u*u*(3-2*u))-dx
 ang=math.degrees(alpha-math.asin(max(-1,min(1,xrel/R))))
 lateral=35*math.sin(math.pi*u)**.80
 sign=1 if j%2==0 else -1
 which='Left' if sign==1 else 'Right'; other='Right' if sign==1 else 'Left'
 angles={which+' Leg':(standang,0,0),other+' Leg':(ang,-sign*lateral,0),
         'Left Arm':(sign*(10.-22.*u),-5,0),'Right Arm':(-sign*(10.-22.*u),5,0),
         'Head':(1,0,-22+2*sin(pi*u))}
 return (hipx,3.50,hipz+.95-(.0095+.034*math.sin(math.pi*.5*u))),90,angles
def sitting(w,f,x,flinch):
 sc=root(w).scale.z
 ang={'Left Leg':(-88,0,0),'Right Leg':(-88,0,0),'Left Arm':(-37-29*flinch,-5,0),'Right Arm':(-35-24*flinch,7,0),'Head':(-2+7*flinch,0,-15*flinch)}
 # For a rotated rigid lower block, support is hip-height minus half of the shoe depth in seated pose.
 return (x,1.12,2.13+1.50*sc),0,ang
def posepark(w,f):pose(w,f,(100+(0 if w=='Redhead' else 6),20,3),0,{})
for f in range(1,135):
 if f<=46:
  pose('Mom',f,*Sstep(f));posepark('Grandpa',f);posepark('Redhead',f);shiftable(g,f,(1000,0,0));k(sl,'scale',f,(.0001,)*3)
  u=(f-1)/45;cam(f,(56.+5.4*u,-8.3,7.3-1.25*u),(53.25+6.1*u,3.5,6.45-1.72*u),32)
 elif f<=70:
  u=(f-47)/23;whip=min(1,max(0,(u-.25)/.30));lift=sin(min(1,max(0,u/.55))*pi/2);pose('Mom',f,(62.65,4.2,2.85+.023),-9,{'Right Arm':(-72*lift,-11-36*lift,27*lift),'Left Arm':(-6,-7,0),'Head':(3,0,15-25*whip)})
  posepark('Grandpa',f);posepark('Redhead',f);k(sl,'scale',f,(1,)*3);shiftable(g,f,(62.0-2.9*whip,3.08,3.7+1.2*sin(pi*whip)));k(g,'rotation_euler',f,(0,whip*4.0,.3))
  cam(f,(62.0,-7.9+.20*u,3.18),(62.1,3.05,2.95+.16*u),31)
 elif f<=102:
  u=(f-71)/31;flinch=sin(max(0,min(1,(u-.22)/.22))*pi/2);shiftable(g,f,(1000,0,0));k(sl,'scale',f,(.0001,)*3)
  for w,x in [('Grandpa',59.0),('Redhead',62.9),('Mom',66.8)]:pose(w,f,*sitting(w,f,x,flinch))
  cam(f,(62.8,-21.0+.3*u,6.4),(62.9,.77,3.24+.22*flinch),29)
 else:
  u=(f-103)/31;shiftable(g,f,(1000,0,0));k(sl,'scale',f,(.0001,)*3);posepark('Grandpa',f)
  for w,x,phase in [('Redhead',90.5,0.),('Mom',94.6,pi)]:
   sc=root(w).scale.z; lift=.5*sc; L=2*sc;R=math.hypot(lift,L);alpha=math.atan2(lift,L);stride=.85
   lane=(f-103)/7.75+(0.5 if w=='Mom' else 0.);j=int(lane);q=lane-j;dx=stride*(q-.5)
   ph=j%2; sign=1 if ph==0 else -1;st=math.degrees(alpha+math.asin(dx/R))
   swingx=-stride+2*stride*(q*q*(3-2*q))-dx; swing=math.degrees(alpha-math.asin(swingx/R));lat=25*sin(pi*q)**.8
   support='Left' if not ph else 'Right';swing_side='Right' if not ph else 'Left'
   zz=math.sqrt(R*R-dx*dx)+sc
   pose(w,f,(x,5.80-3.4*u,zz-.018),0,{support+' Leg':(st,0,0),swing_side+' Leg':(swing,-sign*lat,0),'Right Arm':(-sign*(31-62*q)-13,4,0),'Left Arm':(sign*(31-62*q)-13,-4,0),'Head':(-2+4*sin(pi*q),0,1)})
  cam(f,(92.55,-12.1-1.8*u,4.45),(92.55,5.25-3.25*u,2.67+.18*u),29)
for o in list(S.objects)+[camera_data]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for kp in fc.keyframe_points:kp.interpolation='LINEAR' if kp.co.x not in [46,70,102] else 'CONSTANT'
S.frame_start=1;S.frame_end=134;S.frame_set(1);S.name='S05 • The second alarm';S['episode']='SICK';S['output_ordinals']='907..1040';S['stage']='V1.1 candidate NO approval';S['approach']='all new modeled house, original canonical C6 Jax/mom/grandpa; no imported environment, no recast'
b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True)
(P/'s05-members.json').write_text(json.dumps(dict(actors={w:[o.name for o in objs] for w,objs in groups.items()},cameras=[C.name],prop_anchors=props),indent=2))
print('editable scene',len(S.objects),[o.name for o in S.objects if o.type=='CAMERA'])
