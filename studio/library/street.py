"""Exterior locations for the creator's route from the gala to Jax's door."""
from library.creator import *
from library.party_room import room_set,board,balloon
from library.poses import play

@lru_cache(None)
def sign(text,bg,ink):
 key='street_'+text
 im=Image.new('RGB',(1024,235),'#'+bg)
 p=ImageDraw.Draw(im)
 size=159
 while p.textlength(text,font(size))>956:size-=3
 p.text((512,116),text,anchor='mm',font=font(size),fill='#'+ink)
 texture(key,im)
 return key

def walk(code,x,z,yaw,t,stride,turn=0,mood='cool'):
 step=sin(12*t)*stride
 m=T(x,3.05+.147*abs(step),z)@Y(yaw)@Z(1.8*step)
 arms=None
 if code=='c':
  arms={i:m@T(s*1.5,.58,0)@Y(-s*13)@X(-66)@T(0,-.58,0) for i,s in enumerate([-1,1])}
  award(m@T(0,-.11,1.64)@Z(3*step)@S(.78))
 actor(code,m,mood,turn=turn,nod=3*sin(10*t)+4*(1-stride),leg=32*step,
       arms=(17-29*step,17+29*step),sit=False,arm_pose=arms)

def premiere(t,u):
 box(T(0,-.18,0),40,.32,49,'252146')
 box(T(0,.006,3),10,.04,24,'c11e54')
 box(T(0,7,-4),34,18,.3,'21183b')
 for s in (-1,1):
  box(T(s*4.85,.036,3),.088,.027,24,GOLD)
  for j in range(6):
   x=s*(3.9+j*.96)
   box(T(x,6,-3.55),.64,14,.73,'49337b')
   box(T(x,6,-3.15),.061,14,.09,GOLD,'',1)
  for j in range(4):
   q=T(s*5.4,0,j*3.2-2.8)
   cyl(q@T(0,1,0),.135,2,.135,GOLD)
   cyl(q@T(0,.12,0),.69,.19,.69,GOLD)
   ball(q@T(0,2,0),.346,.35,.346,GOLD)
   if j<3:
    for k in range(8):
     r=k/8
     box(q@T(0,1.92-.6*sin(pi*r),3.2*r)@X(27*cos(pi*r)),.142,.162,.5,'fa3153')
 for j in range(2):
  q=T(0,9.89-2.25*j,-3.02)
  box(q,10.13,2.49,.32,GOLD)
  flat(q@T(0,0,.18),8.94,2.25,sign(['CREATOR AWARDS','100M SUBS'][j],'21183b','ffd951'))
 for i in range(15):
  for y in [6.29,11.26]:ball(T((i-7)*.71,y,-2.71),.197,.197,.197,'fff6c3')
 walk('n',-2.27,-2.6+3.67*u,8,t+.13,.97)
 walk('c',1.04,-1.5+4.04*u,5,t,1)
 camera((.09,5.01-.37*u,0),10.4-1.07*u,-7+12*u,5-5*u,-2+3*u)

def tree(x,z):
 cyl(T(x,2.1,z),.52,4.3,.52,'884738')
 for j in range(3):
  ball(T(x+1.02*(j-1),5.39+1.04*(j%2),z+.42*sin(3*j)),3.28,4,3.51,['33b986','90da61','4dc666'][j])
 cyl(T(x,.26,z),3.56,.45,3.56,'f2e1ca')
 cyl(T(x,.5,z),3.14,.13,3.14,'5cac5e')

def city(t):
 box(T(0,-.22,9.52),85,.45,8.71,'c9c3b8')
 for x in range(-39,40,3):
  box(T(x,.005,9.52),.036,.012,8.71,'a69c91')
  box(T(x,-.15,13.93),2.95,.37,.37,'faf6dd')
 box(T(0,-.48,22),85,.4,16,'455276')
 box(T(0,-.24,30.5),85,.43,5,'c7cad8')
 for x in range(-40,42,5):box(T(x,-.27,21),2.7,.03,.19,'ffd989')
 for j in range(8):box(T(-8,-.254,14.91+j*1.72),4,.033,.83,'fff6e4')
 for j in range(-5,6):
  h=12+4*(j%3)
  box(T(j*7.2,h*.5,34),7.15,h,5,['de8069','4b93aa','fcc776','ac92c9'][j%4])
  for i in range(3):
   for y in range(2,h-1,4):
    box(T(j*7.2+(i-1)*2,y,31.43),1.44,2.21,.19,'ffe1aa' if (j+i+y)%3==0 else '364468')
    box(T(j*7.2+(i-1)*2,y-1.14,31.39),1.66,.18,.27,'fcf6cf')
 for x in (-13,1,15,26):tree(x,29.53)
 car=T(-30+8.4*(t-9),-.28,17.4)
 box(car@T(0,1.1,0),6,1.38,2.83,'ef4c3d')
 box(car@T(-.26,2.06,0),3.54,1.18,2.68,'315877')
 box(car@T(-.26,2.71,0),3.72,.21,2.78,'ff643d')
 for s in [-1,1]:
  for x in [-1.86,1.86]:
   wheel=car@T(x,.678,s*1.4)@X(90)
   cyl(wheel,1.356,.39,1.356,'24233c');cyl(wheel, .69,.42,.69,'e3e7f9')
  box(car@T(2.99,1.29,s*.86),.1,.38,.69,'fff8b7')

