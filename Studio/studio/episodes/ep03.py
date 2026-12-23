"""One more subscriber. Vertical 30 fps animation."""
from episodes.ep03_clock import *
from library.actions import *
from library.party_room import *
from library.creator import award,popper,share_screen
from library.poses import play
from library.street import exterior,through_door,city,facade,foyer,walk

def party(t,lift,mood,dud=0):
 m=T(-.46,3.065+.045*sin(10*t),.61)@Z(3*sin(8*t))
 a=60+49*lift
 h=actor('j',m,mood,sit=False,arms=(16+106*lift,a),out=(16,0),turn=16*dud,roll=6*sin(7*t))
 hat(h@T(-.22,.82,0)@Z(26))
 popper(m@T(1.5,.58,0)@X(-a)@T(0,-1.69,0)@X(a)@Z(-18+12*dud),dud)

def tap(who,t,amount,n,pressed,unsub=False,share=False):
 m=T(0,3.04,0)
 arms={0:m@T(-1.5,.58,.06)@Y(43)@X(-90)@T(0,-.58,0),
       1:m@T(1.5,.58-(.62*amount if share else 0),.17+.54*amount)@Y(-9-28*amount)@X(-60-15*amount)@T(0,-.58,0)}
 actor(who,m,'cool' if unsub else 'smile',nod=8+3*sin(8*t),arm_pose=arms,sit=False)
 p=m@T(-.088,.58,1.606)@X(-5)
 if share:
  box(p,1.04,1.953,.09,'100d21')
  flat(p@T(0,0,.047),.97,1.864,share_screen(pressed))
 else:phone(p,n,'Jax','ok' if pressed!=unsub else 'subscribe',w=1.04)

def support(t,joy):
 for s,who in [(-1,'n'),(1,'c')]:
  w=sin(12*t+s)
  m=T(s*3.28,3.055+.05*w+.22*joy*abs(w),-1.2)@Y(-17*s)
  actor(who,m,'happy' if joy else 'smile',nod=6*w,arms=(44+joy*(86+16*w),62+joy*83),sit=False)

def grip(m,angle):
 # The fingers are represented by the full width of each sleeve.
 return {i:m@T(s*1.5,.58,0)@Y(-s*13)@X(-angle)@T(0,-.58,0)
         for i,s in enumerate([-1,1])}

