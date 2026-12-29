"""Continuous pose sampler for the 4 pilot segments. Run via Blender --python-exit-code 1."""
import sys
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'scripts'))
import stage as st
from stage import *
def init(back=True, rig='assets/cast/Dad-V4.blend'):
 global A,S,cam
 start(rig);A,S,cam=st.A,st.S,st.cam
 S.render.resolution_percentage=100;S.render.resolution_x=1280;S.render.resolution_y=720
 S.render.image_settings.file_format='PNG';S.render.image_settings.compression=14
 S.display.render_aa='5';S.display.shading.show_cavity=True
 S.display.shading.cavity_type='WORLD';S.display.shading.curvature_ridge_factor=1
 S.display.matcap_ssao_distance=.7
 pose(6)
 if back:
  S.world.color=(.235,.63,.99);yard()
  for s in [-1,1]:
   asset(None,'city-suburban/building-type-a',(s*7,22,5.2),(13,11,10.4))
   for j in range(8):
    oval(None,(s*(j*3.7),28,9.7+(j%3)),(9,3,3.7),'fffdfa')
   for j in range(8):
    oval(None,(s*(j*2.4),5.2,.53),(.54,.46,.45),'ff7868' if j%2 else Y)
  for j in range(3):part(None,(0,4-j*2,.022),(6.7,1.92,.052),'ece1ce')
def smooth(q):
 q=min(1,max(0,q));return q*q*(3-2*q)
def a(t,x,y):return smooth((t-x)/(y-x))
def bump(t,x,y,z):return a(t,x,y)-a(t,y,z)
def view(at_,eye,width):
 cam.location=eye;cam.data.ortho_scale=width;cam.rotation_euler=(V(at_)-V(eye)).to_track_quat('-Z','Y').to_euler()
def rot(n,x=0,y=0,z=0):
 p=A.pose.bones[n];r=p.bone.matrix_local.to_quaternion();p.rotation_mode='QUATERNION';p.rotation_quaternion=r.inverted()@Q((0,0,1),rad(z))@Q((0,1,0),rad(y))@Q((1,0,0),rad(x))@r
def face(i):A['Face']=i;A.update_tag()
def update():b.context.view_layer.update()
def shadow(x,y,w,d):return oval(None,(x,y,.062),(w,d,.026),'536d44')
def fruit():
 u=empty('Lunch')
 asset(u,'food/banana',(0,0,0),(.46,2.05,.66),'ffce09',rotz=90)
 oval(u,(.02,-.234,-.093),(.48,.04,.252),'1c68b7')
 text(u,(.02,-.267,-.089),'OK',.165,'ffffff')
 return u
def hero(x,y,z,size,role='Jax'):
 u=actor(role,(x,y,z),size,'wow','jax','jax/body.png',ch=None)
 h=b.data.objects['Face']
 eyes=sorted([o for o in h.children if o.name.startswith('Detail') and o.location.z>-.1],key=lambda o:o.location.x)
 pupils=[o for o in eyes if o.location.y<-.6]
 mouth=next(o for o in h.children if o.name.startswith('Detail') and o.location.z<-.15)
 brows=[rod(h,(s*.07,-.602,.208),(s*.31,-.54,.22),.051,'281c1b') for s in [-1,1]]
 def play(look=0,up=0,op=.3,blink=0,alarm=0):
  for s,o in zip([-1,1],pupils):o.location.x=.218*s+.07*look;o.location.z=.021+.07*up
  for o in eyes:o.scale.z=max(.053,1-blink)
  for s,o in zip([-1,1],brows):
   o.location.z=.201+.068*alarm
   o.rotation_euler.y=s*(1.56+.32*alarm)
  mouth.scale=(1.28-.32*op,1,max(.12,op))
 return u,b.data.objects[role+' Head'],b.data.objects[role+' Left Arm'],b.data.objects[role+' Right Arm'],play
