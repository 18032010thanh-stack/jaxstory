from render import *
def smooth(u):
 u=max(0,min(1,u));return u*u*(3-2*u)
def person(who,x,z,yaw,look,e,t,arms=(0,0),walk=0,y=0,pitch=0,talk=False,lean=0,chalk=False):
 old=who=='o';helper=who=='h';s=1.14 if old else 1.24 if helper else 1
 shadows.append((x,z))
 m=T(x,y+abs(walk)*.065,z,yaw);m[:3,:3]*=s
 shirt='14a398' if old else 'ff691b' if helper else 'eb473a'
 skin='ffc08a' if not old else 'ebb17f'
 for k in (-1,1):
  l=m@T(.23*k,.91,0,0,k*walk*.66)
  B(l,0,-.38,0,.425,.84,.49,'203653')
  B(l,0,-.796,.053,.45,.21,.62,'302537')
  B(l,0,-.88,.053,.46,.07,.625,'f1e3c9')
 m=m@T(0,.9,0,0,lean,.026*sin(t*3))
 B(m,0,.48,0,.93,1,.53,shirt)
 B(m,0,.94,.01,.53,.12,.54,'ffe19b')
 if helper:B(m,0,.35,0,.95,.14,.55,'fff09c')
 elif old:
  for j in range(3):B(m,0,.27+j*.21,.273,.055,.055,.03,'e6dcb9')
 else:B(m,0,.53,.27,.41,.36,.027,'ffd74c',label('17','brown'))
 for k,a in zip((-1,1),arms):
  l=m@T(.624*k,.83,0,0,-a-walk*k*.47,k*(.075+.04*sin(t*4)))
  B(l,0,-.17,0,.335,.53,.498,shirt)
  B(l,0,-.613,0,.311,.46,.43,skin)
  if chalk and k==1:B(l,0,-.84,0,.089,.26,.093,'fffdf1')
 h=m@T(0,1.57+.023*sin(4*t),.02,look,pitch,.048*sin(3*t))
 blink=(t+(.52 if old else 0))%3.45<.11
 B(h,0,0,0,1.26,1.16,1.08,skin,face('blink' if blink else e,1 if look>.23 else -1 if look<-.23 else 0,talk and sin(24*t)>0))
 hair='e5e1cf' if old else '14182a'
 B(h,0,.53,-.04,1.37,.38,1.23,hair)
 for k in (-1,1):
  B(h,k*.595,.29,-.13,.2,.54,.96,hair)
  B(h,k*.64,-.086,0,.16,.275,.23,skin)
 B(h,0,.13,-.489,1.31,.86,.2,hair)
 if helper:
  B(h,0,.61,0,1.48,.49,1.28,'ff9a16')
  B(h,0,.413,.095,1.57,.113,1.49,'ffb722')
  B(h,0,.68,.65,.35,.3,.08,'fff5c7',label('+','red'))
 elif old:
  B(h,-.31,.435,.54,.68,.206,.205,hair,Z=.24)
  for k in (-1,1):B(h,k*.325,-.257,.542,.14,.027,.02,'ab6454',Z=.26*k)
 else:
  for j in range(6):
   B(h,-.53+j*.213,.48+.07*sin(j*3.7),.491,.31,.43,.34,hair,Z=-.48+.18*sin(j))
  B(h,.23,.75,0,.61,.22,.55,hair,Z=.32)
def house(m,color='11aabc',wall='ffc572',number='17',sign='BÁNH BÒ',detail=True):
 B(m,0,1.9,-1.65,5.88,3.82,3.25,wall)
 B(m,0,.24,0,5.9,.47,.13,'b86155')
 B(m,0,1.47,.05,2.55,3,.27,'693946')
 B(m,0,1.4,.2,2.26,2.76,.115,color)
 for k in (-1,1):
  B(m,k*.55,1.39,.28,1.01,2.62,.06,color)
  B(m,k*.103,1.4,.36,.075,.34,.11,'ffde84')
  B(m,k*2.12,1.66,.13,1.21,1.45,.19,'482f44')
  B(m,k*2.12,1.68,.23,1.05,1.29,.11,'ffa342')
  for j in [-1,0,1]:B(m,k*2.12+j*.324,1.68,.297,.05,1.34,.08,'813c39')
 B(m,0,3.35,.2,3.74,.71,.32,'b62d35',label(sign,'#fff0ba'))
 B(m,0,3.93,-1.4,6.18,.34,4.12,'b94039')
 B(m,1.6,2.74,.16,.65,.44,.24,'14477b',label(number))
 if not detail:return
 for j in range(15):B(m,(j-7)*.4,3.94,-1.37,.11,.4,4.29,'ed7950')
 for j in range(7):B(m,-1.21,1.32+.14*j,.206,.115,.026,.02,'fffbe1')
 for k in [-1,1]:
  B(m,k*2.4,3.29,.57,.36,.55,.35,'ff4626')
  B(m,k*2.4,3.3,.57,.38,.09,.36,'ffd962')
  B(m,k*2.4,2.91,.57,.052,.25,.06,'ffa039')
  B(m,k*2.53,.33,.73,.72,.61,.7,'b14937')
  for j in range(5):B(m,k*2.53+.11*(j-2),.88,.71,.22,.84+.34*cos(j),.25,['469852','779c37'][j%2],Z=(2-j)*.44)
