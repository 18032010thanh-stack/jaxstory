"""EP03 V2. All transforms use the same wall, doorway and TV coordinates."""
from episodes.ep03v2_clock import *
from library.home import *
from library.press import *
from library.poses import play
from library.actions import bow,celebrate,raise_phone
from episodes.ep03 import party,grip

def step(f,a,b):
 return ease((f-a)/(b-a))

def route(f,who):
 # Floor anchors independent of framing. Never re-center a performer for an insert.
 if who=='j':return JAX
 if who in ('a','b'):
  side=1 if who=='a' else -1
  x,z=RIVALS[who=='a']
  x+=(side*2.17-x)*step(f,424,459)
  z+=11.6*step(f,425,486)
  x+=side*(.26*step(f,471,488)+1.94*step(f,552,578))
  z-=5.55*step(f,539,566)
  return x,z
 if who=='c':
  x=-10.3+10.3*step(f,308,359)
  z=22.53-5.78*step(f,342,402)
  z-=15.5*step(f,573,651)
  x+=2.42*step(f,585,631)+2.35*step(f,665,705)
  z+=.98*step(f,615,652)-.98*step(f,666,704)
 else:
  x=-14.63+11.43*step(f,308,369)+1.16*step(f,366,407)
  z=23.61-2.98*step(f,353,402)-19.54*step(f,592,687)
  x-=2.62*step(f,626,686)
 return x,z

def tap(who,m,t,f,hit,n,share=False):
 amount=step(f,hit-11,hit)*(1-step(f,hit+1,hit+11))
 sent=f>=hit
 pose={0:m@T(-1.5,.58,.06)@Y(43)@X(-90)@T(0,-.58,0),
       1:m@T(1.5,.58-.62*amount*share,.17+.54*amount)@Y(-9-28*amount)@X(-60-15*amount)@T(0,-.58,0)}
 actor(who,m,'cool' if who=='b' else 'happy',nod=8+3*sin(t*8),sit=False,arm_pose=pose)
 p=m@T(-.088,.58,1.606)@X(-5)
 if share:
  box(p,1.04,1.953,.09,'100d21');flat(p@T(0,0,.047),.97,1.864,share_screen(sent))
 else:
  mode=('drop' if sent else 'following') if who=='b' else ('ok' if sent else 'subscribe')
  phone(p,n,'Jax',mode,w=1.04)

def jax(f,t,n,pct):
 x,z=JAX
 if f<87:
  dud=step(f,56,77)
  party(t,.19+.72*step(f,0,38)-.56*dud+.038*sin(t*11),'happy' if f<41 else 'wow' if f<72 else 'sad',dud)
 elif f<214:
  down=step(f,186,214)
  m=T(x,3.06-1.53*down,z)
  actor('j',m,'panic' if f>=181 else 'sad',turn=31*(1-down),arms=(6,28),nod=8*down,sit=down)
  hat(T(-.24-1.08*down,5.4-4.91*down+.46*sin(pi*down),z+1.3*down)@Z(26+77*down))
  popper(T(1.48,2.6-2.21*down,z+1.46)@Z(-14-76*down))
 elif f<686:
  up=step(f,647,684)
  m=T(x,1.53+1.53*up+.05*sin(14*t),z)@X(12*sin(pi*up))
  relief=step(f,624,663)
  actor('j',m,'cry' if f<625 else 'wow' if f<666 else 'happy',nod=12-26*relief+4*sin(13*t),turn=35*relief,arms=(55-43*relief,63-40*relief),sit=1-up,tear=(1-relief)*(1.2+.85*sin(t*5)))
  hat(T(-1.32,.49,2.02)@Z(103));popper(T(1.48,.39,z+1.46)@Z(-90))
 elif f<768:
  actor('j',T(x,3.07+.04*sin(t*9),z),'wow',turn=-29+57*step(f,733,758),arms=(24,29),sit=False)
 elif f<848:
  jump=sin(pi*clamp((f-768)/26))
  celebrate(T(x,3.08+.95*jump+.04*sin(t*10),z),t,72+66*jump,'happy' if f<831 else 'wow')
 elif f<975:
  jump=0 if f<928 else sin(pi*(f-928)/47)
  raise_phone('j',T(x,3.07+.79*jump+.037*sin(10*t),z)@Z(3*sin(t*7)*jump),t,pct if pct!=None else n,1,'happy' if f<885 or f>=928 else 'wow',mode='live_load' if pct!=None else 'live_result')
 elif f<1080:
  celebrate(T(x,3.06+.23*abs(sin(8*t)),z),t,122,'wink',True)
 else:
  party(t,.37+.53*step(f,1080,1106)+.059*sin(t*10),'wink' if f<1104 else 'happy')

