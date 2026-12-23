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
 for j in range(6):
  m=T(-37,0,j*6-4)
  box(m@T(0,7,0),6.2,14+2*(j%3),5.99,['75afbe','db887b','bc9bca'][j%3])
  for h in [2,6,10]:
   for dz in [-1.34,1.34]:
    box(m@T(3.13,h,dz),.2,2.42,1.68,'465275')
    box(m@T(3.19,h-1.27,dz),.29,.17,1.97,'fff2d2')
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
 # Warm stucco, limestone quoins, a glazed fanlight and double doors.
 for x,width,height,y in [(-20,30,19,9),(0,10,.68,.34),(0,10,7,15),(5.5,1,19,9),(10.5,9,10,13.5),(25,20,19,9)]:
  box(T(x,y,5.01),width,height,.36,'ffce96')
 for y in [11.9,12.32,17.81]:
  box(T(0,y,5.33),57,.25,.43,'fff1d4')
 for x in [-17,-9,0,10.5,20]:
  for y in [14.93]:
   box(T(x,y,5.25),5.39,4.65,.22,'fffae7')
   for j in (-1,1):
    for k in (-1,1):box(T(x+1.19*j,y+1*k,5.41),2.26,1.86,.13,'417293')
   box(T(x,12.65,5.6),5.66,.29,.87,'fffadc')
   for j in range(10):
    ball(T(x-2.25+.49*j,13.03,5.71),.76,.61,.61,'358453')
    ball(T(x-2.25+.49*j,13.31,5.82),.26,.29,.28,['ff637b','ffd636'][j%2])
 for x in (-5,5,6,15):box(T(x,5.76,5.25),.32,11.52,.36,'fff9e4')
 for y in (.69,11.51):box(T(0,y,5.36),10.6,.33,.68,'fff5db')
 for j in range(13):
  q=T((j-6)*.83,11.4,5.98)@X(18)
  col='dc395b' if j%2==0 else 'fff6d5'
  box(q,.834,.19,2.1,col);ball(q@T(0,-.05,1.02),.83,.62,.28,col)
 box(T(10.5,8.56,5.25),9.49,.32,.53,'fff3de')
 box(T(10.5,9.57,5.57),9.77,1.92,.78,'fcf3db')
 flat(T(10.5,9.57,5.98),8.62,1.63,sign("JAX'S HOUSE",'234568','ffedb8'))
 for s in (-1,1):
  trim=T(10.5+s*4.98,0,5.66)
  box(trim@T(0,4.24,0),.92,8.55,.95,'fff2ce')
  for h in [.42,1.01,8.12,8.45]:
   box(trim@T(0,h,0),1.17,.26,1.16,'fff9ee')
  lamp=trim@T(0,5.72,.79)
  box(lamp,.57,1.07,.51,'fff39a','',1)
  for k in [-1,1]:
   box(lamp@T(0,.54*k,0),.82,.14,.75,'263755')
   box(lamp@T(.26*k,0,.24),.051,1.15,.07,'263755')
  door=T(10.5+s*4.48,4.2,5.06)@Y(-s*angle)@T(-s*2.232,0,0)
  box(door,4.46,8.42,.23,'98213b')
  for side in [-1,1]:
   for y in [-2.01,1.99]:
    box(door@T(0,y,side*.13),3.91,3.49,.112,'ff7756')
    box(door@T(0,y,side*.2),3.62,3.18,.04,'cc2441' if y<0 else '395373')
    if y>0:
     box(door@T(0,y,side*.24),.14,3.21,.05,'ffe4ad')
     box(door@T(0,y,side*.24),3.64,.14,.05,'ffe4ad')
   box(door@T(-s*1.71,-.22,side*.231),.32,1.02,.081,GOLD)
   ball(door@T(-s*1.71,-.15,side*.37),.45,.45,.47,GOLD)
  for j in range(3):
   balloon(T(10.5+s*(5.54+.36*j),2.96+.81*j,6.12),['ff3652','2bdcaf',GOLD][j],1.18)
  box(T(10.5+5.66*s,.68,6.03),1.81,1.3,1.54,'db6448')
  for j in range(4):ball(T(10.5+s*5.66+.43*(j-1.5),1.49,6.05),.88,1.32,.94,'52a44b')
 for x in (-8.9,-15.1,-21.3):
  box(T(x,5.6,5.23),4.37,6.4,.24,'fff4d1')
  for j in range(2):
   box(T(x-.978+1.956*j,5.59,5.38),1.84,5.81,.08,'39799d')
   box(T(x-.978+1.956*j,5.59,5.45),1.84,.15,.09,'fff4d1')
  box(T(x,2.27,5.58),4.6,.57,1.02,'b54c46')
  for k in range(6):ball(T(x-1.77+.69*k,2.8,5.56),.85,.74,.78,'73bb54')
 box(T(10.5,.027,6.18),8.99,.041,1.87,'206a81')
 for j in range(2):box(T(10.5,.054,5.47+j*1.41),8.92,.014,.09,'fff4cb')

