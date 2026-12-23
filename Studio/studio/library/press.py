"""The gala props, faceted ruby award and day players."""
from library.creator import *
from library.party_room import GOLD

def gemstone():
 # Alternating star and kite facets around the triangular table.
 corners=np.array([[-.44,-.55,0],[.618,0,0],[-.44,.55,0]])
 def cut(scale,height,depth):
  return [((1-u)*corners[j]+u*corners[(j+1)%3])*scale+[.056,0,height+depth*(k%2)] for j in range(3) for k,u in enumerate([.054,.22,.5,.78,.946])]
 girdle=cut(1.033,.332,0)
 lower=cut(.84,.423,.033)
 upper=cut(.58,.523,.016)
 table=cut(.41,.572,0)
 tri=list(join(girdle,lower))+list(join(lower,upper))+list(join(upper,table))
 for j in range(15):tri.append((table[j-1],table[j],np.array([-.044,0,.589])))
 facets('garnet',tri)
 facets('bezel',list(join(cut(1.16,.273,0),cut(1.037,.333,0))))
gemstone()

def trophy(m):
 spark_points.extend(m@[x,y,z,1] for x,y,z in [(-1.16,.76,.24),(.6,0,.47),(1.18,-.74,.23),(-.33,.41,.46)])
 draw('silver',m,'ffffff','',4)
 draw('bezel',m,'7e6565','',4)
 draw('garnet',m,'ff1330','',6)

def dslr(m,flash):
 box(m,1.68,1.05,.76,'171827')
 box(m@T(-.702,.041,.21),.41,1.08,.82,'23243b')
 box(m@T(0,.591,0),.64,.29,.59,'2c303c')
 box(m@T(.28,.012,-.411),.87,.624,.07,'589ec0')
 for z,r,d,c in [(.5,.94,.26,'33364a'),(.758,.79,.29,'101025'),(.91,.91,.094,'bb3540'),(1.07,.897,.29,'242539'),(1.23,.714,.065,'132239'),(1.27,.481,.033,'457184')]:
  cyl(m@T(0,0,z)@X(90),r,d,r,c)
 ball(m@T(.11,.11,1.305),.116,.127,.041,'fef7dc')
 box(m@T(0,.88,0),.329,.46,.28,'252337')
 box(m@T(0,1.251,0),1.1,.62,.51,'1b1c30')
 box(m@T(0,1.26,.268),.92,.433,.06,'ffffff' if flash else '95a6c4','',1)
 if flash:ball(m@T(0,1.28,.38),1.03,.74,.46,'ffffff')

def crowd_clothes(m,h):
 box(m@T(0,0,.506),.053,1.95,.04,'eee4dd')
 for s in [-1,1]:
  box(m@T(s*.23,.733,.535)@Z(s*32),.3,.64,.06,'fff9f0')
  box(m@T(s*.57,-.32,.534),.49,.063,.031,'35344e')

for k,(shirt,hair) in enumerate(zip(
 ['f86340','5b418d','446278','f09f2e','187871','d3446f','242338','207fc1','9875ee','8e3a52','248972','fa9952'],
 ['dad','rosa','theo','ben','ace','mom','ace','rosa','dad','theo','ben','mom'])):
 guest_cast['fan'+str(k)]=(shirt,['22243b','543939','303758'][k%3],hair,crowd_clothes)

def audience(f):
 t=f/30
 for side in [-1,1]:
  for j in range(6):
   k=j+6*(side==1)
   scale=.80+.033*(k%5)
   phase=sin(t*11+2.34*k)
   # Two staggered lines. Photographers have room for their lenses.
   x=side*(6.66+2.23*(j%2))
   z=-1.33+1.59*j
   m=T(x,3.05*scale+.09*phase,z)@Y(-side*(60+6*j))@S(scale)
   shooter=j in (0,2,4)
   if shooter:
    arms={i:m@T(s*1.5,.58,0)@Y(-s*31)@X(-102-3*phase)@T(0,-.58,0) for i,s in enumerate([-1,1])}
    actor('fan'+str(k),m,'smile',arm_pose=arms,sit=False)
    dslr(m@T(0,1+.07*phase,1.45)@Z(4*phase),min(abs(f-r) for r in [249,257,271,279,291,302])<2)
   else:
    actor('fan'+str(k),m,'happy',arms=(122+24*phase,133-13*phase),out=(11,12),roll=6*phase,sit=False)
    phone(m@T(1.6,1.74,1.15)@Y(180)@Z(8*phase),0,mode='off',w=.72)
