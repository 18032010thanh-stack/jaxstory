from art import *
def clamp(x):return max(0,min(1,x))
def ease(x):
 x=clamp(x);return x*x*(3-2*x)
def pop(x):
 x=clamp(x);return 1-(1-x)**2*(1-3.3*x)
def family_arm(m,shirt):
 box(m@T(0,.219,0),.991,1.56,.992,shirt)
 box(m@T(0,-.781,0),.98,.438,.98,'ffd1ac')
 box(m@T(0,-.53,0),1.005,.107,1.005,'faf0e1')
guest_cast={}
# Set once by each isolated production worker. Historical specs leave this off.
cast_profile=None
def select_cast(profile):
 global cast_profile
 if profile not in (None,'jax20_ai1'):raise ValueError('Unknown cast profile')
 cast_profile=profile
foot_probe=None
def actor(who,m,e='smile',turn=0,nod=0,roll=0,arms=(0,0),out=(0,0),sit=True,tear=0,leg=0,fold=0,reach=0,arm_pose=None,kneel=None):
 if cast_profile=='jax20_ai1' and who in ('a','b','father_new','lead_m','lead_f'):
  from library.jax20 import actor as current_actor
  return current_actor(who,m,e,turn,nod,roll,arms,out,sit,tear,leg,fold,reach,arm_pose,kneel)
 skin='ffd1ac'
 shirt,pants,hair=guest_cast[who][:3] if who in guest_cast else {'j':('167dff','2c3447','jax'),'a':('0abc73','212036','mom'),'b':('ffbc1d','ea3b4d','remy'),'m':('c38bec','5e448e','rosa'),'d':('9c3144','263b5d','dad')}[who]
 def part(k,m):draw(k,m,'ffffff','hoodie')
 if who=='j':part('Torso',m)
 else:
  box(m,1.995,2,1,shirt)
  if who=='b' or who=='a':
   for s in [-1,1]:
    box(m@T(s*.247,.592,.512)@Z(s*6),.036,.72,.036,'fef3de')
    box(m@T(s*.27,.24,.523),.061,.108,.05,'ffdb71')
   box(m@T(0,-.50,.51),1.27,.54,.055,'eda214' if who=='b' else '009568')
  if who=='m':
   for s in [-1,1]:box(m@T(s*.292,.806,.521)@Z(s*34),.49,.38,.04,'fffaf5')
  if who=='d':
   for j in range(-2,3):box(m@T(0,.38*j,.51),2,.058,.021,'461935');box(m@T(.38*j,0,.51),.075,2,.022,'541732')
 for i,s in enumerate([-1,1]):
  l=m@T(s*.5,-1,0)@X(-leg*s+(-87*float(sit)))@T(0,-1,0)
  a=m@T(s*1.5,.58,0)@Z(s*out[i])@X(-arms[i])@T(0,-.58,0)
  if fold:a=m@T(s*(1.5-.15*fold),.58-.35*fold+s*.12*fold,1.04*fold)@Y(-s*fold*76)@X(-arms[i])@T(0,-.58,0)
  if arm_pose and i in arm_pose:a=arm_pose[i]
  if kneel is not None:l=kneel@T(s*.5,.51,-.92)@X(90)
  if foot_probe is not None and not sit and kneel is None and m[1,1]>.82 and abs(leg)<3:
   foot_probe((l@T(0,-1,0))[:3,3])
  side='Left' if i==0 else 'Right'
  if sit:l=l@S(1,1-.42*float(sit),1)@T(0,.63*float(sit),0)
  if who=='j':part(side+' Leg',l);part(side+' Arm',a)
  else:
   box(l@T(0,.18,0),.989,1.64,.99,pants);box(l@T(0,-.80,.03),.995,.4,1.08,'fff8ee')
   if reach and i==1:
    a=m@T(1.5-.10*reach,.58,.65*reach)@Y(-31*reach)@X(-90-9*reach)@T(0,-.58,0)
   family_arm(a,shirt)
 h=m@T(0,1.5 if who=='j' else 1.60,0)@Y(turn)@X(nod)@Z(roll)
 draw('head',h@S(.907 if who=='j' else 1),skin,face(e),3)
 size={'remy':1.02,'mom':1.08,'rosa':1.075,'dad':1.12}
 if who=='j':draw('jax',h,'ffffff','jax')
 else:draw(hair,h@T(0,.073 if who!='b' else .12,0)@S(size.get(hair,1.03)),'ffffff',hair)
 if who=='a':
  ball(h@T(0,.658,-.075),1.73,1.08,1.68,'ef2435')
  cyl(h@T(0,.61,-.7),1.64,.105,1.12,'bc1d2c')
  ball(h@T(0,1.196,-.105),.176,.12,.176,'9e1022')
 if who=='b' or who=='d':
  for s in [-1,1]:
   o=h@T(s*.294,-.043,.681)@Y(10*s)
   if who=='b':
    box(o,.605,.347,.076,'fff7ec');box(o@T(0,0,.045),.493,.237,.036,'f42a41' if s<0 else '177cff')
    box(o@T(-.129,.025,.067)@Z(-26),.042,.171,.012,'ffe4dc')
   else:
    for i in range(22):box(o@Z(i*360/22)@T(0,.262,0),.09,.035,.04,'361d27')
  box(h@T(0,-.04,.704),.125,.041,.057,'fff7ec' if who=='b' else '361d27')
 if who in guest_cast:guest_cast[who][3](m,h)
 if tear:
  for s in [-1,1]:
   z=h@S(.907)@Y(s*21.4)@T(0,-.135,.671)
   f=.425*clamp(tear*3)
   ball(z@T(0,-f*.48,.014),.068,f+.02,.054,'4acfff')
   ball(z@T(0,-f-.032-(tear*1.6+(s+1)*.23)%1*.48,.012),.101,.155,.095,'59d8ff')
 return h
