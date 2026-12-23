from stage import *
from math import atan2,degrees
GOLD='ffc33c'
COLORS=['fd4667','2bd8dc','ffca38','aa72ff','428aff','ff8732']
def link(a,b,r,c):
 x,y,z=a;u,v,w=b
 d=math.dist(a,b)
 q=T((x+u)*.5,(y+v)*.5,(z+w)*.5)@Y(degrees(atan2(u-x,w-z)))@X(degrees(math.acos((v-y)/d)))
 cyl(q,2*r,d,2*r,c)
def foil():
 grid('zero',[[((.59+.223*cos(b))*cos(a),(.884+.223*cos(b))*sin(a),.21*sin(b),cos(b)*cos(a),cos(b)*sin(a),sin(b),0,0) for b in np.linspace(0,2*pi,21)] for a in np.linspace(0,2*pi,61)])
 for j in range(6):
  r=.505-.077*j
  lathe('band'+str(j),[(r,0,1,.41),(r-.077,.184,1,.41)],42)
foil()
def hat(m):
 cyl(m,.998,.123,.998,'ffcf2f')
 for j in range(6):draw('band'+str(j),m@T(0,.186*j,0),'1d9dfd' if j%2==0 else 'ffde45')
 ball(m@T(0,1.16,0),.314,.31,.314,'ff364f')
def goal(t,target=10):
 q=T(0,11.48+.036*sin(2*t),-3.88)@Z(2*sin(2*t))
 if type(target) is not int or target<1:
  raise ValueError('A subscriber goal must be a positive integer')
 if target not in (10,100):
  key='goal_'+str(target)
  if key not in texs:
   im=Image.new('RGB',(1440,356),'#231e42')
   p=ImageDraw.Draw(im)
   label=f'{target:,}'
   size=278
   while size>=48 and p.textlength(label,font(size))>1330:size-=4
   if size<48:raise ValueError('Goal exceeds readable board width')
   p.rounded_rectangle((9,9,1430,346),65,outline='#ffbf39',width=13)
   p.text((720,166),label,anchor='mm',font=font(size),fill='#ffdf76')
   texture(key,im)
  box(q,7.68,1.94,.28,GOLD)
  flat(q@T(0,0,.144),7.59,1.87,key)
  return
 if target==100:q=q@T(-.84,0,0)
 for i in range(len(str(target))-1):draw('zero',q@T(.74+1.73*i,0,0),GOLD)
 for a,b in [((-.85,-.88,0),(-.85,.88,0)),((-.85,.88,0),(-1.32,.52,0)),((-1.31,-.88,0),(-.4,-.88,0))]:
  p,r=[(q@[*u,1])[:3] for u in (a,b)]
  link(p,r,.214,GOLD)
  for v in [a,b]:ball(q@T(*v),.428,.428,.428,GOLD)
@lru_cache(48)
def dashboard(n,warning,progress,target=10,positive=False):
 key='live'+str((n,warning,progress,target,positive))
 if key in texs:return key
 im=Image.new('RGB',(1350,730),'#fff8ed');p=ImageDraw.Draw(im)
 def word(x,y,s,k,c='#1d132c'):
  p.text((x,y),s,font=font(k),fill=c,anchor='mm')
 icon=headshots['Jax'].resize((128,128))
 mask=Image.new('L',icon.size);ImageDraw.Draw(mask).ellipse((0,0,127,127),255)
 im.paste(icon,(520,39),mask);word(746,104,'Jax',74)
 if progress is not None:
  p.ellipse((502,184,848,530),outline='#efddd5',width=37)
  if progress:p.arc((502,184,848,530),-90,-90+3.6*progress,'#ff2545',37)
  word(675,356,f'{progress}%',80);word(675,610,'Loading...',69)
 else:
  s=f'{n:,}';size=300
  while p.textlength(s,font=font(size))>1240:size-=6
  word(675,353,s,size,'#f22645' if warning else '#20152d')
  word(675,563,'Subscriber' if n==1 else 'Subscribers',70)
  p.rounded_rectangle((227,646,1123,676),15,'#eddfdc')
  if n:p.rounded_rectangle((227,646,227+896*min(1,n/target),676),15,'#13c39c' if n>=target or positive else '#ff3856')
 texture(key,im)
 return key
def board(t,n,warning=False,progress=None,pulse=0,target=10,positive=False):
 goal(t,target)
 m=T(0,8.12,-4)@S(1+pulse*.029)
 box(m,7.94,4.366,.243,'211531')
 box(m@T(0,0,.122),7.79,4.23,.046,'9979ed')
 flat(m@T(0,0,.151),7.68,4.14,dashboard(n,warning,progress,target,positive))
def balloon(m,col,r):
 m=m@S(r)
 ball(m,1,1.195,1,col)
 ball(m@T(-.22,.283,.377)@Z(-24),.102,.185,.081,'fff5da')
 cyl(m@T(0,-.611,0),.099,.076,.099,col)
def room_set(t,front_open=False):
 for j in range(3 if front_open else 7):box(T(0,-.137,j*3.6-4.46),33,.25,3.6,'e2c9ad','wood',2,False)
 for s in [-1,1]:
  box(T(s*14,8,-2.6 if front_open else 1),.32,18,15 if front_open else 22,'6551a5','',0,False)
 box(T(0,7,-5.2),31,18,.38,'392a75','',0,False)
 box(T(0,1.22,-4.96),30,2.57,.16,'246093','',0,False)
 for y in [.22,2.55]:box(T(0,y,-4.86),30,.135,.18,'79e4ee')
 for s in [-1,1]:
  for i in range(4):
   x=s*(4.37+1.46*i)
   box(T(x,7.82,-4.96),.12,10.1,.06,'6754ae')
   box(T(x,7.82,-4.91),.034,10.1,.025,'c9b2fd','',1)
  for i in range(6):
   x=s*(4.73+(i%3)*1.38+.29*sin(2*i+t))
   y=4.65+1.78*(i//3)+.84*(i%3)+.16*sin(2*t+i)
   r=1.45+.15*cos(i)
   balloon(T(x,y,-3.0-.21*i)@Z(7*sin(i+t)),COLORS[(i+s)%6],r)
   link((x,y-.56*r,-3-.21*i),(s*5.33,.55,-3),.012,'f3e7dd')
  for i in range(3):
   m=T(s*(4.28+i*1.37),.5+.22*i,-2.75+.34*i)@Y(s*11-12*i)
   box(m,1.28,.99+.44*i,1.25,COLORS[(i+2*s)%6])
   box(m,1.32,.21,1.29,'fff2ce')
   box(m,.22,1+.44*i,1.26,'ffce39')
   for k in [1,-1]:ball(m@T(.17*k,.581+.22*i,0)@Z(26*k),.51,.22,.23,'ffcd38')
 cyl(T(0,.006,1.4),14.7,.031,12,'f8b6dc')
 cyl(T(0,.025,1.4),14.3,.019,11.6,'fff0de')
 for i,(x,z,r) in enumerate([(-4,2,1.4),(4.5,3,1.3),(-3.4,4.2,1.28),(3.36,4.9,1.11),(-4.74,.21,.89),(5.25,.32,1.35)]):
  balloon(T(x,.526*r+.04,z)@Z(-82+23*i),COLORS[i],r)
 rng=random.Random(874)
 for j in range(81):
  box(T(rng.uniform(-6.2,6.2),.041,rng.uniform(-1.6,6.65))@Y(rng.random()*180),.08,.012,.257,COLORS[j%6],'',0,False)