def offer(legacy_set=True):
 init(legacy_set)
 A.location=(3.48,0,.08);A.rotation_euler.z=rad(-33)
 j,h,l,r,act=hero(-2.78,-1,3.06,1);j.rotation_euler.z=rad(36)
 f=fruit()
 if legacy_set:
  shadow(3.5,0,5.6,2.2);shadow(-2.78,-1,3.2,1.69)
  for i in range(2):
   part(None,(-7.5,2,.6+i*.32),(4.8,.19,.24),'c47a45')
 def draw(t):
  # Banana on the outstretched right arm, jerk back upon contact.
  wind=bump(t,.63,1,1.32)
  whack=bump(t,1,1.31,2.28)
  retract=a(t,1.19,1.67)
  peek=bump(t,3.1,3.75,5.32)
  shock=a(t,6.34,6.61)
  j.rotation_euler.z=rad(36-30*retract+19*shock)
  j.location.x=-2.78-.34*bump(t,1.17,1.4,2.02)
  h.rotation_euler=(rad(-21+45*retract-12*peek-48*shock),rad(10*peek+6*shock),rad(9+15*peek+13*shock))
  l.rotation_euler=(rad(-13-38*whack-48*shock),.15+whack*.66,0)
  r.rotation_euler=(rad(-113+24*retract-24*peek+76*a(t,5.48,6.3)),rad(-9+32*retract-18*peek),0)
  act(.66-.2*retract+.5*shock, .65-1.08*retract+.5*peek+1.48*shock, .15+whack*.75+shock*1.15, max(bump(t,1.12,1.21,1.34),bump(t,4.84,4.93,5.02)),shock+.45*whack)
  rot('Left Arm',-21-21*wind-13*whack,18-20*wind+34*whack,-24*whack)
  rot('Right Arm',-8-7*wind,-20)
  rot('Head',18-19*a(t,6.76,7.28),0,22-29*a(t,6.76,7.28))
  update()
  palm=r.matrix_world@V((.48,-.3,-1.46))
  f.location=palm+V((.22-.46*retract,-.19,.39+.11*peek))
  f.rotation_euler=(0,rad(-23+52*whack+32*peek),.18)
  q=a(t,5.54,6.18)
  if q:
   f.location=f.location.lerp(V((-.1,-2.28,.4)),q);f.rotation_euler.y=rad(180*q)
  if t<.82:view(f.location,(f.location.x,-21,7.1),4.25-.53*a(t,0,.8))
  elif t<3.15:view((.06,-1,4.14),(1,-26,6),10.85-.86*whack)
  elif t<5.5:view((-2.34,-1.76,4.48),(-2.6,-19,6.32),5.35-.79*peek)
  elif t<6.93:view((-2.78,-1,4.57),(1,-19,5.45),4.5-1.26*shock)
  elif t<8.82:view((3.47,-.05,7.67),(-10,-23,6.2),5.47-2.41*a(t,6.93,7.56))
  else:view((.25,0,5.4),(-2,-22,4.0),13.6+.52*a(t,8.82,10))
 return draw
tug=dave=wave=breakout=grief=None
def linkbar(pa,w,c,shape='box'):
 o=rod(pa,(0,0,0),(0,0,1),w,c,shape)
 def place(p,q):
  d=V(q)-V(p);o.location=(V(q)+V(p))*.5;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.scale.z=max(.001,d.length)
 return place
def mecharm(u,s,col):
 shoulder=V((s*1.69,0,4.64))
 elbow=oval(u,shoulder,(.87,)*3,ink);oval(u,shoulder,(.8,)*3,ink)
 hand=oval(u,shoulder,(.64,)*3,ink)
 links=[(linkbar(u,.52,steel),linkbar(u,.81,col),linkbar(u,.85,ink)) for j in range(2)]
 def move(target):
  end=u.matrix_world.inverted()@target
  mid=shoulder.lerp(end,.48)+V((s*.47,-.63,-.2))
  elbow.location=mid;hand.location=end
  for p,q,(inner,outer,cap) in zip([shoulder,mid],[mid,end],links):
   inner(p,q);outer(p.lerp(q,.13),p.lerp(q,.69));cap(p.lerp(q,.69),p.lerp(q,.79))
 return move