def school(clear=False,overhead=False):
 room(False,overhead)
 box(T(0,4.42,-5.28),13,4.84,.23,'88563a')
 box(T(0,4.42,-5.13),12.68,4.51,.12,'135354')
 box(T(0,5.65,-5.00),8.83,1.91,.14,'9b653e')
 box(T(0,5.65,-4.92),8.56,1.69,.055,'ce956e')
 for i,c in enumerate(['e86472','ffcf43','6aa0ec','d690e5','71dcb7','fff376','df666b']):
  q=T(-3.58+i*1.19,5.64,-4.872)@Z(5*sin(i*3.7))
  box(q,.83,1.04,.035,c);ball(q@T(0,.44,.04),.078,.078,.078,'ec2849')
 for x in [-5.9,5.9]:
  for i,c in enumerate(['ffcb4a','eb785d','669bfb']):box(T(x,3.3+i*1.15,-5.02)@Z(6*i-6),.69,.89,.032,c)
 box(T(0,2.12,-4.94),12.91,.11,.38,'d49e68')
 for x in [-1,2.5,3.4]:box(T(x,2.24,-4.9),.41,.102,.09,'fff9df')
 if overhead:
  for x in [-3.85,3.85]:desk(x,9.45)
  return
 for x in [-6,0,6]:
  for z in [2,7.2]:
   if x==0 and (clear or z==7.2):continue
   desk(x,z);chair(x,z-2)
 for x in [-5.8,5.8]:desk(x,-2.55)
def room(home,overhead=False,fan=True):
 for j in range(7):box(T(0,-.09,j*3.6-5.2),25,.18,3.6,'fff1dc','parquet',-6,False)
 box(T(0,5,-5.7),25,11,.37,'fff0db' if not home else 'fff2dd','wall',-7,False)
 box(T(0,1.77,-5.46),25,3.56,.18,'68b6b4' if not home else 'bb8561','oak',2,False)
 for s in [-1,1]:
  box(T(11*s,5,0),.3,11,31,'ffe7c9','wall',-7,False)
  for z in [-2,3,8]:
   box(T(10.81*s,4.5,z),.24,5,4.41,'ffffff','',0,False)
   for i in [-1,1]:box(T(10.69*s,4.5,z+1.04*i),.09,4.62,1.92,'97ddff','',1,False)
 if overhead:return
 box(T(0,9.8,0),25,.1,30,'fff4de','',0,False)
 from props_cc import place
 for x in (-9,-3,3,9):
  box(T(x,9.51,2),.25,.46,15,'b07953','oak',2,False)
 for y,h,w in [(3.55,.19,.29),(.2,.39,.32),(9.39,.43,.57),(9.06,.13,.41)]:
  box(T(0,y,-5.28),22,h,w,'f4c993','oak',2,False)
 for x in range(-10,11):
  box(T(x,1.79,-5.31),.058,3.32,.09,'945634','oak',2,False)
 if fan:place('ceiling_fan',T(0,9.73,-1.8),width=5.25,top=True)
 for x in (-5.5,5.5):
  place('modern_ceiling_lamp_01',T(x,9.7,-2.7),height=2.25,top=True)
  cyl(T(x,7.43,-2.7),.64,.07,.64,'fff4b0')
def desk(x,z):
 box(T(x,2.40,z),4.83,.24,2.79,'fff1d5','wood',2)
 box(T(x,2.14,z),4.45,.38,2.46,'566781')
 for s in [-2,2]:
  for r in [-1,1]:box(T(x+s,1.01,z+r),.147,2.09,.156,'385168')
def chair(x,z):
 box(T(x,1.35,z),2.29,.21,1.64,'2778ca')
 box(T(x,2.37,z-.72),2.29,1.92,.2,'1861b1')
 for s in [-1,1]:
  for r in [-.57,.57]:box(T(x+s,.68,z+r),.127,1.34,.15,'334863')
def kitchen():
 room(True)
 for i in range(6):
  for j in range(19):box(T(-11+1.24*j+.62*(i%2),3.48+i*.44,-5.33),1.19,.392,.1,['bd5943','b34b33','c66043','9b402e','ce7255'][(i*i+7*j+j*i)%5],'',0,False)
 box(T(0,1.48,-4.35),21,2.96,1.85,'623b31')
 box(T(0,3,-4.36),21,.23,2.18,'ffdbad','wood',2)
 for x in [-6,-3,0,3,6]:box(T(x,1.5,-3.385),2.87,2.64,.13,'a46c48');box(T(x,2.25,-3.28),1,.09,.12,'ffd898')
 box(T(0,6.67,-5.18),4.46,4.06,.24,'fff6dd')
 for i in [-1,1]:
  box(T(i*1.038,6.67,-5.0),1.935,3.72,.11,'202c63','',1)
  for j in range(10):ball(T(i*(.35+.139*j),5.34+2.6*((j*7)%13)/13,-4.91),.041,.041,.045,'ffffff')
  for y in [4.64,6.71]:
   box(T(i*5.33,y,-4.93),5.39,.145,1.03,'653c2c')
   for j in range(12):
    h=.65+(j**3%7)*.11
    box(T(i*(3.03+j*.39),y+.09+h/2,-4.931),.336,h,.544,['fcaa33','c68055','8296b8','eee6cd','b84b42'][j%5])
 for x in [-3.94,0,3.94]:chair(x,0)
 for z in (1.96,4.7):box(T(0,2.37,z),16,.30,2.74,'d49973','wood',2)
 for x in [-6,6]:box(T(x,1.19,2),.58,2.37,.62,'6a3926')