def facade(angle):
 # West picture window and an inward opening front door at x=9.
 for x,width,height,y in [(-20,30,17,8),(0,10,.63,.31),(0,10,5.5,14.25),(5.5,1,17,8),(9,6,8,12.51),(24,24,17,8)]:
  box(T(x,y,5.01),width,height,.36,'ff9867')
 for x in (-5,5,6,12):box(T(x,5.76,5.25),.32,11.52,.36,'fff0c1')
 for y in (.69,11.51):box(T(0,y,5.36),10.6,.33,.68,'fff5db')
 for j in range(13):
  q=T((j-6)*.83,11.4,5.98)@X(18)
  col='dc395b' if j%2==0 else 'fff6d5'
  box(q,.834,.19,2.1,col);ball(q@T(0,-.05,1.02),.83,.62,.28,col)
 box(T(9,8.56,5.25),6.49,.41,.53,'fff3de')
 flat(T(9,9.71,5.28),5.64,1.32,sign("JAX'S HOUSE",'204776','fff4be'))
 door=T(11.95,4.2,5.06)@Y(-angle)@T(-2.95,0,0)
 box(door,5.9,8.42,.23,'126679')
 for s in [-1,1]:
  for y in [-1.98,1.98]:
   box(door@T(0,y,s*.132),5.27,3.56,.112,'29a5ae')
   box(door@T(0,y,s*.197),4.72,3.07,.04,'178da5')
  ball(door@T(-2.19,-.15,s*.28),.46,.46,.47,GOLD)
 for x in (-8.9,-15.1,-21.3):
  box(T(x,5.6,5.23),4.37,6.4,.24,'fff4d1')
  for j in range(2):
   box(T(x-.978+1.956*j,5.59,5.38),1.84,5.81,.08,'39799d')
  box(T(x,2.27,5.58),4.6,.57,1.02,'b54c46')
  for k in range(6):ball(T(x-1.77+.69*k,2.8,5.56),.85,.74,.78,'73bb54')
 box(T(9,.027,6.18),5.22,.041,1.67,'ffbd44')

def exterior(f,i,t,u):
 v=ease(u)
 if i==8:
  premiere(t,u)
  return render()
 city(t)
 if i<=11:
  room_set(t,front_open=True);board(t,98,target=100)
  play('cry_on_floor',t,T(0,.04,.71),loop=True)
  hat(T(-1.51,.57,2.09)@Z(103));popper(T(1.58,.39,2.01)@Z(-90))
  facade(91*ease((u-.38)/.58) if i==11 else 0)
  if i!=9:tree(-14.9,12.31);tree(15.4,12.33)
  if i==9:
   stop=ease((u-.62)/.36)
   x=-11.36+9.48*u-1.51*stop
   walk('n',x-4.71,10.58,88,t+.11,1-.91*stop)
   walk('c',x,9.24,82+17*stop,t,1-.94*stop,39*stop,'wow' if stop>.54 else 'cool')
   camera((x-.51,3.63,9.24),9.92-3.79*v,106-59*v,13-9*v,-2+4*v,lens=.85)
  elif i==10:
   walk('c',-3.39,9.24,153,t,.053,5,'sad')
   camera((-.35+.35*v,5.17-.39*v,3.74),9.77-4.74*v,-4+4*v,1)
  else:
   x=-2.9+11.88*ease(u*1.18)
   walk('c',x,9.26-3.74*ease((u-.53)/.47),95+85*ease((u-.37)/.4),t,1)
   walk('n',x-4.65+2.36*v,10.96-2.2*v,96+54*v,t+.12,1)
   camera((x+.79-.84*v,4.43,6.9),10.63-2.7*v,-13+25*v,8-4*v,-2+4*v)
 else:
  facade(91);box(T(9,-.118,-1.05),27,.21,12.2,'d5ae84','wood',2,False)
  for s in (-1,1):
   box(T(9+s*7.13,5,4.76),8.02,11,.12,'6551a5')
   for j in range(3):
    balloon(T(9+s*(4.1+.49*j),2.13+j*.99+.12*sin(t*4+j),3.7),['ff4560','37dafa',GOLD][j],1.46)
  walk('c',9+.82*v,5.64-6.47*u,176,t,1,9,'smile')
  walk('n',7.61,10.27-5.35*u,182,t+.12,.98)
  camera((9+.55*v,3.62,3.01-2.86*v),7.36-1.98*v,177+7*v,3,-2+4*v)
 return render()
