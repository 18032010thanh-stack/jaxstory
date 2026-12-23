"""Place furniture with a world transform. The original house retains its anchors."""
from library.party_room import *
from library.materials import OAK,TEAL,TRIM,paint

def plant(m,r=1):
 m=m@S(r)
 cyl(m@T(0,.47,0),1.26,.93,1.26,'f5b58b')
 cyl(m@T(0,.88,0),1.4,.19,1.4,'ffe5b2')
 cyl(m@T(0,.98,0),1.18,.045,1.18,'66442a')
 for j in range(9):
  q=m@Y(j*137)@T(0,.97,0)@Z(19+12*(j%4))
  ball(q@T(0,.64,0),.37,1.47+.31*(j%3),.56,['2f9872','79bc5e','137356'][j%3])

def console(base=I):
 for s in [-1,1]:
  for z in [-4.05,-2.92]:box(base@T(s*3.44,.32,z),.23,.68,.23,'784633')
 q=base@T(0,1.02,-3.51)
 paint('box',q@S(8.43,1.24,1.71),'oak')
 for j in [-1,0,1]:
  box(q@T(2.76*j,0,.872),2.69,.99,.055,'0f4865')
  box(q@T(2.76*j,.22,.94),.77,.079,.13,GOLD)
 box(q@T(0,.67,0),8.61,.14,1.87,'ffcf9e',OAK,2)
 for j in range(3):
  box(q@T(2.87,.843+j*.155,0)@Y(4*j),1.07,.15,.83,COLORS[j+2])
 plant(base@T(-3.21,1.78,-3.57),.59)

def bookcase(m):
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

def floor_lamp(m):
 cyl(m@T(0,.18,0),1.59,.24,1.59,TEAL)
 cyl(m@T(0,2.8,0),.114,5.27,.114,GOLD)
 paint('cyl',m@T(0,5.62,0)@S(1.89,1.52,1.89),'lamp')
 for y in (4.9,6.33):cyl(m@T(0,y,0),1.93,.086,1.93,'f3a553')

def sofa(m):
 box(m@T(0,.89,0),7.38,1.48,2.73,'176672')
 box(m@T(0,2.34,-1.01),7.41,2.14,.84,'287c85')
 for s in [-1,1]:
  box(m@T(3.46*s,1.48,0),.65,1.94,3.12,'218693')
  box(m@T(1.59*s,1.67,.24),3.07,.42,2.24,'4ab8b2')
  box(m@T(2.29*s,2.68,-.17)@Z(9*s)@X(-13),1.31,1.39,.45,'ffac50' if s>0 else 'ffd8bb')

def rug(m):
 for w,h,c in [(15,.01,'ce7346'),(14.56,.022,'fff0ce'),(13.81,.032,'f4ab6c'),(13.6,.04,'ffe7be')]:
  cyl(m@T(0,h,0),w,.014,w*.74,c)

def gift(m,color,tall=0):
 box(m,1.29,1.12+.31*tall,1.25,color)
 box(m,1.34,.18,1.27,TRIM);box(m,.23,1.14+.31*tall,1.28,GOLD)
