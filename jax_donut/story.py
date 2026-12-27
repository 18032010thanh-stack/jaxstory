from stage import *
from bisect import bisect_right
def make_icons():
 for name,who in [('Jax','j'),('Mimi','a'),('Ziggy','b')]:
  actor(who,T(0,3,0),'smile',turn=5,nod=-4,roll=-5,sit=False)
  camera((0,4.54,0),2.16 if who=='j' else 2.62,0,2)
  im=Image.fromarray(render())
  l=(im.height-im.width)//2
  headshots[name]=im.crop((0,l,im.width,l+im.width)).resize((320,320),Image.Resampling.LANCZOS)

cuts=[0,36,69,102,138,177,213,251,293,341,368,401,458,482,536,581,611,758,794,845,928,985,1024,1087,1123,1168]
def classmates(t,show=0,shock=0):
 for s,who in [(-1,'a'),(1,'b')]:
  beat=sin(t*15+1.3*s)
  px=s*2.21
  h=3+.092*beat*(1-shock)+.25*shock
  arm=48+23*beat+show*32+shock*47
  arms=[arm,arm]
  arms[int(s>0)]=74*show+22+15*beat
  actor(who,T(px,h,-1.75-.28*shock)@Y(-s*12)@Z(s*(4+2*beat)), 'panic' if shock>.2 else 'laugh',nod=-9*beat-11*shock,arms=arms,out=(14,14),sit=False)
  if show>.01:
   phone(T(s*2.6,2.79+1.86*show+.09*beat,-.16)@Y(-s*10)@Z(5*beat)@X(-8),127 if s<0 else 1270,'Mimi' if s<0 else 'Ziggy',w=.897)
def opening(t):
 # A single uncut shot. Strike on beat, then release, tumble and settle.
 f=t*30
 swing=ease(f/3.1)
 back=ease((f-5)/6.5)
 angle=164-48*swing+17*back+3*sin(13*t)*back
 attacker=T(-2.06,3+.052*sin(t*16),-1.14)@Y(12)
 fist=attacker@T(1.5,.58,0)@Y(-28-49*(1-swing)-5*back)@X(-angle)@T(0,-.58,0)
 actor('a',attacker,'laugh' if f>5 else 'smile',turn=4,nod=-6+5*sin(15*t),arms=(35,0),arm_pose={1:fist},sit=False)
 actor('b',T(1.86,3+.074*sin(t*16),-1.61)@Y(-14),'laugh' if f>6 else 'smile',nod=-7+7*sin(16*t),arms=(43+10*sin(t*16),26),out=(5,12),sit=False)
 age=max(0.,f-2.46)
 recoil=pop(age/4.4)*(1-ease((age-3)/10))
 release=ease(age/6.3)
 lower=ease((age-2)/9)
 body=T(.16*recoil,2.90-.12*lower-.105*recoil+.018*sin(12*t),.04)@Z(-7*recoil)@X(5*lower)
 hand=body@T(-1.5,.58,.21)@Y(20-38*release+9*lower-9*recoil)@X(-90+11*lower-6*recoil)@T(0,-.58,0)
 mood='sad' if f<3 or f>=19 else 'shut' if f<5 else 'wow'
 actor('j',body,mood,nod=-9+8*lower+9*recoil,roll=-12*recoil+2*sin(t*6),turn=8*recoil-5*lower,arms=(0,70+23*recoil),out=(0,14+9*recoil),arm_pose={0:hand})
 # Bound the rotating phone against the desk plane using the actual case dimensions.
 w=.944
 slide=ease(age/13)
 tilt=clamp(age/10.5)
 bounce=max(0,age-10.5)
 pitch=-10-80*tilt**1.57+11*abs(sin(bounce*.95))*math.exp(-bounce*.38)
 twist=-14*sin(2*pi*clamp(age/10.5))*sin(pi*tilt)+4*slide
 R=X(pitch)@Z(twist)
 extent=w*sum(abs(R[1,k])*r for k,r in enumerate([.5,.94,.058]))
 height=max(3.581+.012*age-.0119*age*age,2.523+extent)
 height+=.068*abs(sin(bounce*.95))*math.exp(-bounce*.38)
 phone(T(-.225-.208*slide-.16*sin(pi*slide),height,1.734+.61*slide)@R,w=w)
 kick=sin(age*1.77)*math.exp(-age*.38)
 camera((-.03+.086*kick,3.72-.09*lower+.048*kick,.81),4.17+.05*release,0,23+3*lower,2.7*kick,lens=.46)
