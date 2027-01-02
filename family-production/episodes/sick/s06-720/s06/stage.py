"""SICK S06, source F818–1326: native main cast and red-door test. No image/video render, no source media import."""
from pathlib import Path
import bpy as b,math,json,os
from mathutils import Vector,Euler
w=Path.cwd();s=b.context.scene; actors={};idx=json.loads((w/'cast-index.local.json').read_text());root=lambda a:s.objects[{'Dad':'DAD | R6'}.get(a,a)];rad=math.radians
def append(who,source,collection=None):
 with b.data.libraries.load(str(source),link=False) as (have,new):
  if collection:new.collections=[collection]
  else:new.objects=have.objects
  new.images=[n for n in have.images if 'Misc' in n]
 obs=new.objects if not collection else list(new.collections[0].all_objects);col=b.data.collections.new('S06 native '+who);s.collection.children.link(col)
 for o in obs:
  if o:col.objects.link(o)
 for im in new.images:
  if im:im.use_fake_user=True
 actors[who]=[o.name for o in obs]
for who in ['Mom','Redhead','Dad']:
 append(who,w/'donors'/(who+'.blend'), who if who in {'Grandpa','BabySister'} else None)
# Avoid real stock/text. The same source-driven kitchen pajamas & sick props remain with Mom from S02.
groups={k:[s.objects[n] for n in v] for k,v in actors.items()}
def key(o,name,f,val):
 setattr(o,name,val);o.keyframe_insert(name,frame=f)
def rot(o,f,degs):o.rotation_mode='XYZ';key(o,'rotation_euler',f,tuple(map(rad,degs)))
def joint(a,n,f,degs):
 if a=='Dad':
  pb=root(a).pose.bones[n];q=pb.bone.matrix_local.to_quaternion();pb.rotation_mode='QUATERNION';pb.rotation_quaternion=q.inverted()@Euler(tuple(map(rad,degs))).to_quaternion()@q;pb.keyframe_insert('rotation_quaternion',frame=f)
 else:rot(s.objects[a+' '+n],f,degs)
def pose(a,f,location,yaw,angles):
 key(root(a),'location',f,location);rot(root(a),f,(0,0,yaw))
 for n in ['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']:joint(a,n,f,angles.get(n,(0,0,0)))
