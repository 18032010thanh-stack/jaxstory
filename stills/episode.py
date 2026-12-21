import os,sys,math,random,json
from pathlib import Path
import bpy
from math import sin,cos,radians as rad,pi
from mathutils import Vector as V, Euler,Matrix
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path('input').resolve()))
import rbx_import as rig
DRAFT=False
def col(c):
 if not isinstance(c,str):return c
 return (*rig.lin([i/255 for i in bytes.fromhex(c)]),1)
def mat(c,glow=0,rough=.51,metal=0):
 if not isinstance(c,str):return c
 key=str((c,glow,rough,metal))
 m=bpy.data.materials.get(key)
 if m:return m
 m=bpy.data.materials.new(key);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF')
 for name,v in [('Base Color',col(c)),('Roughness',rough),('Metallic',metal),('Emission Color',col(c)),('Emission Strength',glow)]:b.inputs[name].default_value=v
 return m
def rot(r):return Euler([rad(a) for a in r])
def obj(name,data,p,r=(0,0,0),par=None):
 o=bpy.data.objects.new(name,data);S.collection.objects.link(o);o.parent=par;o.location=p;o.rotation_euler=rot(r);return o
def geo(name,vs,fs,c,p=(0,0,0),r=(0,0,0),par=None,smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 if smooth:
  for f in me.polygons:f.use_smooth=True
 me.materials.append(mat(c));return obj(name,me,p,r,par)
def box(p,sz,c,b=.027,r=(0,0,0),par=None):
 x,y,z=[i/2 for i in sz]
 o=geo('Shape',[(i*x,j*y,k*z) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c,p,r,par)
 if b:
  be=o.modifiers.new('soft','BEVEL');be.width=b;be.segments=3;be.harden_normals=True
  o.modifiers.new('weighted','WEIGHTED_NORMAL')
 return o
def ball(p,sz,c,par=None,r=(0,0,0)):
 import bmesh
 me=bpy.data.meshes.new('Bead');bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=1);bm.to_mesh(me);bm.free()
 for f in me.polygons:f.use_smooth=True
 o=obj('Bead',me,p,r,par);o.scale=sz;me.materials.append(mat(c));return o
def lamp(p,w,c,size,tar=(0,0,3),kind='AREA'):
 l=bpy.data.lights.new('Lamp',kind);l.energy=w;l.color=col(c)[:3]
 if kind=='AREA':l.shape='DISK';l.size=size
 else:l.shadow_soft_size=size
 o=obj('Lamp',l,p);o.rotation_euler=(V(tar)-V(p)).to_track_quat('-Z','Y').to_euler()
def setup(i):
 global S,marks,idx
 idx=i;marks={};random.seed(42)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=6 if DRAFT else 12
 S.cycles.use_denoising=False;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.sample_clamp_indirect=2
 S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=50 if DRAFT else 100
 S.render.image_settings.color_mode='RGB';S.render.image_settings.file_format='PNG'
 S.world=bpy.data.worlds.new('Sky');S.world.use_nodes=True;bg=S.world.node_tree.nodes['Background'];bg.inputs[0].default_value=col('cfddff');bg.inputs[1].default_value=.43
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
 lamp((-5,-5,9),1040,'fff1d8',4.6);lamp((4,-5,5),520,'c9e6ff',5)
 lamp((2,3,8),1480,'fff1c0',3.5);lamp((-5,2,6),620,'aedefe',3)
def camera(t,h,dist=11,dx=0,dz=0,roll=0,ap=1,focus=0):
 cam=bpy.data.cameras.new('Camera');o=obj('Camera',cam,V(t)+V((dx,-dist,dz)));S.camera=o
 d=V(t)-o.location
 o.rotation_euler=(d.to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(rad(roll),3,'Z')).to_euler()
 cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.lens=36*d.length/h
 cam.dof.use_dof=True;cam.dof.focus_distance=d.length+focus;cam.dof.aperture_fstop=ap
def actor(name,x,y,face,z=0,turn=0,nod=0,tilt=0,yaw=0,lean=0,bend=0,arms=(0,0),legs=(0,0),hot=0,scale=1):
 a=rig.import_avatar('input/actors/'+name,name)
 root=a['root'];root.location=(x,y,z);root.rotation_euler.z=rad(180+yaw);root.scale=(scale,)*3
 j=a['joints'];j['Torso'].rotation_euler=rot((-lean,-bend,0));j['Head'].rotation_euler=rot((-nod,-tilt,turn))
 for pair,part in [(arms,'Arm'),(legs,'Leg')]:
  for u,s,v in zip(['Right ','Left '],[-1,1],pair):
   f,l,t=(v+(0,))[:3] if isinstance(v,tuple) else (v,0,0)
   ob=j[u+part];ob.rotation_mode='YXZ';ob.rotation_euler=Euler((rad(f),rad(s*l),rad(s*t)),'YXZ')
 head=a['parts']['Head']
 for ob in head.children:ob.location.z+=.115 if name in ['jax','kai','red'] else .055
 m=head.data.materials[0];nodes=m.node_tree.nodes
 tex=next(n for n in nodes if n.type=='TEX_IMAGE')
 tex.image=bpy.data.images.load(str(Path('input/faces/JCS_'+face+'.png').resolve()),check_existing=True)
 if hot:
  mix=next(n for n in nodes if n.type=='MIX')
  mix.inputs[6].default_value=col('ff5832' if hot==1 else 'ff341f')
 if name=='jax' and face=='stung':
  for sign in [-1,1]:ball((sign*.172,.582,-.14),(.034,.035,.085),mat('79dbff',.4,.23),head)
 bpy.context.view_layer.update()
 pts={k:v.matrix_world@V(p) for k,v,p in [('head',head,(0,0,0)),('mouth',head,(0,.62,-.167)),('left',a['parts']['Right Arm'],(0,0,-.91)),('right',a['parts']['Left Arm'],(0,0,-.91))]}
 marks[name]=pts['head'];return pts
def phone(x,y,z,name,n,h=2.1,tilt=0,yaw=0,back=0):
 o=obj('Phone',None,(x,y,z),(-back,tilt,yaw));o.scale=(h/2,)*3
 box((0,0,0),(.99,.135,2.04),mat('292941',0,.28,.46),.065,par=o)
 box((0,-.065,0),(.96,.029,2.01),'080a14',.014,par=o)
 box((.5,0,.39),(.024,.066,.29),'768493',.01,par=o)
 m=bpy.data.materials.new('screen');m.use_nodes=True;tree=m.node_tree
 tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(Path('out/'+name+n+'.png').resolve()))
 e=tree.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=1.62
 tree.links.new(tex.outputs[0],e.inputs[0]);tree.links.new(e.outputs[0],tree.nodes['Material Output'].inputs[0])
 plane=geo('Display',[(-.45,-.082,-.945),(.45,-.082,-.945),(.45,-.082,.945),(-.45,-.082,.945)],[(0,1,2,3)],m,par=o)
 uv=plane.data.uv_layers.new()
 for loop,co in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):loop.uv=co
 marks['phone']=V((x,y,z))