def street(t,day,up,color):
 B(I,0,-.19,2,45,.35,22,'756a80')
 for j in range(-6,7):
  B(I,1.2*j,-.065,1,1.187,.13,2.78,'c7a69a')
  B(I,j*2,.001,4.7,1,.014,.08,'ffdf94')
 for k in [-1,1]:
  house(T(6*k),wall='8be4ce' if k==1 else 'ff9e7b',number=str(17+2*k),sign='CÀ PHÊ' if k==1 else 'TẠP HÓA',detail=False)
  for j in range(5):
   B(I,k*(j*2+1),3,-5,1.95,8+3*sin(j*4+k),2,'575986' if not day else 'e4af99')
  for j in range(4):B(I,k*3,4.9+.21*j,-.19,.116,.116,1.8,'373449')
 B(I,0,5.1,-.09,18,.04,.044,'272334')
 for j in range(-8,9):B(I,j,4.99,-.09,.134,.19,.14,'ffdc81')
 house(T(0,up,-up*.18,0,0,.054*sin(up)),color)
def shot(i,u,t):
 q=smooth(u);r=smooth(2*u);b=sin(pi*q);w=sin(10*t)
 day=float(i in (2,3,5,6,7,26,27,28,29,30,31,33,34))
 gold='ffb322';blue='1ebbd1'
 if i not in [16,17]:
  street(t,day,5*q if i in (1,12) else 5 if 13<=i<=15 else 0,blue if i in (2,18,19,20,21,22,23,24,25,27,28,29,30,31,32) else gold)
 eye=(1.2-2*q,2.3,7.8-q);target=(0,1.65,1.4)
 if i in (1,2,3):
  if i==1:eye=(-4+4*q,1.2,13-3*q);target=(0,2+3*q,0)
  if i==2:eye=(2-q,2.7,7-3*q);target=(0,1.68,0)
  if i==3:eye=(1-q,2.7,4+q);target=(0,1.68,0)
 elif i==4:
  for j in range(-2,3):
   a=smooth(2*u-.16*(j+2))
   person('o' if j%2 else 'n',j*1.69,1.5,.14,0,'sleep' if a>.3 else 'tired',t,pitch=.53*a,lean=.4*a)
  eye=(-3+6*q,2.7,7.4);target=(eye[0]*.81,1.6,1.5)
 elif i in (5,6,7,26,27,28,29,30,31,32):
  hug=i in (26,30,31)
  f=q if i==30 else 1 if hug else 0
  x=1.04-.225*f
  a=1.3+.16*f
  e={5:'smile',6:'doubt',7:'grin',26:'sleep',27:'smile' if u<.38 else 'worry',28:'sad',29:'sad' if u<.25 else 'smile',30:'cry',31:'joy',32:'happy'}[i]
  oe={5:'smile',6:'doubt',7:'joy',26:'sleep',27:'think',28:'worry',29:'shock',30:'smile' if q<.61 else 'joy',31:'joy',32:'smile'}[i]
  arm=1.15+.27*b if i==29 else 1.44*f if hug else b if i in (6,32) else 0
  measure=2.18*smooth(u*3) if i==5 else 1.36*f if hug else 1.05*b if i==7 else 0
  person('n',-x,1.62+.16*f,a-.44*(1-f),.06*(1-f)-.58*f,e,t,(arm*.95,arm),w*.32*b if i==30 else 0,pitch=-.22+.07*sin(t*5),talk=i in (6,29,32),chalk=i==29)
  person('o',x,1.62-.16*f,-a+.4*(1-f),-.06*(1-f)+.58*f,oe,t,(measure,measure*.94),pitch=.17+.09*sin(t*4),talk=i in (7,28,31),lean=-.034*f,chalk=i==5)
  if i in (6,29):eye=(.42,2.06,5.29-.46*q);target=(-.82,1.86,1.62)
  if i in (7,28):eye=(-.42,2.02,5.2-.78*q);target=(.92,2.12,1.62)
  if i==27:eye=(-1.4+q,2.65,7.7-q)
  if hug:eye=((-2.3 if i==26 else 2.3)*(1-1.6*q),2.7-.98*q,6.6-.48*q);target=(0,1.69,1.62)
 elif i in (8,9,10,11,12,13,14,15):
  if i<14:
   h=1.1*q if i==10 else 1.1 if i in (11,12) else 1.1*(1-r) if i==13 else 0
   e={8:'plan',9:'shock',10:'wink',11:'fear',12:'shock',13:'panic'}[i]
   person('n',-.66,2.24,.35,.35*sin(5*u),e,t,(2.16*b,2.16*b) if i==9 else (2*b,1.7*b) if i==13 else (0,0),y=-h+.22*b,pitch=-.29*q,talk=i in (10,13))
   if i==9:
    for k in [-1,1]:B(I,-.66+k*.24+.2,2.59+.22*b,2.81-k*.087,.16,.44,.035,'ffe396',Y=.35)
   if i>=10:
    B(I,-.66,.58,3,1.99,1.2,.09,'c78640',label('BÁNH BÒ'))
    for k in [-1,1]:B(I,-.66+k*.96,.58,2.18,.09,1.2,1.7,'cd8d4d')
  if i>=11:
   x=4.4-3.2*q if i==11 else 1.2
   person('h',x,1.64,-1.06 if i!=12 else 2.94,-.29,'shock' if i==14 and q<.45 else 'doubt' if i==14 else 'neutral',t,(2.7*r,2.7*r) if i==12 else (.28,1.01*r) if i==15 else (b,b),walk=.85*w if i==11 else 0,y=.33*b if i==14 else 0,talk=i==14,pitch=.52*q if i==15 else -.24)
  if i in (8,9,10,13):eye=(.58-1.1*q,2.64,5.8-.67*q);target=(-.66,2.15-h,2.24)
  if i==11:eye=(x-.9,.39,4.8);target=(x,.54,1.6)
  if i==12:eye=(-3+4*q,1,11);target=(0,2.1+2.9*q,0)
  if i>=14:eye=(-1.1,2.12+2*q*(i==15),5.1);target=(1.2,2.37-1.34*q*(i==15),1.64)
 elif i in (16,17):
  for j in range(-1,2):
   for k in range(-2,3):
    m=T(j*6,k*5,-abs(j)*2)
    house(m,gold if (k+j)%2 else blue,detail=False)
    person('o',j*6,1.4-abs(j)*2,0,.15,'sad',t,y=k*5)
  eye=(4-5*q,12-8*q,18-6*q) if i==16 else (1.6-q,3.2,8-3*q)
  target=(0,1.9,1)
 elif i<=21:
  person('h',.88,1.41,-.77,-.25,'sad' if i>=19 else 'neutral',t,(1.18*b,.55*b),talk=True,pitch=.21)
  person('n',-1,1.67,1.16,.23,'worry' if i<20 else 'sad',t,pitch=-.29)
  if i%2:eye=(.95,2.41,4.89-q*.42);target=(-.97,2,1.67)
  else:eye=(-1.05,2.45,5.18-.6*q);target=(.86,2.24,1.41)
 elif i<=25:
  B(I,-1.46,1.54,.54,1.32,3.08,.22,'b67030')
  B(I,-1.46,1.88,.664,1.23,1.47,.045,'734033',label('NAM|Cháu ngoại mình|Thích bánh bò|Sợ sấm.'))
  B(I,-1.46,.83,.664,1.23,.79,.045,'734033',label('Nếu quên mặt nó|thì đo chiều cao.'))
  if i==22:
   person('n',.2-1.38*q,4.73-3.2*q,-2.72,0,'fear',t,walk=w)
   eye=(1,3.3,9-3*q);target=(-1.2,1.8,2)
  elif i==25:
   person('n',0,1.61,-.49,-.27,'sad' if u<.45 else 'cry',t,pitch=.32*q)
   eye=(-1.75+q,2.07,4.86-.55*q);target=(0,2.01,1.61)
  else:
   y=2.06-.43*q if i==23 else 1.47-.64*q
   eye=(-1.29-.21*q,y,3.26-.22*q);target=(-1.46,y,.6)
 else:
  person('o',.93,1.47,-.92,-.27,'joy',t,(b,1.2*b))
  person('n',-.89,1.47,.8,.38,'grin',t,(1.04*b,1.3*b),pitch=-.21)
  eye=(2.7-3*q,3,9-2*q) if i==33 else (-.31,2.7+1.84*q,7+5*q)
  target=(0,1.96,1)
 return draw(eye,target,day)