def apology(a):
 # Opposite phases, one complete bow cycle every sixteen frames.
 actor('j',T(0,3,3.77)@Y(180),'cool',arms=(17,17),out=(9,9),sit=False)
 for who,side in [('b',-1),('a',1)]:
  phase=2*pi*(a*30+1.8)/16
  down=ease(.5-.5*side*cos(phase))
  theta=9+80*down
  root=T(side*2.09,0,-3.13)
  m=root@T(0,.935,0)@X(theta)@T(0,.94,0)
  arm=theta+105-29*down
  actor(who,m,'sad' if down<.6 else 'shut',nod=-48+59*down,arms=(arm,arm),out=(0,0),sit=False,kneel=root)
 camera((0,1.39,1.28),8.95-.14*a,0,53,0,lens=.52)
def classshot(i,t,u,a):
 school(i>20,i==23)
 if i==0:return opening(t)
 if i in [1,2]:
  b=pop(a/.34);s=-1 if i==1 else 1
  actor('a' if i==1 else 'b',T(0,3+.044*sin(18*a),0)@Z(s*2*sin(12*t)),'wink' if i==1 else 'laugh',nod=-6+5*sin(14*t),arms=(44+40*b,47+36*b),out=(-13,-13),sit=False)
  phone(T(.08*s,1.67+1.62*b,1.81)@X(-10)@Z(s*3*sin(11*t)),67 if i==1 else 670,'Mimi' if i==1 else 'Ziggy',w=1.05)
  camera((0,4.15,.91),2.59-.28*u,s*3,6,s*2*(1-u))
  return
 if i<=5:
  classmates(t)

  phone(T(-.433,2.578,2.344)@X(-90)@Z(4),w=.944)
  slump=ease((t-6.12)/.47);jolt=sin(max(0,t-6.59)*27)*math.exp(-max(0,t-6.59)*9)
  sob=sin(22*t)*.045 if i>=4 else .02*sin(9*t)
  center=T(0,2.61+.043*sin(t*6)+sob+.43*slump,.09)@X(slump*76-6*jolt)
  actor('j',center,'cry' if i>=4 else 'sad',turn=sin(5*t)*4,nod=(12 if i!=4 else -5+4*sin(7*t))-10*slump,roll=3*sin(t*5),arms=(68+7*sin(t*6)-74*slump,65-74*slump),out=(7,7),tear=max(0,t-4.65))
  if i==3:camera((0,3.81,.7),5.89-1.91*ease(u),-6+6*u,18)
  if i==4:camera((0,4.19,.22),2.07-.4*u,2,4,1*sin(t*12))
  if i==5:camera((0,3.14,.3),7.44-.7*u,26-7*u,24,2*jolt)
  return
 if i<=20:
  shock=pop((t-30.928)/.29);show=ease((t-25.25)/.48)*(1-ease((t-30.97)/.22))
  classmates(t,show,shock)
  lift=pop((t-27.79)/.625)
  actor('j',T(0,2.61+.04*sin(t*5),0)@Y(4*sin(5*t)), 'smile' if 27.86<t<28.2 else 'cool',turn=7*sin(5*t),nod=7-9*lift,roll=-5+3*sin(t*5),arms=(64+21*lift,58),out=(-4-24*lift,6))
  x=-.47*(1-lift)
  tr=T(x,2.578+.827*lift,2.15)@X(-90+78*lift)@Y(180*(1-lift))@Z(-6*(1-lift))
  if i<19:phone(tr,0,mode='stats',w=.889)
  elif i==19:
   n=int(99*ease((t-28.1)/1.13))
   phone(tr,n,mode='load',w=.889)
  else:phone(tr,6700000,w=.889)
  if i==17:camera((0,3.41,.35),7.61-1.04*u,22-15*u,22-6*u,-2+2*u)
  if i==18:camera((-.24,3.71,.31),5.84-1.83*u,-5,18-11*u)
  if i==19:camera((0,3.51,2.16),2.77-.99*ease(u*1.32),4-4*u,10)
  if i==20:
   shake=math.exp(-a*3.3)
   camera((.092*shake*sin(t*85),3.79+.065*shake*sin(80*t),1),3.05+1.37*ease(u*1.7),3*sin(a*4),19,4*sin(56*t)*shake)
  return
 # Reaction shots take place in the free aisle beside the desk.
 if i==21:
  f=ease((a-.19)/.56);j=sin(max(0,a-.75)*23)*math.exp(-max(0,a-.75)*7)
  m=T(0,3-2.39*f+.23*j,-.53-1.79*f)@X(-90*f+8*j)
  actor('b',m,'panic',nod=-11*(1-f),arms=(22+81*sin(f*pi),24+96*sin(f*pi)),out=(15,15),sit=False,leg=24*sin(f*pi))
  camera((0,3.98-3.15*f,-.53-.47*f),3.32+1.58*f,6+6*f,1+14*f,5*sin(f*pi)+2*j,lens=.68)
 elif i==22:
  f=ease((a-.08)/.91);j=sin(max(0,a-.99)*19)*math.exp(-max(0,a-.99)*6)
  m=T(0,3-2.01*f+.13*j,-2.69+.81*f)@Y(166*(1-ease(a/.64)))@X(74*f-4*j)
  actor('a',m,'panic',nod=-6-59*f,roll=4*sin(t*12),arms=(20+84*f,23+82*f),out=(13,15),sit=False,leg=22*sin(19*t)*(1-f))
  camera((0,3.97-2.61*f,-2.19+1.86*f),4.31-1.04*f,8-11*f,2+6*f,4*sin(t*11)*(1-u),lens=.68)
 elif i==23:
  apology(a)
 else:
  # Shift the hero to the open side of the room for the low-angle ending.
  m=T(0,3+.025*sin(t*5),-2.32)@Y(4+5*sin(t*3))
  swing=pop(a/.43)
  actor('j',m,'cool' if u<.84 else 'wink',turn=-3,nod=4-9*swing,roll=-6*swing,
        arms=(25+61*swing,21+67*swing),out=(-4,-4),sit=False,fold=swing)
  camera((0,3.45+.44*u,-2.22),5.11-1.35*ease(u),-5+10*u,-6+7*u,2-2*u)