def school():
 for i in range(-8,9):
  for k in range(-3,6):
   box((2*i,2*k,-.077),(1.995,1.995,.15),'f4d6a4' if (i+k)%2==0 else 'e9c894',.012)
 box((0,7,5),(32,.5,14),'ffd898')
 box((0,6.72,1.7),(30,.09,3.4),'74b4bc')
 box((0,6.58,3.45),(32,.16,.18),'f8ffff')
 box((0,6.45,5.24),(10,.36,5.06),'95502c',.06)
 box((0,6.23,5.24),(9.6,.16,4.66),'175856')
 box((0,6.05,2.97),(9.8,.5,.14),'e0a257')
 for x in [-8,-6,6,8]:
  box((x,5.8,3.53),(1.98,1.65,7.06),'2f658d')
  box((x,4.92,3.54),(1.87,.14,6.9),'53a9d8',.06)
  for z in [1,1.19,1.38,5.87,6.06,6.25]:box((x,4.82,z),(1.02,.058,.089),'1d5679')
  box((x-.55,4.77,3.5),(.19,.18,.67),'e3eff0')
 for x in [-4.25,3.05,3.61]:box((x,5.98,3.086),(.35,.11,.08),'ffffff')
 for x,y,z,w,t in [(-3,4,5.4,1.9,25),(-3,4,5.4,1.9,-25),(-2.45,4,4.76,1.4,0),(2.8,4,6,2.3,0),(2.8,4,5.61,2.3,0)]:
  box((x,6.125,z),(w,.02,.065),'b6d8cc',.002,(0,t,0))
 for x in [-5.6,5.6]:
  for y in [1.1,4.05]:
   box((x,y,2.28),(3,1.65,.23),'c98342',.07)
   for dx in [-1.18,1.18]:
    for dy in [-.58,.58]:box((x+dx,y+dy,1.09),(.14,.14,2.18),'424866')
   box((x,y+.8,2.73),(1.94,.2,1.03),'3882db',.1)