def tug():
 init()
 rigs=[]
 for s,side in [(-1,'Left'),(1,'Right')]:
  for j,(x,y) in enumerate([(8.86,1),(4.77,3.45)]):
   k=j*2+int(s>0);co=['c86332',wine,Y,'7ae3ff'][k]
   u=bot(k,(s*x,y,0),-s*48,custom_arms=True)
   if k==3:
    for o in u.children_recursive:o.hide_render=True
    part(u,(.32,0,5.33),(.62,.48,1.25),'f25b99',.2)
    part(u,(.1,0,4.94),(1.03,.48,.55),'f25b99',.2)
    part(u,(.32,0,5.88),(.68,.55,.29),'fff3d9')
   ring=empty('Lock')
   for z in range(12):
    r=.66 if j else .62
    rod(ring,(r*cos(z*pi/6),r*sin(z*pi/6),0),(r*cos((z+1)*pi/6),r*sin((z+1)*pi/6),0),.224,co if z%3 else ink,'box')
   arms=[mecharm(u,d,co) for d in [-1,1]]
   dirt=[oval(None,(0,0,0),(.32,.34,.35),'ad6b45') for q in range(9)]
   rigs.append((s,side,j,x,y,u,ring,arms,dirt,shadow(s*x,y,4,1.94)))
 shade=shadow(0,0,3.8,1.9)
 def draw(t):
  step=a(t,.52,1.37);second=a(t,1.45,2.35)
  strain=bump(t,2.1,2.94,3.5);wind=bump(t,2.97,3.42,3.74);punch=a(t,3.42,3.73)
  A.location=(.17*sin(t*4.3)-1.13*punch,-1.03*(step+second),.085+.145*sin(step*pi)**2+.145*sin(second*pi)**2+.06*strain)
  shade.location.y=A.location.y
  rot('Torso',strain*18,wind*9-punch*18,-14*wind+13*punch)
  rot('Head',4-strain*11,0,-18*punch)
  for s,side in [(-1,'Left'),(1,'Right')]:
   rot(side+' Arm',-4-22*punch if s<0 else -3,-s*(52+5*strain+(34*punch-43*wind if s<0 else -13*punch)),0)
   walk=(step-second)*s
   lift=sin((step if s<0 else second)*pi)**2
   leg=A.pose.bones[side+" Leg"];leg.location=leg.bone.matrix_local.to_quaternion().inverted()@V((0,0,.27*lift))
   rot(side+' Leg',19*walk-18*strain,-s*(6+19*strain),0)
  update()
  for s,side,j,x,y,u,ring,arms,dirt,shad in rigs:
   sidehit=punch if s<0 and not j else 0
   u.location=(s*x+sidehit*1.68,y-1.46*step-1.23*second,.45*sidehit)
   u.rotation_euler.y=rad(s*(4*step+8*strain+21*sidehit))
   shad.location.y=u.location.y
   update()
   bn=side+(' Leg' if j else ' Arm')
   p=at(bn,(s*(.544 if j else 1.49),0,.86 if j else 2.31))
   axis=(p-at(bn,(s*(.544 if j else 1.49),0,1.3 if j else 2.83))).normalized()
   engage=a(t,.05+j*.09,.43+j*.09)
   p+=V((s*(1-engage)*1.65,.2+sidehit*1.57,0))
   ring.location=p;ring.rotation_euler=axis.to_track_quat('Z','Y').to_euler();ring.scale=(.01+.99*engage,)*3
   for z,fn in zip([-1,1],arms):fn(p+V((0,.34,z*.31)))
   for z,o in enumerate(dirt):
    life=((t-.5)*1.4+z*.137)%1
    o.scale=(sin(life*pi)*a(t,.5,.8),)*3;o.location=(s*x+sin(z*4)*1.18,u.location.y+life*3,.16+sin(life*pi)*(.65+.3*cos(z)))
  view((-.55*wind-4.7*punch,-1,3.89-.44*strain),(-1,-29,14),24.3-2.6*a(t,.6,2.4)-12.8*punch)
 return draw