def fan_phone(f,side):
 # Release with the hand's last position, then travel inward across the threshold.
 who='a' if side==1 else 'b'
 release=541 if side>0 else 544
 k=min(f,release)
 x,z=route(k,who)
 yaw=-side*17*step(k,468,493)
 angle=74+90*step(k,470,490)
 m=T(x,3.07,z)@Y(yaw)
 p=m@T(1.5*side,.58,0)@X(-angle)@T(0,-2.11,0)@X(angle)@Y(180-yaw)@Z(-9*side)
 if f<release:return p
 x0,y0,z0=p[:3,3]
 dt=(f-release)/30
 duration=.792
 u=clamp(dt/duration)
 b=max(0,dt-duration)
 y=y0+.98*u-(y0+.98-.137)*u*u+.38*abs(sin(b*19))*math.exp(-5.9*b)
 x=x0+(-x0+side*3.25)*u
 z=z0+(-z0+7.34)*u-.76*ease(b/.48)
 return T(x,y,z)@Y(180+side*162*u)@X(-450*u+12*sin(19*b)*math.exp(-5*b))@Z(-8*side*(1-u))

def rival(f,t,who,n):
 x,z=route(f,who)
 side=1 if who=='a' else -1
 w=sin(15*t+side)
 if f<404:
  m=T(x,3.07+.055*w,z)
  if f<120:
   actor(who,m@Y(-18),'laugh',turn=-6,nod=-10+8*w,arms=(62+28*w,74-23*w),sit=False)
  elif f<165 or who=='a':
   lift=step(f,120 if who=='a' else 142,127 if who=='a' else 149)
   raise_phone(who,m,t,670 if who=='a' else 6700,lift,'laugh',twist=4*w)
  elif f<196:tap(who,m,t,f,181,n)
  else:actor(who,m@Y(-48),'laugh',arms=(54+22*w,76),sit=False)
 elif f<539:
  run=step(f,422,437)*(1-step(f,467,488))
  wave=step(f,470,493);angle=74+90*step(f,470,490)
  m=T(x,3.07+.25*run*abs(w),z)@Y(-39*step(f,411,428)*(1-step(f,441,461))-side*17*step(f,468,493))
  arms=[29+17*wave+42*w*run,29+17*wave-42*w*run]
  if f>=470:arms[int(side>0)]=angle
  actor(who,m,'wow' if f<431 else 'happy',nod=3*w,arms=arms,sit=False,leg=36*run*w)
  if f>=470:phone(fan_phone(f,side),100000000,'Ace',w=1.016)
 else:
  phone(fan_phone(f,side),100000000,'Ace',w=1.016)
  if f<1013:
   fall=step(f,542,568)
   q=T(x,3.07-1.52*fall+.54*sin(pi*fall)+.039*w,z)@Y(180*step(f,578,635)+side*13)@X(-34*sin(pi*fall))
   a=110-88*fall+17*w+79*step(f,949,982)
   actor(who,q,'panic' if f<601 or f>=949 else 'sad',nod=6*w,arms=(a,a+11),sit=fall)
  else:bow(who,x,z,(f-1013)/30,pi if side>0 else 0)

def carry(code,m,t,w,angle=67):
 actor(code,m,'cool',turn=4*sin(5*t),leg=32*w,sit=False,arm_pose=grip(m,angle))
 trophy(m@T(0,-.15,1.61)@Y(12*sin(6*t))@Z(4*w)@S(.87))