def cafe():
 box((0,-2,1.34),(20,3,2.5),'91482a')
 box((0,0,-.1),(35,35,.2),'b1502f')
 box((0,5.6,5),(25,.35,16),'f8cda1')
 for k in range(16):
  for j in range(-6,7):
   box((j*1.85+.92*(k%2),5.37,k*.72), (1.81,.19,.682),random.choice(['b64b34','a6442d','c85b39','b94329','ce704a']),.024)
 for x in [-6.3,6.3]:
  box((x,5,5),(4.2,.36,6.5),'fff8ce')
  for k in [-1,1]:
   for m in [-1,1]:
    box((x+k*.94,4.8,5+m*1.52),(1.74,.09,2.86),mat('86dafe',1.5))
 for z in [3.14,5.59,7.8]:
  box((0,4.7,z),(8,.94,.22),'713a2b')
  for j in range(-5,6):
   x=j*.672
   h=random.uniform(.52,1.2)
   box((x,4.61,z+.11+h/2),(.52,.44,h),random.choice(['489c9e','eea74d','2b5484','ffe7bd','d94536']),.098)
   box((x,4.61,z+.14+h),(.46,.38,.14),'313146')
   box((x,4.38,z+.1+h/2),(.376,.025,h*.38),'fff4cb')
 box((0,4.2,1.4),(24,1.07,2.8),'a8532b')
 for k in range(5):box((0,-.94-k*.81,2.56),(21,.8,.27),'c68045' if k%2 else 'da995a',.025)
 box((0,-2.47,2.2),(20,3,.54),'8a4227')
 for x in [-3.5,3.5]:
  for k in range(3):box((x+k*.26,-1.3,2.79),(.14,.17,.19),'ec473a',.07)
def snapshot(file):
 bpy.context.view_layer.update()
 coords={}
 for k,v in marks.items():
  co=world_to_camera_view(S,S.camera,v);coords[k]=(round(co.x*1080),round((1-co.y)*1920))
 Path('out/'+file+'.json').write_text(json.dumps(coords))
 S.render.filepath=str(Path('out/'+file+'.png').resolve())
 if os.getenv('GITHUB_ACTIONS')=='true':
  bpy.ops.render.render(write_still=True)
