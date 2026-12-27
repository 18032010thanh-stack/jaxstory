from engine import *
# Bind separate UV regions of the approved study atlas to different depth planes.
def panel(key,x0,y0,x1,y1):
 geo(key,[(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[(0,0,1)]*4,[(x/1536,y/1024) for x,y in [(x0,y1),(x1,y1),(x1,y0),(x0,y0)]],[0,1,2,0,2,3])
panel('sign',170,180,1366,368)
panel('display',253,480,1281,938)
panel('upper',0,0,1536,173)
def boutique():
 gold='c7913a';cream='fff1da';rose='f9b6c9'
 def b(x,y,z,w,h,d,c,cast=True):box(T(x,y,z),w,h,d,c,cast=cast)
 # Street, actual kerb and paving are independent of the facade.
 box(T(0,-.45,11),80,.23,20,'838ba3','',-2,False)
 b(0,-.326,5.36,68,.014,.106,'f9f5df',False)
 b(0,-.2,3.9,70,.39,.39,'c1c3cf')
 box(T(0,-.17,-1.67),72,.34,10.8,'dce0e9','',-1,False)
 b(0,6,-7.33,43,15,.55,'f1c6be',False)
 draw('display',T(0,3.58,-6.96)@S(13.9,5.94,1),'ffffff','pink',1,False)
 b(0,.31,-5.29,14,.62,3.53,'f5e4db')
 b(0,.14,-3.22,14,.28,.69,'ebdbd4')
 b(0,.54,-3.46,14,.12,.14,gold)
 b(0,6.57,-5.25,14,.3,3.6,cream)
 for s in (-1,1):
  b(s*11,5,-4.9,8.5,11,3,rose)
  b(s*6.87,3.44,-3.48,.46,6.68,.43,cream)
  b(s*6.7,3.42,-3.2,.109,6.35,.12,gold)
  for j in range(8):
   ball(T(s*(7.38+.14*(j%2)),1.28+.63*j,-3.06),.84,.87,.84,('ff80af','ffecdc')[j%2])
  for j in range(2):
   m=T(s*(5.47+j*1.46),0,-2.05+j*.21)
   cyl(m@T(0,.42,0),1.03,.84,1.03,'3768aa' if j else 'c6542e')
   cyl(m@T(0,.78,0),1.16,.19,1.16,'7397db' if j else 'ee7642')
   ball(m@T(0,1.21,0),1.6,1.41,1.6,'458947')
   for u in range(7):
    q=m@Y(51*u)@T(0,1.37+.19*sin(3*u),.54)
    ball(q,.69,.73,.71,'63ad50' if u%2 else '519642')
    if u%2:ball(q@T(0,.18,.31),.21,.23,.19,'ffc5d9')
 for x in [-2.25,2.25]:
  b(x,3.54,-3.57,.13,6.12,.21,gold)
  b(x-.04,3.54,-3.45,.021,6.1,.022,'fff6b1',False)
 for x in [-4.5,0,4.5]:
  cyl(T(x,6.39,-4.2),.66,.18,.66,gold)
  cyl(T(x,6.27,-4.2),.49,.08,.49,'ffffce')
 b(0,8.5,-4.53,36,4.3,2,rose)
 b(0,8.9,-3.38,15.52,2.55,.36,'986427')
 draw('sign',T(0,8.91,-3.19)@S(15.41,2.43,1),'ffffff','pink',1,False)
 draw('upper',T(0,11.54,-3.4)@S(21,2.47,1),'ffffff','pink',1,False)
 b(0,10.28,-3.35,35,.16,.51,cream)
 for j in range(-9,10):
  c='f993bd' if j%2 else 'fff8f0'
  box(T(.775*j,7.18,-2.72)@X(14),.776,.103,1.96,c)
  b(.775*j,6.77,-1.78,.776,.37,.098,c)
 for s in (-1,1):box(T(6.61*s,6.52,-2.54)@X(59),.083,1.94,.091,gold)
 # Draw glass last in render pass, testing against actor depth.
 draw('plane',T(0,3.52,-3.61)@S(13.4,5.8,1),'ffffff','',-3,False)
