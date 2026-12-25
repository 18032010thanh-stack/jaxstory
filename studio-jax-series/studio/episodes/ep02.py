"""A ten-subscriber party, interrupted. All cues are zero-based, 30 fps."""
from library.actions import *
from library.party_room import *
from bisect import bisect_right
BELLS=[5,14,23,30,38,45,51,57,63]
END=743
CUTS=[0,90,133,162,191,218,244,271,296,328,375,410,453,486,518,540,560,580,610,660,686,710,END]
LABELS=['nine_bells','hit_and_fall','lost_hat','laughter','ziggy','mimi','unsubscribe','eight','tears','reinforcements','boast','stand_together','theo','ben','double_take','first_tap','second_tap','ten','loading','million','shock','apology']
def fallen(t,look=0,cry=0):
 m=T(-1.24,1.51+.035*sin(22*t),1.23)@Y(14)@X(-5+3*sin(t*10))
 actor('j',m,'cry' if cry else 'wow' if look else 'sad',turn=18*look,nod=12-29*look,arms=(18+cry*62,14+cry*63),out=(7-22*cry,5-21*cry),tear=cry)
 hat(T(.49,.5,2.64)@Y(-25)@Z(-102))
def pair(t,show=False,shock=False):
 for s,who in [(1,'a'),(-1,'b')]:
  r=sin(15*t+s)
  m=T(s*2.04,3.08+.084*r+.21*shock,0)@Y(-9*s)@Z(s*(2+2*r))
  if show:raise_phone(who,m,t,1000 if s==1 else 10000,1,'laugh',twist=3*r)
  else:actor(who,m,'panic' if shock else 'laugh',nod=-11+7*r,arms=(70+25*r,81-20*r),out=(11,11),sit=False)
def friends_side(t,excited=0):
 for s,who in [(-1,'n'),(1,'k')]:
  w=sin(12*t+s)
  m=T(s*3.14,3.05+.053*w+.2*excited*abs(w),-1.18)@Y(-17*s)
  arms=[25+excited*(113+15*w)]*2
  arms[int(s<0)]=84+excited*43
  actor(who,m,'happy' if excited else 'smile',nod=-4*w,arms=arms,out=(6,6),sit=False)