def portraits():
 for name in ('Jax','Mia','Red'):
  setup(0);S.render.resolution_x=480;S.render.resolution_y=720;S.render.resolution_percentage=100;S.cycles.samples=14
  S.world.node_tree.nodes['Background'].inputs[0].default_value=col('ffbd37')
  actor(name.lower(),0,0,'laugh' if name=='Mia' else 'smirk',tilt=5,arms=((62,28),(40,22)))
  camera((0,0,4.43),2.94,8,ap=4)
  snapshot(name+'-portrait')
def gum(p,r,tone='ff4899',squash=1):
 m=mat(tone,.09,.165)
 b=m.node_tree.nodes['Principled BSDF']
 b.inputs['Coat Weight'].default_value=.48
 b.inputs['Coat Roughness'].default_value=.134
 b.inputs['Sheen Weight'].default_value=.28
 o=ball(p,(r,r*.94,r*squash),m)
 mod=o.modifiers.new('Smooth','SUBSURF');mod.render_levels=2
 for u,v,a,h in [(-.45,.57,.174,.065),(-.68,.346,.057,.046),(.68,-.49,.126,.029)]:
  n=V((u,-math.sqrt(1-u*u-v*v),v))
  bead=ball(V(p)+V((u,n.y*.94,v*squash))*r*.996,(r*a,r*.027,r*h),mat('ffe8f3',.67,.18))
  bead.rotation_euler=(n.to_track_quat('-Y','Z').to_matrix()@Matrix.Rotation(-.31,3,'Y')).to_euler()
 return o
def v2(f):
 cfg=json.load(open('input/lenses.json'))[str(f)]
 S.render.resolution_y=960;cam=bpy.data.cameras.new('SubV2');o=obj(cfg['scene'],cam,(0,0,0))
 o.matrix_world=Matrix(cfg['m']);cam.sensor_fit='VERTICAL';cam.sensor_height=cfg['sensor'];cam.lens=cfg['lens'];S.camera=o
 cam.dof.use_dof=True;cam.dof.aperture_fstop=2.1;cam.dof.focus_distance=9.17
 return o
def monitor(name,x,y,z,w,h):
 m=bpy.data.materials.new('screen');m.use_nodes=True;tree=m.node_tree
 tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(Path('out/'+name+'.png').resolve()))
 e=tree.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=1.48
 tree.links.new(tex.outputs[0],e.inputs[0]);tree.links.new(e.outputs[0],tree.nodes['Material Output'].inputs[0])
 plane=geo('Display',[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],[(0,1,2,3)],m)
 uv=plane.data.uv_layers.new()
 for loop,co in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):loop.uv=co
def gumset():
 cafe()
 for j in range(11):
  p=(random.uniform(-2.3,2.4),random.uniform(-3.04,-2.07),2.84)
  ball(p,(.145,)*3,mat(random.choice(['ff3999','ff8bc9','35d8ec','ffdb40']),.05,.16))
 for x in [-2.35,1.67]:
  box((x,-2.58,2.78),(1.36,.65,.14),'e544a2',.04,(0,0,x*7))
  for k in [-1,1]:box((x+.48*k,-2.58+.06*x*k,2.86),(.11,.64,.035),'fff2c8',.01,(0,0,x*7))