def mat(n,c):
 m=b.data.materials.get(n)
 if m:return m
 m=b.data.materials.new(n);m.use_nodes=True;rgb=tuple((int(c[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1.,);m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=rgb;m.diffuse_color=rgb;return m
def bx(n,loc,dim,color,parent=None):
 x,y,z=(v*.5 for v in dim);me=b.data.meshes.new(n+'mesh');me.from_pydata([(i*x,q*y,h*z) for i in (-1,1) for q in (-1,1) for h in (-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.update();o=b.data.objects.new(n,me);s.collection.objects.link(o);o.parent=parent;o.location=loc;o.data.materials.append(mat(n+' pigment',color));mod=o.modifiers.new('quarter-round furniture edge','BEVEL');mod.width=.025;mod.segments=2;return o

for who in ['NightStripeFather','PolkaNeighbor','StripeNeighborKid','OldStarNeighbor']:append(who,w/'donors/Neighbors.blend',who)
from mathutils import Matrix,Quaternion
ob=s.objects
def emp(n,par=None):x=b.data.objects.new(n,None);s.collection.objects.link(x);x.parent=par;return x
def uv(n,loc,sz,co,par=None):
 b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14);x=b.context.object;x.name=n;x.parent=par;x.location=loc;x.scale=sz;x.data.materials.append(mat('p '+co,co))
 for f in x.data.polygons:f.use_smooth=True
 return x
def ring(n,par,pts,col,seg=36):
 vs=[(rr*math.cos(i*2*math.pi/seg),rr*math.sin(i*2*math.pi/seg),yy) for rr,yy in pts for i in range(seg)];fs=[(k*seg+i,k*seg+(i+1)%seg,(k+1)*seg+(i+1)%seg,(k+1)*seg+i) for k in range(len(pts)-1) for i in range(seg)];me=b.data.meshes.new(n+' lathe');me.from_pydata(vs,[],fs);me.update();x=b.data.objects.new(n,me);s.collection.objects.link(x);x.parent=par;x.data.materials.append(mat('p '+col,col))
 for f in x.data.polygons:f.use_smooth=True
 return x
Bell=emp('Dad left gold handbell');ring('bell flared brass',Bell,[(.102,.03),(.15,.02),(.21,-.18),(.32,-.37),(.39,-.43),(.397,-.49),(.35,-.52),(.29,-.45),(.18,-.20),(.06,-.065)],'f3bd32');bx('handbell wood handle',(0,0,.28),(.19,.18,.57),'815826',Bell);uv('bell clapper',(0,0,-.439),(.084,.084,.105),'c8881f',Bell)
T=emp('Dad source sick thermometer');bar=bx('glass thermometer',(-.27,0,0),(.71,.07,.106),'fff8db',T);uv('thermometer red bulb',(-.64,0,0),(.10,.067,.069),'ec4f3c',T)
for i in range(5):bx('thermometer fine tick',(-.13-.08*i,-.038,.016),(.012,.014,.046),'6d6a50',T)
Cap=emp('Dad ice relief band');ring('soft ice bottle on Dad',Cap,[(.57,0),(.66,.13),(.58,.27),(.40,.44),(.21,.55),(.16,.555)],'7098bf');ring('ice bottle cork',Cap,[(.14,.55),(.16,.56),(.16,.625),(.132,.636),(.0,.636)],'bdd7e1')
shoe=emp('Mom holds familiar slipper',ob['Mom Left Arm']);shoe.location=(-.43,-.18,-1.49);uv('cream felt sole',(.0,0,.06),(.49,.55,.14),'fbebce',shoe);uv('pink felt upper',(0,-.08,.23),(.44,.39,.19),'df829c',shoe)
# Convert transient original text into actual two original editable sign states, not generic overlay.
sign=ob['Dad sign hand anchor'];txt=ob['sign message'];txt.data.body='HO!';txt.data.size=.83;txt.rotation_euler.x=math.pi/2
second=txt.copy();second.data=txt.data.copy();s.collection.objects.link(second);second.name='sign audience reply';second.data.body='BÌNH LUẬN';second.data.size=.47;second.location=txt.location+Vector((0,-.022,.37));second.data.materials[0]=mat('reply indigo','264677')
# Six final source samples change to an unrelated dust tag. Create independent editable stylized outdoors shot on the exact boundary, never copy stock footage or music.
dust=emp('Original animated dusty tag');dust.location=(79,0,0);bx('dusty ground',(79,0,-.15),(34,39,.3),'a9856d');bx('dusty sky',(79,9,5.1),(32,.6,14),'c5ab93')
import random
rng=random.Random(215);plumes=[]
for i in range(27):
 x=uv('rising dust curl',(0,0,0),(1,1,1),['bc9e82','d1b9a0','99836e','d9c3ad'][i%4],dust);plumes.append((x,Vector((rng.uniform(-1.9,1.9),rng.uniform(.1,1.6),rng.uniform(.1,1.0))),Vector((rng.uniform(-3,3),rng.uniform(-1,1),rng.uniform(3,6))),rng.uniform(.38,1.22)))
C=b.data.objects.new('S06 real camera',b.data.cameras.new('Vertical comedy optics'));s.collection.objects.link(C);s.camera=C;C.rotation_mode='QUATERNION';C.data.sensor_fit='VERTICAL';C.data.sensor_height=32;C.data.clip_start=.045;C.data.clip_end=160
def cam(f,p,a,l):key(C,'location',f,p);key(C,'rotation_quaternion',f,(Vector(a)-Vector(p)).to_track_quat('-Z','Y'));key(C.data,'lens',f,l)
def vertices(name,d):
 x=ob[name].evaluated_get(d);m=x.to_mesh()
 try:return [x.matrix_world@v.co for v in m.vertices]
 finally:x.to_mesh_clear()
def palm(name,d):
 ps=vertices(name,d);zz=min(p.z for p in ps);zm=max(p.z for p in ps);low=[p for p in ps if p.z<zz+.27*(zm-zz)];mid=sum(low,Vector())/len(low);return min(low,key=lambda q:(q-mid).length*.7+.33*q.y)
def hide(obj,f,t):obj.hide_render=t;obj.keyframe_insert('hide_render',frame=f)
def anchor(ob,f,pos):key(ob,'location',f,pos)
extras=['NightStripeFather','PolkaNeighbor','StripeNeighborKid','OldStarNeighbor'];index={}
for n in range(1041,1207):
 f=n-1040;s.frame_set(f);wob=math.sin((n-1041)*.57);late=n>=1147;show=n>=1117;fade=n>=1201
 d=b.context.evaluated_depsgraph_get();pose('Dad',f,(31,2.10,1.19),0,{'Left Leg':(-85,0,0),'Right Leg':(-85,0,0),'Left Arm':(-92+15*wob,-8,12),'Right Arm':(-93 if show else -47,16,-8),'Head':(3+5*wob,0,-5+2*wob),'Torso':(3,0,0)})
 b.context.view_layer.update();body=root('Dad');legs=[p for nm in ['Left Leg | sculpt','Right Leg | sculpt'] for p in vertices(nm,d)];zz=min(p.z for p in legs);bodyloc=body.location.copy();bodyloc.z+=1.88-zz;anchor(body,f,bodyloc);b.context.view_layer.update()
 da=ob['R6 | Head'].evaluated_get(d);hvs=vertices('R6 | Head',d);head=Vector([sum(v[i] for v in hvs)/len(hvs) for i in range(3)]);ccap=Vector((head.x,head.y+.07,max(p.z for p in hvs)-.045));anchor(Cap,f,ccap);rot(Cap,f,(5,10,-3))
 anchor(T,f,(head.x-.07,min(p.y for p in hvs)-.04,head.z-.25));rot(T,f,(-3,7,0));l= palm('Left Arm | sculpt',d);r=palm('Right Arm | sculpt',d);anchor(Bell,f,l+Vector((0,-.06,-.2)));rot(Bell,f,(8+11*wob,4*wob,2))
 anchor(sign,f,r-Vector((.0,.06,.17)) if show else (69,-28,3));rot(sign,f,(1,-8 if n<1147 else -5,0))
 key(txt,'location',f,(0,-.18,3.14 if not late else 2.94));hide(second,f,not late)
 for i,(a,xx,yy) in enumerate(zip(extras,[28.37,30.20,32.17,33.72],[9.03,9.42,8.99,9.55])):
  # Distinct four neighbor roots enact the pajama callback, only visible from original reveal frame.
  shake=math.sin(n*.90+i*1.9);sc=root(a).scale.z;pos=(xx+.034*shake,yy,.168+3*sc) if n>=1079 else (63+i*4,18,3*sc);pose(a,f,pos,4*(-1)**i,{'Head':(6,0,4*shake),'Left Arm':(-62-7*shake,-12,18),'Right Arm':(-53+6*shake,12,-19)})
 for a,xx in [('Redhead',29.08),('Mom',33.32)]:
  sh=.5+.5*math.sin((n-1147)*.17);sc=root(a).scale.z;pos=(xx,-3.53,3*sc+.022) if late else (74+xx-30,20,3*sc);pose(a,f,pos,(-12 if a=='Mom' else 6),{'Head':(3+5*sh,0,(-20*sh if a=='Mom' else -11+12*sh)),'Left Arm':(-66-7*sh if a=='Mom' else -38,-14,8),'Right Arm':(-67 if a=='Mom' else -71+20*sh,15,-16)})
 for o,src,vel,sz in plumes:
  tt=max(0,(n-1200)/14);anchor(o,f,src+vel*tt);key(o,'scale',f,(sz*(1+tt),sz*(1+.64*tt),sz*(1+1.15*tt)))
 if n<1117:
  u=(n-1041)/75;cam(f,(31.05,-7.68-5.12*u**1.55,5.20+.25*u),(31,1.63,4.71-.63*u),35-.8*u)
 elif not late:cam(f,(30.49,-11.8-.009*(n-1117),5.22),(30.7,1.13,5.11),34)
 elif not fade:cam(f,(30.62,-16.2+.002*(n-1147),4.63),(31.15,-.39,4.26),25.8)
 else:cam(f,(79.04,-7.32+.07*(n-1201),1.21),(79.10,1,1.44),30)
s.frame_start=1;s.frame_end=166;s.frame_set(1);s.name='S06 • The cough sign';s['review']='Native candidate; no render or visual approval.';b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(w/'native.blend'),compress=True);(w/'members.json').write_text(json.dumps(actors,indent=2));print('166 genuine source clock poses, data-only.')