def frame(f):
 t=f/30
 i=bisect_right(CUTS,f)-1
 a=(f-CUTS[i])/30;u=(f-CUTS[i])/(CUTS[i+1]-CUTS[i]);v=ease(u)
 room_set(t)
 n=bisect_right(BELLS,f) if f<279 else 8 if f<551 else 9 if f<571 else 10 if f<660 else 1000000
 pulse=max(0,1-min([abs(f-b) for b in BELLS+[279,551,571,660]])/5)
 progress=int(99*ease((f-580)/34)) if 580<=f<660 else None
 board(t,n,279<=f<293,progress,pulse)
 if i==0:
  k=ease((f-63)/18)
  h=celebrate(T(-.08,3.06+.083*pulse+.034*sin(11*t),.64)@Z(2*sin(9*t)),t,29+u*80+16*pulse-75*ease((f-80)/10),'wow' if f<16 or 65<f<76 else 'happy',True)
  # A shoulder enters from frame right as the tenth bell fails to sound.
  if f>78:
   b=ease((f-78)/13)
   m=T(6.45-3.06*b,3.07,1.04)@Y(-41)
   actor('b',m,'cool',arms=(145,29),sit=False)
  camera((0,6.47-.86*k,0),6.61-.51*v+.64*k,4-7*v,0+2*k,1.6*sin(5*t)*v)
 elif i==1:
  strike=ease(a/.135);r=clamp((a-.113)/.68);d=ease(r);back=ease((a-.18)/.49)
  m=T(3.39-.29*strike+.14*back,3.06+.044*sin(16*t),1.04-.92*back)@Y(-41+19*back)
  fist=m@T(-1.5,.58,0)@Y(-12*strike+22*back)@X(-145+25*strike+79*back)@T(0,-.58,0)
  actor('b',m,'cool' if not back else 'laugh',nod=9*back,arms=(0,25+48*back),arm_pose={0:fist},sit=False)
  recoil=sin(pi*r)
  q=T(-.08-1.16*d,3.06-1.55*r*r+.22*recoil+.11*abs(sin(13*(a-.793)))*back,.64+.59*d)@Y(14*d)@Z(26*recoil)@X(-5*d-22*recoil)
  h=actor('j',q,'happy' if f<94 else 'shut' if f<100 else 'panic' if f<116 else 'sad',roll=12*recoil,nod=9*d,arms=(34+77*recoil-16*d,34+65*recoil-20*d),out=(16,11),leg=8*recoil,sit=ease((r-.22)/.72))
  if r==0:hat(h@T(-.22,.82,0)@Z(26))
  else:
   w=clamp((a-.113)/.935)
   bounce=max(0,a-1.048)
   hat(T(-.22+.71*w+.61*sin(pi*w),5.38+2.61*w-7.49*w*w+.18*abs(sin(18*bounce))*math.exp(-4*bounce),.64+2*w)@Y(-25*w)@Z(26-128*w))
  sh=sin(40*a)*math.exp(-6*max(0,a-.12))*strike
  camera((.35,2.62*(1-d)+2.92,.9),6.77+.23*d,0,2+9*d,4*sh-4*recoil)
 elif i==2:
  fallen(t,1-v)
  camera((-.84,2.37-.30*v,1.78),4.61-.74*v,8,14,3-4*v)
 elif i in [3,10,20]:
  pair(t,i==10,i==20)
  camera((0,3.59+.32*v,.61),7.98-1.25*v if i!=20 else 5.98+1.52*v,4-8*v,4,(-2+4*v)*(1 if i!=20 else -1))
 elif i in [4,5,12,13]:
  who=['b','a','n','k'][[4,5,12,13].index(i)]
  sign=1 if i in [4,12] else -1
  lift=pop(a/.34)
  m=T(0,3.08+.044*sin(14*t),0)@Z(2*sin(7*t))
  raise_phone(who,m,t,{'a':1000,'b':10000,'n':100000000,'k':100000000}[who],lift,'laugh' if i in [4,5] else 'cool' if i==12 else 'wink',twist=sign*(3+4*sin(t*7)))
  camera((0,3.74-.20*v,.91),3.01-.58*v,sign*(5-6*v),6,sign*(4-5*v))
 elif i in [6,15,16]:
  who={6:'b',15:'n',16:'k'}[i]
  touch=ease((u-.14)/.4)*(1-ease((u-.58)/.36))
  tap_channel(who,T(0,3.04,0),t,touch,u>=.53,i==6)
  camera((-.012,3.59,1.59),1.72-.16*v,-4+5*v,5,-2+3*v)
 elif i==7:
  camera((0,8.48,-3.84),7.59-1.58*v,0,1,3*sin(24*a)*pulse)
 elif i==8:
  fallen(t,0,1)
  camera((-.94,2.99,1.48),3.28-.8*v,12-12*v,4,3-3*v)
 elif i==9:
  for s,who in [(-1,'n'),(1,'k')]:run_in(who,s*2.12,.78,t,v,s)
  actor('j',T(0,1.51,3.96)@Y(174+12*v),'sad',arms=(7,7))
  camera((0,3.11,1.47),7.97-.77*v,-7+11*v,9-5*v)
 elif i==11:
  friends_side(t)
  m=T(0,1.51+1.54*v,.69)@X(20*sin(pi*u))
  actor('j',m,'sad' if u<.45 else 'wow' if u<.73 else 'smile',nod=13-22*v,turn=23*sin(6*u),arms=(25+34*sin(pi*u),22+41*sin(pi*u)),sit=1-ease((u-.12)/.79))
  camera((0,2.93+1.12*v,.1),7.93-1.18*v,6-11*v,7)
 elif i==14:
  actor('j',T(0,3.07,.67)@Z(3*sin(6*u)),'panic' if u<.67 else 'happy',turn=23*sin(6*u),arms=(37,40),sit=False)
  camera((0,4.51,.84),3.36-.78*v,3,1,-4+6*v)
 elif i in [17,18]:
  friends_side(t)
  raise_phone('j',T(0,3.04+.038*sin(10*t),.76),t,progress,1,'happy' if i==17 else 'wow',mode='live_load')
  camera((0,5.16+.12*v,-.52),7.92-1.64*v if i==17 else 6.28-.55*v,0,2)
 elif i in [19,21]:
  friends_side(t,1)
  jump=4*u*(1-u) if i==19 else 0
  if i==21:
   bow('b',-2.13,4.35,a)
   bow('a',2.13,4.35,a,pi)
  if i==19:raise_phone('j',T(0,3.06+.56*jump,.76)@Z(2*sin(9*t)),t,n,1,'happy',mode='live_result')
  else:celebrate(T(0,3.08+.054*sin(13*t),.94)@Z(5*sin(9*t)),t,98,'wink',True)
  camera((0,5.46 if i==19 else 4.74,-.45),6.74+.55*v if i==19 else 9.96-.61*v,2*sin(5*a),3 if i==19 else 9,-3*(1-v) if i==19 else 0)
 return render()