def dual(f):
 setup(f);cam=v2(f)
 if f<642:
  gumset()
  if f==235:
   a=actor('jax',-1.82,0,'focused',turn=11,arms=((55,16),(69,0,-14)))
   b=actor('mia',1.81,.13,'sideeye',turn=-12,arms=((66,0,-13),(75,3)))
   gum(a['mouth']+V((.08,-.294,-.193)),.338)
   gum(b['mouth']+V((-.11,-.336,-.226)),.416,'ff7ac1')
  if f==544:
   a=actor('jax',-1.67,0,'alert',turn=7,nod=3,arms=((134,3),(113,0)))
   b=actor('mia',2.1,.12,'laugh',tilt=10,bend=6,arms=((85,2,-9),(109,12)))
   p=a['mouth']+V((0,0,-.10))
   for j in range(14):
    ang=j*2.4;r=.37+random.random()*.29
    dx=cos(ang)*r;dz=sin(ang)*r*.65-.11
    if dz>.12 and abs(dx)<.4:continue
    ball(p+V((dx,-.044+dx*dx*.73,dz)),(.143,.083,.22 if j%3 else .315),mat('ff64ae',.08,.26),r=(3,18*sin(ang),0))
   ball(p+V((0,-.045,-.055)),(.42,.107,.168),mat('ff75b3',.08,.25))
   for j in range(22):
    ang=j*2.4;r=random.uniform(.82,1.58)
    ball(p+V((cos(ang)*r,-.34,sin(ang)*r)),(.042,.038,.115),mat('ff52a6',.08,.24),r=(0,90-math.degrees(ang),0))
  if f in (626,637):
   a=actor('jax',-1.38,.1,'alert',turn=23,tilt=-9,nod=5,arms=((127,11),(78,0)))
   b=actor('mia',2.02,.16,'alert',turn=-22,tilt=9,arms=((121,1),(149,10)))
   if f==626:
    gum((.11,-3.31,3.31),1.06)
    ball((-.73,-1.83,3.89),(.132,.98,.18),mat('ff4da3',.15,.2),r=(21,0,22))
   else:
    cam.data.dof.use_dof=False
    gum((-.24,-5.29,3.46),3.40)
  x=-1.61 if f==544 else 1.56
  box((x,-3.839,2.942),(1.14,.265,.7),'141529',.069)
  box((x,-3.84,3.31),(.395,.23,.094),'22223a')
  box((x,-3.84,2.55),(.18,.13,.24),'111226')
  ball((x+.445,-3.983,3.146),(.043,.023,.043),mat('ff1139',3))
  for k in [-1,1]:box((x+.095*k,-3.84,2.33),(.055,.066,.52),'141528',.012,(0,-21*k,0))
  marks['preview']=V((x-.09,-3.985,2.944))
 else:
  box((0,3,5),(30,.2,12),'7697c9')
  for x in [-5,4]:
   box((x,2.7,5.2),(4,.21,3.6),'eefaff')
   for a in [-1,1]:
    for b in [-1,1]:box((x+.932*a,2.57,5.2+.838*b),(1.74,.11,1.57),mat('f8bc78' if b<0 else '99d6ff',1.2))
  for z in [3.2,5.75]:
   box((-.4,2,z),(4.8,1,.16),'633828')
   for j in range(11):
    h=random.uniform(.55,1.43);box((-2.48+j*.305,1.95,z+h/2+.1),(.288,.61,h),random.choice(['fb795e','48b5cd','6353af','ffd146','2f5696']))
  box((-.6,-1.69,1.17),(10.1,2.6,2.35),'93502f')
  box((-.8,-2,2.45),(10.9,3.51,.28),'bd7541')
  box((-.65,-1.357,3.996),(4.67,.193,2.734),'12162a',.09)
  monitor('completed' if f>=663 else 'upload',-.65,-1.462,3.996,4.48,2.512)
  box((-.65,-2.193,2.634),(4.719,1.824,.135),'c5c9d8')
  box((-.65,-2.148,2.71),(3.96,1.08,.045),'263046')
  for j in range(4):box((-.65,-1.79-j*.24,2.737),(3.83,.027,.016),'98a1b6')
  for j in range(14):box((-2.47+j*.274,-2.15,2.737),(.017,1,.016),'98a1b6')
  actor('jax',2.41 if f==655 else 2.09,-3.98,'focused' if f==655 else 'laugh',yaw=-148 if f==655 else -11,tilt=0 if f==655 else 9,arms=((30,0),(59,0,19)) if f==655 else ((37,0,-31),(148,9)))
  cam.data.dof.aperture_fstop=4.4
 snapshot('F'+str(f))