def dave():
 init();hidden();bot(0,(0,0,0),hole=True)
 u=actor('Dave',(0,5.26,2.73),.78,'normal','ben','lead_m.png',ch='b7bacc')
 arm=b.data.objects['Dave Right Arm'];head=b.data.objects['Dave Head']
 bits=[part(None,(0,0,0),(.535,.53,.33),'d76d2d') for i in range(12)]
 def draw(t):
  age=t-4.25
  for k,o in enumerate(bits):
   o.location=((k%3-1)*.67+age*(k%3-1)*4,-.6-age*6,3.21+(k//3)*.43+age*(4+sin(k)*3)-13*age*age);o.rotation_euler.y=age*(k-5)*2
  arm.rotation_euler.y=rad(-15-a(age,.29,.67)*(131+22*sin(age*14)))
  head.rotation_euler.x=rad(13*bump(t,6.48,6.65,6.97))
  view((0,0,3.91),(0,-19,3.91),6.64-2.54*a(age,0,.49))
 return draw
def wave():
 init();hidden();j,h,l,r,play=hero(0,0,3,1)
 def draw(t):
  r.rotation_euler.y=rad(-16-a(t,5.52,5.85)*(122+16*sin(16*t)));h.rotation_euler.y=rad(-9)
  play(.71,.23,.33+.58*abs(sin(13*t)),bump(t,5.61,5.68,5.75),.55)
  view((.63,0,4.16),(0,-14,4.4),6.02)
 return draw
def breakout():
 init(False)
 S.world.color=(.245,.574,.99)
 for j in range(12):asset(None,'city-commercial/building-i',((j-5.5)*4.34,9,-1.5-j%3),(4,4,11))
 for j in range(5):oval(None,((j-2)*6,23,9+sin(j)),(5.2,4,1.4),'e5f9ff')
 bot1=bot(1,(0,2.25,3.81),custom_arms=True)
 data=[]
 for s,l in [(-1,'Left'),(1,'Right')]:
  o=b.data.objects[l+' Arm | sculpt']
  o.shape_key_add(name='Base');key=o.shape_key_add(name='Flex')
  for v in key.data:
   f=1+.33*math.exp(-((v.co.z-3.85)/.68)**2)
   v.co.x=(v.co.x-s*1.49)*f+s*1.49;v.co.y*=f
  data.append((s,l,key,mecharm(bot1,s,wine),linkbar(None,.625,wine),linkbar(None,.622,wine),part(None,(0,0,0),(.49,.75,.9),steel),part(None,(0,0,0),(.19,.08,.48),Y)))
 sparks=[linkbar(None,.056,Y) for i in range(19)]
 def draw(t):
  flex=a(t,.5,1.45);burst=a(t,1.47,1.78);fly=a(t,1.72,2.53);shake=sin(t*59)*bump(t,.7,1.38,1.7)
  bot1.location=(fly*16,2.28+5*fly,3.81+8*fly);bot1.rotation_euler.y=fly*5
  A.location.z=-.34*flex+.32*burst-.63*fly
  rot('Head',-9+24*flex-20*burst,0,26*a(t,2.3,2.83))
  for s,l,*_ in data:rot(l+' Arm',-4,-s*(20+7*flex+24*burst-34*fly))
  update()
  for s,l,key,arm,link1,link2,lock,light in data:
   key.value=flex-.83*fly
   x=3.65+.52*flex+1.33*burst+.073*shake
   a0=V((s*x,0,5.31-.15*flex))
   m=V((s*(x-.38),-1.68,5.31+.83*burst*s))
   p=V((s*(.12+5.25*burst),-1.91,m.z+.07*shake*s))
   drift=V((16*fly,5*fly,8*fly))
   a0+=drift;m+=drift;p+=drift
   link1(a0,m);link2(m,p);lock.location=p;light.location=p+V((0,-.404,0))
   arm(a0)
  for j,fn in enumerate(sparks):
   u=V((cos(2.4*j),0,sin(2.4*j)))
   v=V((0,-2.39,5.3))+u*(.2+(3+j%4)*burst)
   if burst==0 or burst>=1:v.z=-23
   fn(v,v+u*(.42+.3*(j%2)))
  if t<.99:view((0,0,6.31),(2,-23,9),14.74-2.45*flex)
  elif t<1.55:view((.05+shake*.04,0,5.36),(2,-24,6),9.84-1.21*flex)
  else:view((.15*shake,0,6.6),(1,-25,8),16.4-1.5*a(t,2.71,4))
 return draw
def grief(legacy_set=True):
 init(False)
 if legacy_set:
  base_room()
  for x in [-4,4]:
   for y in [1,4]:part(None,(x,y,.013),(.08,2.5,.034),glow)
 j=actor('Jax',(-.23,-3.5,5),.86,'down','jax','jax/body.png',ch=None)
 j.rotation_euler=M(((0,0,-1),(1,0,0),(0,-1,0))).to_euler()
 for side in ('Right','Left'):b.data.objects['Jax '+side+' Arm'].rotation_euler.x=rad(9)
 cords=[linkbar(None,.033,'fff59b','cyl') for i in range(24)]
 shade=oval(None,(0,-5,.047),(4.85,2.08,.03),'6b3233') if legacy_set else None
 u=fruit();u.location=(3.68,-4.12,.36);u.rotation_euler.z=-.45
 hands=[]
 for s,l in [(-1,'Left'),(1,'Right')]:
  o=b.data.objects[l+' Hand | sculpt'];o.shape_key_add(name='rest');key=o.shape_key_add(name='curl')
  for v in key.data:
   f=smooth((1.86-v.co.z)/.53);v.co.x-=s*.175*f;v.co.z+=.095*f
  hands.append(key)
 def draw(t):
  roar=bump(t,.1,.58,1.45);kneel=a(t,1.95,4.86);drop=a(t,1.61,4.79)
  ease=a(t,4.84,5.82);listen=a(t,5.68,7.25)
  face(6 if t<.42 else 7 if t<1.19 else 8)
  angle=43*kneel+57*listen
  A.location=(.13*listen,-.98*kneel-1.42*listen,-2.22*kneel-.17*listen+.026*sin(t*4))
  rot('Torso',angle)
  rot('Head',7-38*roar-17*drop,4*drop,0)
  if listen:
   p=A.pose.bones['Head'];r=p.bone.matrix_local.to_quaternion()
   p.rotation_quaternion=r.inverted()@Q((1,0,0),rad(-angle))@Q((0,1,0),rad(-77*listen))@Q((1,0,0),rad(33*(1-listen)))@r
  for s,l in [(-1,'Left'),(1,'Right')]:
   rot(l+' Leg',87*kneel-angle)
   p=A.pose.bones[l+' Arm'];r=p.bone.matrix_local.to_quaternion()
   p.rotation_quaternion=r.inverted()@Q((1,0,0),rad(-angle))@Q((0,1,0),rad(-s*(2+48*ease+21*listen)))@Q((1,0,0),rad(-84+45*drop+27*ease))@r
   p=A.pose.bones[l+' Hand'];p.rotation_mode='QUATERNION'
   p.rotation_quaternion=Q((1,0,0),rad(-32*drop+21*ease))@Q((0,1,0),rad(-90*s))
  for k in hands:k.value=1-a(t,1,2.3)
  update()
  if listen:
   A.location+=(V((-.25,-4.91,1.91))-at('Head',(0,0,5.43)))*listen
   update()
  palm=at('Right Hand',(1.49,0,1.815))
  j.location=(-.23,palm.y-.11,palm.z+.891)
  settle=a(t,4.15,4.98)
  j.location=j.location.lerp(V((-.23,-4.98,.56)),settle)
  if legacy_set:shade.scale.y=.43+drop*.56
  for k in range(12):
   s=(-1,1)[k//6];side='Left' if s==-1 else 'Right'
   p=at(side+' Arm',(1.49*s,0,2.4+(k%6)*.38)) if k%6<5 else at('Head',(.42*s,0,5.7))
   d=a(t,.29+.054*(k%6),.96+.063*(k%6))
   end=p+V((s*(1.5+k%6*.29),.3,8.6))
   if d>=1:p.z=end.z=30
   cords[k*2](p,p.lerp(end,.38*(1-d))+V((d*s*.56,0,d*6)))
   cords[k*2+1](p.lerp(end,.38+.55*d),end)
  if t<1.25:view((0,0,7.22),(-4,-18,12),12.9-2.76*roar)
  elif t<2.33:view((0,-1.2,7.44-.94*drop),(-4,-19,12),5.41+.86*drop)
  elif t<5.68:view((0,-2.55,5.21-3.29*drop),(-6,-20,10.4),13.86-.75*kneel)
  else:view((-.29,-4.72,2.74-1.11*listen),(-1,-18,4.56),9.1-3.2*a(t,6.6,9))
  if t in (4.5,5,7.5):print('TEST',t,palm,j.location,at('Head',(0,0,5.43)))
 return draw
