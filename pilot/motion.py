"""Continuous pose sampler for the 4 pilot segments. Run via Blender --python-exit-code 1."""
import sys
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'scripts'))
import stage as st
from stage import *
def init(back=True):
 global A,S,cam
 start();A,S,cam=st.A,st.S,st.cam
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
def offer():
 init()
 A.location=(3.48,0,.08);A.rotation_euler.z=rad(-33);shadow(3.5,0,5.6,2.2)
 j,h,l,r,act=hero(-2.78,-1,3.06,1);j.rotation_euler.z=rad(36);shadow(-2.78,-1,3.2,1.69)
 f=fruit()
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