def gala(f,t):
 awards_hall()
 audience(f)
 u=(f-245)/65
 x=-1.64+u
 z=-2.03+6.13*u
 w=sin(t*13)
 actor('c',T(x,3.05+.14*abs(w),z)@Y(8),'happy',turn=-15*sin(t*5),leg=34*w,arms=(132+14*w,18-26*w),sit=False)
 carry('n',T(x+3.98,3.07+.12*abs(w),z-.76)@Y(-14),t,-w)
 if f<267:
  camera((.14,4.29,1.64),16.32-5.21*u,9-21*u,12-10*u,-2+4*u,lens=.78)
 elif f<283:
  camera((-5.81,4.11,1.58),4.02-.79*step(f,267,283),58,5,-3+5*step(f,267,283),lens=.91)
 else:
  v=step(f,283,310)
  camera((x+3.61,3.85-.84*v,z+.61),4.86-2.12*v,-25+20*v,4,-5+9*v,lens=.7)

def guest(f,t,code,n):
 x,z=route(f,code)
 pace=step(f,310,315)*(1-step(f,375,401))+step(f,575,589)*(1-step(f,643,672))
 w=sin(12*t+(code=='n'))*pace
 m=T(x,3.07+.147*abs(w)+.026*sin(t*11),z)
 if code=='n':
  if f<686:
   yaw=90+90*step(f,329,372)+180*step(f,623,686)
   carry(code,m@Y(yaw),t,w)
  elif f<708:raise_phone(code,m,t,n,step(f,686,694),'happy',name='Jax',mode='subscribe')
  elif f<738:tap(code,m,t,f,722,n)
  else:actor(code,m@Y(17),'happy',arms=(44+75*step(f,757,776),69+44*step(f,757,776)),nod=6*sin(12*t),sit=False)
  return
 if f<404:
  yaw=88+92*step(f,326,364)
  if f>=377:raise_phone(code,m@Y(yaw),t,100000000,step(f,377,388),'cool')
  else:actor(code,m@Y(yaw),'wow' if f>=339 else 'smile',turn=26*step(f,330,346)*(1-step(f,346,360)),arms=(22+26*w,22-26*w),leg=34*w,sit=False)
 elif f<686:
  push=step(f,527,540)*(1-step(f,546,563))
  yaw=180+90*step(f,604,645)
  shake=sin(2*pi*(f-510)/11)*29*step(f,504,511)*(1-step(f,525,535))
  angle=15+73*push
  hand=step(f,637,651)*(1-step(f,664,683))
  actor(code,m@Y(yaw),'sad' if f<553 else 'smile',turn=shake,nod=8+5*sin(t*8),leg=35*w,arms=(angle+32*w+60*hand,angle-32*w),out=(17*push,17*push),sit=False)
 elif 738<=f<768:tap(code,m,t,f,752,n)
 elif 797<=f<831:tap(code,m,t,f,816,n,True)
 else:
  actor(code,m@Y(-19),'happy',nod=4*sin(t*8),arms=(75,23+96*step(f,755,771)),sit=False)

