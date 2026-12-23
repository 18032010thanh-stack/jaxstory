"""One world for EP03 V2. The board faces +Z. The porch faces the path at +Z."""
from library.street import sign
from library.party_room import *
from library.actions import portrait_icons
from pathlib import Path
import engine
ENTRY=13.0
TV=(0,8.12,-4)
JAX=(0,.72)
RIVALS=((4.4,3.15),(8.53,3.15))
TRIM='fff2d9'
TEAL='165065'
OAK='oak_veneer_01'
FLOOR='wood_floor_deck'
for src in Path('../studio/library/surfaces').glob('*.jpg'):
 texture(src.stem,Image.open(src).convert('RGB'))

def plant(m,r=1):
 m=m@S(r)
 cyl(m@T(0,.47,0),1.26,.93,1.26,'f5b58b')
 cyl(m@T(0,.88,0),1.4,.19,1.4,'ffe5b2')
 cyl(m@T(0,.98,0),1.18,.045,1.18,'66442a')
 for j in range(9):
  q=m@Y(j*137)@T(0,.97,0)@Z(19+12*(j%4))
  ball(q@T(0,.64,0),.37,1.47+.31*(j%3),.56,['2f9872','79bc5e','137356'][j%3])

def bouquet(x,z,t):
 for j in range(6):
  r=1.21+.12*sin(j)
  xx=x+1.09*sin(2*j+.09*t);yy=3.13+j*.82+.13*sin(t+j)
  balloon(T(xx,yy,z+.24*cos(j))@Z(8*cos(t+j)),COLORS[(j+int(x))%6],r)
  link((xx,yy-.54*r,z+.24*cos(j)),(x,.31,z),.013,TRIM)
 box(T(x,.24,z),1.19,.48,.9,GOLD)

def console():
 for s in [-1,1]:
  for z in [-4.05,-2.92]:box(T(s*3.44,.32,z),.23,.68,.23,'784633')
 q=T(0,1.02,-3.51)
 box(q,8.43,1.24,1.71,'ffc892',OAK,2)
 for j in [-1,0,1]:
  box(q@T(2.76*j,0,.872),2.69,.99,.055,'0f4865')
  box(q@T(2.76*j,.22,.94),.77,.079,.13,GOLD)
 box(q@T(0,.67,0),8.61,.14,1.87,'ffcf9e',OAK,2)
 for j in range(3):
  box(q@T(2.87,.843+j*.155,0)@Y(4*j),1.07,.15,.83,COLORS[j+2])
 plant(T(-3.21,1.78,-3.57),.59)

def shelves():
 m=T(10.13,0,-3.62)
 box(m@T(0,4.05,0),3.8,8.1,1.79,'9c583d',OAK,2)
 for j in range(3):
  q=m@T(0,1.46+2.49*j,.89)
  box(q,3.43,2.24,.12,'57372c')
  box(q@T(0,-1.12,.21),3.61,.17,.68,'ffdcaa',OAK,2)
  if j==1:
   plant(q@T(.52,-1,.46),.7)
   continue
  for k in range(8):
   h=1.26+.38*sin(19*k+j)
   a=q@T(k*.34-1.38,-1.03+h*.5,.36)
   box(a,.311,h,.62,COLORS[(k+j)%6])
   box(a@T(0,.29*h,.324),.23,.053,.022,TRIM)
 # Warm upright lamp with collar and a linen shade.
 m=T(7.95,0,-2.43)
 cyl(m@T(0,.18,0),1.59,.24,1.59,TEAL)
 cyl(m@T(0,2.8,0),.114,5.27,.114,GOLD)
 draw('cyl',m@T(0,5.62,0)@S(1.89,1.52,1.89),'ffdc8e','',1)
 for y in (4.9,6.33):cyl(m@T(0,y,0),1.93,.086,1.93,'f3a553')

