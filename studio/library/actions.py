from stage import *
from library.party_room import hat
from library import friends
CAST={'j':'Jax','a':'Mimi','b':'Ziggy','n':'Theo','k':'Ben'}
def portrait_icons():
 for code,name in CAST.items():
  actor(code,T(0,3,0),'smile',turn=6,nod=-3,roll=-4,sit=False)
  camera((0,4.54,0),2.26 if code=='j' else 2.63,0,2)
  im=Image.fromarray(render());d=(im.height-im.width)//2
  headshots[name]=im.crop((0,d,im.width,d+im.width)).resize((320,320),Image.Resampling.LANCZOS)
def raise_phone(who,m,t,n,lift=1,mood='smile',name=None,mode='stats',twist=0):
 # A rigid pair of R6 arms rotates from the shoulder. The case meets the end faces.
 arms={};a=42+26*lift
 for i,s in enumerate([-1,1]):
  arms[i]=m@T(s*1.5,.58,.055)@Y(-s*44)@X(-a)@T(0,-.58,0)
 actor(who,m,mood,nod=2+4*sin(t*11),roll=3*sin(t*7),arm_pose=arms,sit=False)
 p=m@T(0,.56-1.58*cos(radians(a)),.28+1.35*sin(radians(a)))@X(-7)@Z(twist)
 phone(p,n,name or CAST[who],mode,w=1.044)
 return p
def tap_channel(who,m,t,amount,ok=False,unsub=False):
 # Angle a full-size forearm in from the right. Its inside corner contacts the button.
 shoulder=m@T(1.5,.58,0)
 pose={0:m@T(-1.5,.58,.06)@Y(43)@X(-90)@T(0,-.58,0),
       1:shoulder@T(0,0,.17+.54*amount)@Y(-9-28*amount)@X(-60-15*amount)@T(0,-.58,0)}
 actor(who,m,'cool' if unsub else 'smile',nod=8,arm_pose=pose,sit=False)
 p=m@T(-.088,.58,1.606)@X(-5)
 phone(p,(9-int(ok)) if unsub else (8+(who=='k')+int(ok)),'Jax','ok' if ok!=unsub else 'subscribe',w=1.04)
 return p
def bow(who,x,z,t,phase=0):
 down=ease(.5-.5*cos(2*pi*t/.64+phase))
 root=T(x,.044,z)@Y(180+13*np.sign(x))
 angle=12+67*down
 m=root@T(0,.937,0)@X(angle)@T(0,.94,0)
 arm=angle+104-29*down
 actor(who,m,'sad' if down<.5 else 'shut',nod=-42+49*down,arms=(arm,arm),sit=False,kneel=root)
def run_in(who,x,z,t,u,side):
 stride=sin(16*t+side)*max(.1,1-ease((u-.65)/.35))
 m=T(x+side*(1-u)*1.35,3.045+.245*abs(stride),z-(1-u)*4.47)@Y(-16*side)@X(9*(1-u))
 actor(who,m,'cool' if u<.68 else 'smile',roll=4*stride,nod=5,arms=(25-61*stride,25+61*stride),leg=39*stride,sit=False)
def celebrate(m,t,arms=130,expression='happy',with_hat=False):
 h=actor('j',m,expression,roll=5*sin(6*t),nod=-4+4*sin(9*t),arms=(arms,arms-6*sin(9*t)),out=(15,15),sit=False)
 if with_hat:hat(h@T(-.22,.82,0)@Z(26))
 return h