def home(i,t,u,a):
 kitchen()
 # The two family members appear only at the kitchen table.
 event=0 if i!=16 else sum(pop((a-s)/.37) for s in [.81,1.58,2.37,3.41])
 excite=0 if i!=16 else max(0,sin((a-.12)*7))*ease(a*2)
 grab=pop((t-17.86)/.46)
 laugh=sin(t*12)*.038
 for side,who in [(-1,'m'),(1,'d')]:
  speaking=(i==7 and side<0) or (i==11 and side>0)
  mood='sad' if t<9 else 'wink' if speaking and u>.26 else 'smile' if t<14.6 else 'happy'
  if event>2.1:mood='wow' if a<3.45 else 'laugh'
  ang=(0 if speaking else -side*18)
  up=(pop((a-.19)/.43) if speaking else 0)
  near=42+up*49+grab*20+excite*61
  far=22+grab*33+excite*72
  actor(who,T(side*3.94,2.58+laugh+.12*excite,.02)@Y(ang)@Z(4*side*sin(t*4)),mood,turn=6*side*sin(4*t),nod=7*sin(5*t),arms=(near,far) if side>0 else (far,near),out=(-9,-8),reach=(.01+.99*ease((a-.35)/.40)*(1-ease((a-.83)/.39))) if speaking and side>0 else 0)
  if speaking and side<0:
   phone(T(side*3.94-side*.38,1.08+2.14*up,1.68)@Y(180-9*side)@Z(side*6*sin(t*7)),mode='off' if side<0 else 'subscribe',w=.94)
 # Empty plate and iced pastries.
 cyl(T(0,2.567,2.56),4.18,.089,4.18,'c8d2e5')
 cyl(T(0,2.627,2.56),4.05,.065,4.05,'fffaf6')
 if i<16:
  for j in range(3):
   if j==0 and i>=14:continue
   x,z=[(0,1.73),(-.875,3.16),(.875,3.16)][j]
   donut(T(x,2.916,z),.829,0,36*j)
 else:
  # Grow in two steps on the plate, then rise behind the family.
  lift=ease((a-2.03)/.42)
  r=1.53+.639*min(event,2)+lift*(2.84+1.92*max(0,event-2))
  # Keep the front of the scaled icing behind the actors as it turns upright.
  donut(T(0,2.67+.31*r+lift*1.31+2.38*sin(pi*lift),2.64-lift*5.85),r,90*lift,24*a)
  if lift>.19:
   for s in [-1,1]:
    k=pop((lift-.19)/.8)
    donut(T(.868*s,2.68+.25*k,2.63),.819*k,0,s*20)
 mood='sad' if t<11.5 else 'wow' if t<17.01 else 'happy'
 arm=60+6*sin(t*5)
 nod=9+4*sin(t*4)
 if t>11.4:nod=7-12*pop((t-11.6)/.6)+3*cos(t*7)
 if i>=14:
  nod=4+6*sin(t*9)
  if i==14:arm=68+29*grab
  if i==15:arm=78+11*sin(pi*u);mood='laugh' if u<.49 else 'yum'
  if i==16:
   arm=61+65*excite+20*clamp(event/2);nod=-9+14*sin(8*t);mood='wow' if excite>.4 else 'happy'
 actor('j',T(0,2.59+laugh+.16*excite,0)@Z(3*sin(t*5)) ,mood,turn=6*sin(5*t) if i!=15 else -18,nod=nod,arms=(arm,arm-6),out=(-5,-6))
 if i==14 or i==15:
  bite=sin(pi*clamp(u/.85)) if i==15 else 0
  donut(T(-1.14*grab+.38*bite,2.92+.61*grab+.06*bite,1.73-.23*grab-.45*bite),(.829-.28*ease((u-.34)*7)) if i==15 else .829,63*grab+12*bite,22*sin(t*6))
 if i==6:
  phone(T(2.28,2.585,1.93)@X(-90),w=.74)
  camera((0,3.37,1.9),11.56-2.33*ease(u),4-4*u,13)
 if i==7:camera((-3.94,4.06,.48),2.59+.38*u,-3,5)
 if i==8:
  press=sin(pi*clamp((a-.21)/.48))
  q=T(0,3.561,4.35)@X(-11)
  phone(q,0 if a<.47 else 1,mode='subscribe' if a<.47 else 'ok',w=1.107)
  # Use the mother's normal full-size arm and sleeve. Only its corner meets the glass.
  press=ease((a-.105)/.345)*(1-ease((a-.55)/.36))
  tip=q@T(1.21-.656*press,-.925+1.122*press,.82-.298*press)@Z(30)@X(-9)
  family_arm(tip@T(0,-1,0)@Z(180),'c38bec')
  camera((0,3.55,4.35),1.83-.22*ease(u),0,11)
 if i==9:
  phone(T(0,3.26,1.32)@X(-21),1 if t>=11.58 else 0,mode='bump' if 11.58<t<12.15 else 'stats',w=.772)
  camera((0,3.51,1.32),1.77-.59*pop(u),0,24)
 if i==10:
  phone(T(0,2.755,1.22)@X(-68),1,w=.71)
  camera((0,4.09,.36),2.41-.65*u,0,7)
 if i==11:
  phone(T(4.02,3.376,1.59)@Y(-9)@X(-12)@Z(-23*(1-ease(a/.38))),1+int(a>.71),mode='ok' if a>.71 else 'subscribe',w=.97)
  camera((3.98,3.91,.91),3.93-1.54*ease(u),-3,23)
 if i==12:
  phone(T(0,3.618,4.47)@X(-13),2,mode='bump',w=1.16)
  camera((0,4.02,4.39),1.41-.325*pop(a/.43),2,13,2*(1-u))
 if i==13:camera((0,4.21,.33),1.766+.469*ease(u),-3+5*u,2)
 if i==14:
  box(T(0,2.26,6.06),.94,1.65,.121,'1c1b2a')
  for s in [-1,1]:box(T(s*.29,.85,6.04)@Z(s*18),.078,1.82,.106,'272736')
  cyl(T(.232,2.846,6.148)@X(90),.148,.075,.148,'ff1536' if int(5*t)%2 else '961725')
  camera((0,3.11,2.02),10.54-1.32*u,1,12)
 if i==15:camera((-.46,3.90,.488),3.66-.34*ease(u),14-6*u,9)
 if i==16:
  num=[67,670,6700,67000,670000][sum(a>=w for w in (.83,1.63,2.42,3.41))]
  phone(T(0,3.29,6.94)@X(-32),num,w=1.18)
  # Keep phone close to the camera with the family & growing donut beyond.
  camera((0,4.25,3.92),5.59+.33*u,.9*sin(4*t),20+1*u,0,1.25)
def frame(f):
 i=bisect_right(cuts,f)-1;u=(f-cuts[i])/(cuts[i+1]-cuts[i]);a=(f-cuts[i])/30;t=f/30
 if 6<=i<=16:home(i,t,u,a)
 else:classshot(i,t,u,a)
 return render()