def interior(t):
 # Rear wall and rug. No furniture in the central aisle or either run lane.
 for j in range(4):
  for i in [-1,1]:box(T(i*6.5,-.14,-2.88+4.54*j),13,.25,4.54,'fff6e9',FLOOR,2,False)
 box(T(0,12,-5.31),26.4,26,.36,'f7d5af','',0,False)
 box(T(0,7,-5.02),10.06,14.22,.27,'174767','',0,False)
 for s in (-1,1):
  for i in range(5):
   box(T(s*(5.14+.28*i),6.9,-4.87),.158,13.96,.27,'d48d5e',OAK,2,False)
  box(T(s*4.79,7,-4.8),.065,13.76,.15,'ffe7a7','',1)
  for y in (.27,2.71,13.98):box(T(s*9.56,y,-4.98),6.7,.18,.24,TRIM)
  bouquet(5.58*s,-2.21,t)
  for j in range(2):
   m=T(s*(5.25+j*1.44),.57+.16*j,-1.64+.38*j)@Y(18*s)
   box(m,1.29,1.12+.31*j,1.25,COLORS[(j+2*s)%6])
   box(m,1.34,.18,1.27,TRIM);box(m,.23,1.14+.31*j,1.28,GOLD)
 for w,h,c in [(15,.01,'ce7346'),(14.56,.022,'fff0ce'),(13.81,.032,'f4ab6c'),(13.6,.04,'ffe7be')]:
  cyl(T(0,h,2.49),w,.014,w*.74,c)
 console();shelves()
 for j in range(3):
  m=T(-8.92,4.6+j*.62,-4.83)@Z(12-13*j)
  box(m,3.23,.12,.18,'f0ac59')
 plant(T(-10.25,0,-2.75),1.31)
 # Upholstered couch and cushions on the west side.
 m=T(-10.86,0,4.41)@Y(90)
 box(m@T(0,.89,0),7.38,1.48,2.73,'176672')
 box(m@T(0,2.34,-1.01),7.41,2.14,.84,'287c85')
 for s in [-1,1]:
  box(m@T(3.46*s,1.48,0),.65,1.94,3.12,'218693')
  box(m@T(1.59*s,1.67,.24),3.07,.42,2.24,'4ab8b2')
  box(m@T(2.29*s,2.68,-.17)@Z(9*s)@X(-13),1.31,1.39,.45,'ffac50' if s>0 else 'ffd8bb')
 for s in [-1,1]:
  box(T(s*13.09,12,4.07),.22,26,18.38,'ffe2b9','',0,False)
  box(T(s*12.93,1.23,4.05),.13,2.56,18.01,TEAL,'',0,False)
  box(T(s*12.82,2.55,4.05),.21,.14,18.1,TRIM)
  for j in range(3):
   q=T(12.89*s,6.71,1.97+3.85*j)@Y(-90*s)
   box(q,3.17,5.69,.19,TRIM)
   for k in [-1,1]:
    for v in [-1,1]:box(q@T(.7*k,1.29*v,.12),1.29,2.46,.08,'84cbee' if v>0 else '77b798')
  plant(T(10.94*s,0,10.56),1.21)
 box(T(0,.033,10.46),8.78,.033,5.16,'c9334c')
 for x in [-4.16,4.16]:box(T(x,.054,10.46),.088,.017,5.11,'ffce66')

def entrance(t):
 # Door leaves swing out, leaving the opening clear for the entire sequence.
 box(T(0,13.69,ENTRY),26.2,8.52,.41,'ffdea9')
 box(T(0,9.6,ENTRY),11.24,.44,.93,TRIM)
 box(T(0,10.91,13.39),10.57,2.05,.39,TEAL)
 flat(T(0,10.92,13.6),8.76,1.86,sign("JAX'S HOUSE",'165065','fff1c2'))
 for s in [-1,1]:
  box(T(s*9.11,4.68,ENTRY),7.78,9.61,.41,'ffe0b2')
  box(T(s*9.1,1.26,12.72),7.65,2.6,.18,TEAL)
  box(T(s*9.09,2.62,12.61),7.73,.17,.16,TRIM)
  box(T(s*9.19,1.17,13.29),7.43,2.36,.19,'fff8db','red_brick_03',2)
  for j in range(12):box(T(s*9.3,2.71+j*.64,13.24),7.53,.047,.064,'deb68e')
  for j in range(2):
   q=T(s*9.41,6.36+7.19*j,13.48)
   box(q,4.09,4.74,.31,TRIM)
   for k in (-1,1):
    box(q@T(2.42*k,0,0),.79,4.7,.28,'247d83')
    for v in (-1,1):box(q@T(.908*k,1.06*v,.18),1.68,1.98,.08,'42889f' if v==1 else '347589')
   box(q@T(0,-2.46,.58),4.69,.57,.94,'b45938')
   for i in range(8):
    ball(q@T(i*.54-1.94,-2.01,.59),.81,.74,.89,'338853')
    ball(q@T(i*.54-1.94,-1.72,.88),.34,.32,.32,COLORS[(i+2)%6])
  q=T(5.28*s,4.68,ENTRY)
  box(q,.58,9.53,.88,TRIM)
  for y in [-4.33,4.34]:box(q@T(0,y,0),.82,.53,1.11,'fff8e9')
  lamp=q@T(.85*s,1.61,.78)
  box(lamp,.653,1.11,.59,'fff599','',1)
  for k in (-1,1):
   box(lamp@T(0,k*.57,0),.83,.12,.81,TEAL)
   box(lamp@T(k*.3,0,.315),.065,1.19,.06,TEAL)
  door=T(s*5.043,4.63,ENTRY+.2)@Y(106*s)@T(-s*2.45,0,0)
  box(door,4.9,9.23,.27,'a52139')
  for side in (-1,1):
   for y in (-2.2,2.16):
    box(door@T(0,y,side*.15),4.42,3.99,.14,'ef5847')
    box(door@T(0,y,side*.25),4.06,3.62,.09,'c62532')
   ball(door@T(-1.89*s,-.06,side*.41),.46,.46,.46,GOLD)
  bouquet(6.93*s,11.2,t)
  plant(T(8.72*s,0,15.74),1.47)
  # Lintel, eaves and contrasting trim.
  for y in [9.65,16.51,17.28]:box(T(s*9.25,y,13.41),7.92,.25,.88,TRIM)
  box(T(6.91*s,18.9,5)@Z(-s*14),14.7,.73,21.2,'254663')
  box(T(6.91*s,18.86,15.56)@Z(-s*14),14.72,.49,.19,TRIM)
 box(T(0,12.32,14.33),14.74,.48,3.41,TEAL)