def frame(f):
 i=bisect_right(CUTS,f)-1
 t=f/30;a=(f-CUTS[i])/30
 u=(f-CUTS[i])/(CUTS[i+1]-CUTS[i]);v=ease(u)
 if 379<=f<591:return through_door(f)
 if 8<=i<=10:return exterior(f,i,t,u)
 if i==13:
  city(t);facade(92);foyer(t)
  walk('n',8.93,6.2,180,t,.04)
 else:room_set(t)
 n,progress=screens(f)
 pulse=max(0,1-min(abs(f-b) for b in BELLS+[214])/6)
 if i!=13:board(t,n,201<=f<238,progress,pulse,100)
 w=sin(t*10)
 if i==0:
  party(t,.16+.68*ease(f/32)+.12*pulse,'happy' if f<37 else 'wow')
  camera((0,6.91-.16*v,0),6.65-.47*v,4-7*v,2,2*sin(6*u))
 elif i==1:
  q=ease((u-.1)/.48)
  party(t,.87+.13*sin(9*u)-.56*q,'shut' if u<.18 else 'wow' if u<.55 else 'sad',q)
  camera((.19,4.59-.39*v,1.29),4.23-.8*v,5-8*v,4,-3+7*v)
 elif i in [2,25]:
  for s,who in [(-1,'b'),(1,'a')]:
   play('laugh_at_rival' if i==2 else 'shocked_reaction',a,T(s*2.03,.04,0)@Y(-10*s),who=who,speed=.75 if i==2 else .84)
  camera((0,3.84+.22*v,.63),7.32-1.06*v if i==2 else 5.89+1.56*v,4-8*v,4,3-6*v)
 elif i in [3,4,17]:
  who,num={3:('a',670) ,4:('b',6700),17:('n',98)}[i]
  raise_phone(who,T(0,3.09+.05*w,0),t,num,pop(a/.31),'laugh' if i<5 else 'cool',
              name='Jax' if i==17 else None,mode='subscribe' if i==17 else 'stats',twist=4*w)
  camera((0,3.7-.15*v,.88),3.12-.76*v,6-9*v,6,-3+5*v)
 elif i in [5,18,19]:
  who,hit={5:('b',201),18:('n',751),19:('c',777)}[i]
  tap(who,t,ease((f-hit+11)/11)*(1-ease((f-hit-1)/10)),n,f>=hit,i==5)
  camera((-.01,3.59,1.59),1.78-.22*v,-4+5*v,5,-2+3*v)
 elif i==6:
  camera((0,8.43,-3.84),7.58-1.63*v,0,1,3*sin(24*a)*pulse)
 elif i==7:
  play('cry_on_floor',a,T(0,.04,.71),speed=1.5)
  hat(T(-1.51,.57,2.09)@Z(103))
  popper(T(1.58,.39,2.01)@Z(-90))
  camera((0,2.12+.88*v,1.18),4.83-2.26*v,-9+12*v,11,4-4*v)
 elif i==13:
  # Ace lifts the award into the light. It tilts away from his hands.
  slip=ease((u-.67)/.33)
  entrance=T(10.5,0,-.97)@Y(180)
  m=entrance@T(0,3.04+.04*w,.2*v)
  actor('c',m,'smile' if u<.68 else 'panic',arm_pose=grip(m,66+6*v),sit=False)
  award(entrance@T(0,2.95+.28*v-.46*slip,1.64+.24*v+.16*slip)@Y(-24+39*v-15*slip)@Z(6-25*slip)@S(.78))
  camera((10.5,3.49-.62*v,-2.7-.27*v),4.89-2.38*v,184-9*v,5,-1+3*v)
 elif i==14:
  # The award falls towards camera. The rescue enters from the left.
  travel=ease((u-.36)/.64)
  m=T(-4.6*(1-travel),1.55+.29*(1-travel),.54)@Z(20*(1-travel))
  actor('j',m,'panic',arm_pose=grip(m,48),sit=True)
  award(T(0,2.77-1.91*u*u,2.32-.34*u)@Y(24*sin(5*u))@X(18*sin(3*pi*u))@Z(-19+26*u)@S(.78))
  camera((0,2.72-1.72*u*u,2.01),2.48+1.34*v,-5+7*v,5,-4+7*v)
 elif i==15:
  rise=ease((u-.22)/.76)
  m=T(0,1.55+1.51*rise,.54)@Z(3*w*(1-v))
  actor('j',m,'shut' if u<.15 else 'wow' if u<.56 else 'smile',nod=17-22*v,arm_pose=grip(m,48+31*rise),sit=1-rise)
  award(m@T(0,-.69+.86*rise,1.44+.15*rise)@Z(7*(1-v))@S(.78))
  camera((0,1.92+2.11*rise,1.52),3.72+.74*v,2+7*v,8-5*v)
 elif i==16:
  # The two sets of arms overlap during the handover.
  for s,who in [(-1,'j'),(1,'c')]:
   reach=1-ease((u-.56)/.42) if s<0 else ease(u/.39)
   m=T(s*2.09,3.06+.035*w,0)@Y(-s*46)
   actor(who,m,'happy' if u>.52 else 'smile',turn=-s*13,nod=9*sin(pi*2*u),arms=(12+74*reach,12+74*reach),sit=False)
  award(T(-.78+1.56*v,3.19+.19*sin(pi*u),1.65)@Y(20-40*v)@Z(5*w)@S(.78))
  camera((0,3.69,.53),7.59-.94*v,-9+18*v,6,-3+6*v)
 elif i==20:
  support(t,1)
  celebrate(T(0,3.07+.52*abs(sin(2*pi*u)),.79),t,119,'happy',True)
  camera((0,6.09-.36*v,-.13),7.21-.91*v,4-8*v,2,2*w)
 elif i==21:
  hit=876
  tap('c',t,ease((f-hit+15)/15)*(1-ease((f-hit-1)/13)),n,f>=hit,share=True)
  camera((-.087,3.59,1.61),2.56-1.12*ease(u/.56),4-6*v,4,-4+6*v)
 elif i==22 and f<LOAD:
  play('surprised_turn',a,T(0,.04,.67),speed=.55,expression='wow')
  camera((0,4.43,.68),3.5-.82*v,6-11*v,1,4-6*v)
 elif LOAD<=f<REVEAL:
  support(t,0)
  raise_phone('j',T(0,3.04+.038*w,.76),t,progress,1,'happy' if f<CLICK else 'wow',mode='live_load')
  camera((0,5.19+.12*v,-.52),7.86-2.13*ease(u*1.22),0,2)
 elif REVEAL<=f<1062:
  support(t,1)
  raise_phone('j',T(0,3.06+.66*4*u*(1-u),.76)@Z(2*w),t,n,1,'happy',mode='live_result')
  camera((0,5.46,-.45),6.71+.54*v,2*sin(5*a),3,-3*(1-v))
 elif 1090<=f<1144:
  support(t,1)
  bow('b',-2.13,4.35,a);bow('a',2.13,4.35,a,pi)
  celebrate(T(0,3.08+.054*w,.94)@Z(5*w),t,98,'wink',True)
  camera((0,4.74,-.45),9.95-.73*v,4-8*v,9)
 else:
  launch=ease((f-1163)/8)
  party(t,.36+.56*ease(u*3)+.08*w,'wink' if f<1168 else 'happy')
  camera((.07,4.76+1.32*launch,.38),6.47+.59*launch-.28*v,-6+10*v,4-2*launch,-4+6*v)
 return render()