def foyer(t):
  box(T(7,-.12,-4.58),34,.22,19.5,'d5ae84','wood',2,False)
  for s in [-1,1]:
   box(T(10.5+s*9.58,9,4.74),10.17,19,.19,'7354a5')
   box(T(10.5+s*9.58,1.25,4.59),10.17,2.5,.23,'265b82')
   box(T(10.5+s*9.58,2.48,4.39),10.17,.15,.16,'a7eaff')
   for j in range(3):balloon(T(10.5+s*(5.41+.53*j),1.46+j*1.29+.16*sin(5*t+j),3.32),['ff486b','34dbfe',GOLD][j],1.55)
  box(T(10.5,13.17,4.75),9.15,9.38,.15,'7354a5')
  box(T(10.5,8.56,4.63),10.14,.38,.23,'ffefd8')
  for x in [5.94,15.06]:box(T(x,4.31,4.58),.39,8.54,.44,'ffefd8')
  box(T(10.5,.025,1.46),7.58,.04,7.04,'e24857')
  for x in (6.94,14.06):box(T(x,.053,1.46),.14,.03,7.04,'ffd890')

def through_door(f):
 # The cast shares one world-space path across every reverse angle.
 t=f/30
 def step(start,end):return ease((f-start)/(end-start))
 def travel(start,end):return clamp((f-start)/(end-start))
 if not 431<=f<462:
  city(t)
  facade(92*step(419,460))
 if f<462:
  room_set(t,front_open=True);board(t,98,target=100)
  play('cry_on_floor',t,T(0,.04,.71),loop=True)
  hat(T(-1.51,.57,2.09)@Z(103));popper(T(1.58,.39,2.01)@Z(-90))
 else:
  foyer(t)
 # The creator stops to wait for the door, then walks inside.
 r=travel(379,427);enter=travel(540,592)
 x=-3.39+13.89*(.62*r+.38*ease(r))
 z=9.24+.54*r-10.96*enter
 if not 431<=f<462:
  walk('c',x,z,109+71*step(396,428),t,max(1-step(414,431),step(539,546)),4*sin(t*6),'wow' if 517<f<537 else 'smile')
  walk('n',x-4.28+2.71*r,11.24+1.01*r-6.05*step(560,591),126+54*r,t+.12,max(1-step(421,437),step(555,591)))
 if f>=431:
  for s,who in [(-1,'b'),(1,'a')]:
   r=travel(454,512)
   turn=step(437,460)
   jog=step(450,462)*(1-step(502,513))
   stride=sin(16*t+s)*jog
   # From near the board, through the two door leaves, to either side of Ace.
   cx=4.1+6.4*step(451,479)+s*(2.02+1.59*step(494,517)+1.44*step(535,550))
   cz=-1.18+10.08*travel(472,512)+1.51*step(536,554)
   yaw=78-78*step(458,489)-s*67*step(499,518)
   m=T(cx,3.07+.24*abs(stride)+.043*sin(t*10),cz)@Y(yaw)
   lift=step(498,514)*(1-step(537,554))
   actor(who,m,'laugh' if lift>.5 else 'wow',turn=-47*(1-turn),arms=(23+44*stride+83*lift,23-44*stride+82*lift),leg=35*stride,sit=False)
   if lift>.05:phone(m@T(1.5*s,.87+lift*.52,1.55)@Z(s*11),mode='off',w=.78*lift)
 if f<431:
  v=step(379,431)
  camera((x+.96-.94*v,5.16,6.88),11.45+.69*v,-12+12*v,7-2*v,-2+2*v,lens=.86)
 elif f<462:
  # Look back toward the room before matching the running direction.
  v=step(431,462)
  camera((4.11+1.63*v,3.97,-.78),7.69+.88*v,19+14*v,8,-3+5*v)
 elif f<510:
  r=travel(462,510)
  camera((7.87+2.63*step(462,483),4.12,1.72+4.74*r),12.47-3.81*r,174+6*step(462,491),13-8*r)
 elif f<540:
  v=step(510,540)
  camera((10.5,3.74,9.25),9.94-1.98*v,176+8*v,8-5*v,-3+5*v)
 else:
  v=step(540,591)
  camera((10.5,3.65,6.29-7.32*v),10.97-5.53*v,181+4*v,7-5*v,-2+3*v)
 return render()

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
  box(T(0,16,-5.2),30,6,.39,"392a75")
  if i!=9:tree(-14.9,12.31);tree(15.4,12.33)
  if i==9:
   stop=ease((u-.62)/.36)
   x=-11.36+9.48*u-1.51*stop
   walk('n',x-4.71,10.58,88,t+.11,1-.91*stop)
   walk('c',x,9.24,82+17*stop,t,1-.94*stop,39*stop,'wow' if stop>.54 else 'cool')
   camera((x-.51,3.63,9.24),9.92-3.79*v,106-59*v,13-9*v,-2+4*v,lens=.85)
  elif i==10:
   walk('c',-3.39,9.24,153,t,.053,5,'sad')
   camera((-.35+.35*v,5.17-.39*v,3.74),9.77-4.74*v,-4+4*v,1,lens=.87)
 return render()