def tree(x,z,r):
 m=T(x,0,z)@S(r)
 cyl(m@T(0,2.32,0),.76,4.76,.76,'7c4c38')
 for j in range(6):
  q=m@Y(60*j)
  cyl(q@T(.76,3.58,0)@Z(-37),.29,2.63,.29,'75422f')
  ball(q@T(1.69,5.83+.45*sin(2*j),0),3.86,4.15,3.96,['2a8e64','76bd58','51ad59'][j%3])
 ball(m@T(0,7.66,0),5.14,4.61,5.13,'76b945')
 for j in range(9):
  ball(m@Y(137*j)@T(3.17-.19*(j%3),5.48+.84*(j%4),0),1.92,1.81,1.93,['4fa456','97c854','318754','50ae61'][j%4])

def garden():
 box(T(0,-.156,28.2),88,.19,34,'abc979','grass_path_2',2,False)
 box(T(0,-.095,23.31),65,.15,6.55,'fffcf9','concrete_pavers_02',2,False)
 box(T(0,-.09,16.63),12,.16,7.27,'fff0d2','concrete_pavers_02',2,False)
 box(T(0,-.18,31.36),88,.22,9.54,'505b6a')
 for j in range(-9,10):
  box(T(j*4,-.055,31.34),2.09,.013,.19,'ffe09d')
  box(T(j*4,-.06,26.59),3.94,.21,.29,TRIM)
 for j in range(20):
  box(T(-40+4*j,1.3,40),4,2.9,.34,'f6dbac')
  ball(T(-38+j*4,4.7,45+sin(j)),9,8.7,7,'519877')
 for j in range(4):
  for k in range(3):ball(T(-14+j*11+k*1.84,13+sin(k*1.9)*1.06,49),5.36,2.85,3,'fffdf8')
 for s in [-1,1]:
  for j in range(3):tree((12.34+7.2*j)*s,17.76-j*1.42,1.18+.1*j)
  for j in range(11):
   x=(7.69+j*1.44)*s
   box(T(x,1.22,19.48),1.29,2.53,.21,TRIM)
   box(T(x,1.22,19.36),1.04,2.32,.18,'ffd999')
   ball(T(x,1.15,18.66),2.16,2.38,1.56,'328a54')
 for i in range(-5,6):
  tree(7.8*i,38.2+1.39*sin(i),1.13+.25*sin(3*i))
  ball(T(8*i,1.12,36.93),9.1,3.1,2.31,'459651')
 for i in range(9):
  tree(-27,18+3.45*i,1.18)
  ball(T(-27,1.04,18+i*3.45),3.58,2.71,5,'48935d')

def set_home(t,side='all'):
 # Hide walls behind a lens placed outside a room, never move furniture.
 if side!='lane':interior(t)
 if side!='inside':
  start=len(engine.queue)
  entrance(t)
  # Keep daylight on the actors in the cutaway room.
  for j in range(start,len(engine.queue)):engine.queue[j]=(*engine.queue[j][:-1],False)
  garden()

def awards_hall():
 box(T(0,-.18,0),40,.32,49,'252146')
 box(T(0,.006,3),10,.04,24,'c11e54')
 box(T(0,12,-4),34,27,.3,'21183b')
 for s in (-1,1):
  box(T(15*s,9,0),11.6,19,1.0,"32214f")
  box(T(s*4.85,.036,3),.088,.027,24,GOLD)
  for j in range(6):
   x=s*(3.9+j*.96)
   box(T(x,6,-3.55),.64,14,.73,'49337b')
   box(T(x,6,-3.15),.061,14,.09,GOLD,'',1)
  for j in range(4):
   q=T(s*5.10,0,j*3.2-2.8)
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