def stage(i):
 setup(i)
 if i in [3,4,5,6,7]:cafe()
 else:school()
 if i==1:
  actor('jax',-1.48,.15,'alert',turn=23,nod=14,tilt=-12,bend=-7,arms=((40,30),(76,0,-18)))
  actor('kai',1.58,.32,'laugh',yaw=-19,tilt=-7,arms=((84,2,26),(8,35)))
  actor('red',.08,2.72,'smirk',z=.19,arms=((140,15),(70,12)))
  phone(.01,-2.38,2.28,'Jax','0',2.68,-20,-8,9)
  camera((0,-.63,3.18),9.58,10,-.52,1.16,-5,1.9)
 elif i==2:
  actor('jax',-1.56,0,'stung',z=-1.47,turn=26,nod=-6,tilt=-8,arms=((2,10),(45,0,-6)),legs=(90,87))
  actor('mia',1.69,.35,'worried',yaw=-19,turn=-15,nod=8,lean=19,bend=-16,arms=((46,0,5),(31,11)))
  phone(.05,-1.41,2.48,'Jax','0',1.73,18,-8,12)
  camera((0,-.3,2.69),8.88,10,-1.3,1.6,3,1.5)
 elif i==3:
  actor('mia',1.04,0,'relieved',turn=-14,tilt=-5,arms=((81,0,-5),(12,14)))
  phone(-.43,-1.54,4.02,'Mia','10,000,000',2.71,-6,3,3)
  camera((.19,-.52,4.12),6.04,9,.35,.37,0,2.35)
 elif i==4:
  actor('jax',-.84,.05,'laugh',z=.34,bend=-4,tilt=-9,arms=((132,20),(174,0)))
  actor('mia',2.36,.43,'relieved',turn=-15,bend=-7,arms=((86,5,12),(8,0)))
  phone(.21,-1.89,3.84,'Jax','1',2.31,6,-3,4)
  camera((0,-.82,4.08),8.7,10,-.4,.99,-2,2)
 elif i==8:
  actor('jax',0,.61,'smirk',z=.14,nod=2,tilt=4,arms=((66,0,-48),(66,0,-48)))
  actor('kai',-2.18,-.02,'alert',z=-1.06,turn=32,nod=-12,tilt=-6,bend=20,arms=((106,23),(62,0)))
  actor('red',2.18,-.08,'alert',z=-1.16,turn=-29,nod=-12,tilt=7,bend=-22,arms=((54,0),(130,14)))
  phone(0,-1.26,2.67,'Jax','10,000,000',2.56,0,0,3)
  camera((0,-.28,3.59),8.97,10,0,.51,0,1.95)
 elif i==9:
  actor('jax',-1.87,2.4,'laugh',z=.14,bend=9,arms=((132,3),(69,4)))
  actor('mia',1.87,2.41,'laugh',z=.16,bend=-7,arms=((70,4),(132,3)))
  gum((-1.49,1.29,3.78),.737)
  gum((1.51,1.28,3.79),.746,'ff7ec3')
  actor('kai',-1.73,-2.24,'alert',yaw=-8,lean=10,nod=-32,tilt=8,z=.06,scale=.8,arms=((117,13),(15,4)),legs=(-57,59))
  actor('red',1.73,-2.24,'alert',yaw=7,lean=12,nod=-33,tilt=-9,z=.09,scale=.8,arms=((14,5),(114,18)),legs=(58,-62))
  camera((0,.1,3.57),11.62,12,0,3.25,-3,2.1)
 snapshot('EP01-%02d'%i)
if __name__=='__main__':
 if os.environ.get('GITHUB_ACTIONS')=='true':
  import subprocess
  portraits()
  subprocess.run(['/usr/bin/python3','stills/screens.py'],check=True)
  for f in (235,544,626,637):dual(f)
  subprocess.run(['/usr/bin/python3','stills/laptop.py'],check=True)
  for f in (655,691):dual(f)
  for i in (1,2,3,4,8,9):stage(i)