def frame(f, *, camera_drop=1.30):
 t=f/30
 i=bisect_right(CUTS,f)-1
 u=(f-CUTS[i])/(CUTS[i+1]-CUTS[i]);v=ease(u)
 w=sin(10*t)
 n,pct=screens(f)
 if 245<=f<310:
  gala(f,t)
  return render()
 front=310<=f<404 or 429<=f<654 or 975<=f<1013
 set_home(t,'all' if front else 'inside')
 pulse=max(0,1-min(abs(f-k) for k in BELLS+[196,928])/6)
 board(t,n,181<=f<225,pct,pulse,100,positive=f<181 or f>=722)
 # Cull only actors outside each lens. Positions always come from the same track.
 if f<87 or 196<=f<245 or 352<=f<377 or 429<=f<479 or 611<=f<975 or f>=1013:jax(f,t,n,pct)
 if 87<=f<196 or 404<=f<611 or 975<=f<1080:
  for code in ['a','b']:rival(f,t,code,n)
 if 310<=f<404 or 429<=f<1080:
  for code in ['n','c']:guest(f,t,code,n)
 if i==0:camera((0,6.92-.16*v,0),6.65-.47*v,4-7*v,2,2*sin(6*u))
 elif i==1:camera((.19,4.59-.39*v,1.29),4.23-.8*v,5-8*v,4,-3+7*v)
 elif i==2:camera((6.45,3.84,3.34),8.44-1.19*v,-7+11*v,7,3-6*v,lens=.88)
 elif i in (3,4):
  x,z=route(f,'a' if i==3 else 'b')
  camera((x,3.74-.18*v,z+.92),3.15-.66*v,6-10*v,6,4-7*v)
 elif i in (5,23,24,26):
  x,z=route(f,{5:'b',23:'n',24:'c',26:'c'}[i])
  camera((x-.071,3.58,z+1.61),2.09-.57*v if i==26 else 1.86-.22*v,-3+5*v,5,-3+5*v)
 elif i==6:camera((0,8.49,-3.8),7.71-1.93*v,0,2,4*(1-v)*sin(16*u))
 elif i==7:camera((0,2.32+.57*v,1.28),4.75-2.11*v,-9+10*v,11,4-4*v)
 elif i==11:
  x,z=route(f,'c')
  camera((x-.44,3.59,z),8.69-2.49*v,96-52*v,10-5*v,-2+4*v,lens=.92)
 elif i==12:
  camera((.08,5.47-.65*v,3.13),15.84-7.51*v,8+1*v,3,lens=.495)
 elif i==13:
  x,z=route(f,'c')
  camera((0,3.89,z-.75),7.93-4.22*v,181-4*v,3,-3+6*v,lens=.75)
 elif i==14:camera((6.32,3.97,3.45),8.27+.35*v,2-6*v,5,3-4*v,lens=.91)
 elif i==15:
  camera((2.74*(1-v),3.01,7.51+3.69*v),13.57-2.48*v,174+6*v,41-22*v,lens=.84)
 elif i==16:camera((0,3.67,15.39),10.47-.89*v,174+11*v,13-5*v,lens=.89)
 elif i==17:camera((0,4.55-.41*v,16.31),3.15+4.33*step(f,526,543),181-4*v,3,-4+8*v,lens=.77)
 elif i==18:camera((0,3.88-2.54*v,13.12-4.26*v),8.54+3.92*v,177+7*v,10+24*v,3-7*v,lens=.93)
 elif i==19:
  camera((0,2.76,11.87-3.16*v),10.04-2.26*v,184-7*v,4-10*v,lens=.92)
 elif i==20:
  camera((1.31,3.54,3.63-2.22*v),10.21-3.49*v,95-94*step(f,611,634),22-14*v,lens=1.12)
 elif i==21:camera((1.51,3.09+.86*v,1.08),6.62+.78*v,1-7*v,9,-3+4*v,lens=.82)
 elif i==22:
  x,z=route(f,'n');camera((x,3.68,z+.89),3.51-.81*v,-4+7*v,6,-3+5*v)
 elif i==25:camera((0,5.98-.36*v,-.14),7.46-.94*v,4-7*v,2,2*w)
 elif i==27:camera((0,4.43,.78),3.4-.72*v,5-9*v,2,4-6*v)
 elif i==28:camera((0,5.19+.12*v-camera_drop*step(f,850,885),-.52),7.81-2.14*ease(u*1.29),0,2)
 elif i==29:camera((0,5.39,-.42),6.83+.7*v,2*sin(5*u),3,-3*(1-v))
 elif i==30:camera((0,2.79,9.26),11.39-.94*v,182-5*v,11,2-4*v,lens=1.07)
 elif i==31:camera((0,4.57,3.67),14.43-1.68*v,3-6*v,18-7*v,lens=.87)
 else:
  launch=step(f,1099,1108)
  camera((.07,4.76+1.32*launch,.38),6.61+.57*launch-.18*v,-6+10*v,4-2*launch,-4+6*v)
 return render()
