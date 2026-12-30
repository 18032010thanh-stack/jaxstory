"""Author new source-informed six-face clothing tiles from drawing/noise, not
copied source-video pixels. Every original R6 mesh/UV remains unchanged."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,math
D=Path(__file__).resolve().parent/'revision_E4';D.mkdir(exist_ok=True)
N=448;Y,X=np.mgrid[:N,:N];rng=np.random.default_rng(30112)
def smooth(w,h):
 ar=Image.fromarray(rng.integers(0,255,(h,w),dtype=np.uint8),'L').resize((N,N),Image.Resampling.BICUBIC);return np.asarray(ar)/127.5-1
def base(c,amp=4,fold=6,kind='cloth'):
 g=smooth(73,88)*amp+smooth(12,16)*fold+smooth(4,9)*fold+1.5*np.sin(Y*.83+X*.14)+rng.normal(0,.85,(N,N))
 if kind=='knit':g+=3.5*np.sin(X*.58)+1.8*np.cos(Y*1.56+np.sin(X*.58)*1.7)+1.2*np.sin(Y*.38)
 return Image.fromarray(np.uint8(np.clip(np.array(c)[None,None,:]+g[...,None],0,255)))
def path(d,pts,col,w=2):d.line([(round(x*N),round(y*N)) for x,y in pts],fill=col,width=w,joint='curve')
def poly(d,pts,col):d.polygon([(round(x*N),round(y*N)) for x,y in pts],fill=col)
def rect(d,box,col):d.rectangle(tuple(round(x*N) for x in box),fill=col)
def ellipse(d,box,col,outline=None,w=1):d.ellipse(tuple(round(x*N) for x in box),fill=col,outline=outline,width=w)
def folds(d,c,h,side=False):
 for i in range(5):
  y=.28+i*.13;side0=(i%2)*.44+.04
  path(d,[(side0,y),(side0+.13,y+.015),(side0+.22,y+.04),(side0+.30,y+.022)],c,2)
  path(d,[(side0+.01,y-.012),(side0+.12,y+.002),(side0+.20,y+.024)],h,2)
def chain(d,start,end,n=11,arc=.07,scale=.043):
 # Coherent curved metallic chain; links overlap neighbor silhouettes along
 # one continuous path, not detached white decorative dashes.
 pts=[]
 for j in range(n):
  t=j/(n-1);x=start[0]+(end[0]-start[0])*t;y=start[1]+(end[1]-start[1])*t+arc*math.sin(math.pi*t);pts.append((x,y))
 path(d,pts,(71,69,65),7)
 for j,(x,y) in enumerate(pts):
  w=scale*(1.12 if j%2 else .78);h=scale*(.48 if j%2 else .68)
  ellipse(d,(x-w,y-h,x+w,y+h),(32,32,31),(82,82,81),7)
  ellipse(d,(x-w,y-h,x+w,y+h),None,(204,205,199),4)
  path(d,[(x-w*.67,y-h*.55),(x-w*.15,y-h*.86),(x+w*.51,y-h*.38)],(245,240,221),3)
def torn(d,cx,cy,w,h,seed=0):
 rr=np.random.default_rng(seed);pts=[]
 for i in range(30):
  t=i*2*math.pi/30;s=rr.uniform(.86,1.12);pts.append((cx+math.cos(t)*w*.50*s,cy+math.sin(t)*h*.5*s))
 poly(d,[(x+.008,y+.008) for x,y in pts],(46,44,42));poly(d,pts,(229,220,205))
 for k in range(32):
  t=(k/32-.5)*2;hh=math.sqrt(max(0,1-t*t));yy=cy+t*h*.46;lo=cx-w*.47*hh;hi=cx+w*.47*hh
  path(d,[(lo+rr.uniform(-.006,.012),yy),(hi+rr.uniform(-.014,.009),yy+rr.uniform(-.004,.006))],(254,246,229) if k%5 else (154,146,132),2)
 for i in range(12):
  x=cx+rr.uniform(-.4,.4)*w;y=cy+h*.48;path(d,[(x,y),(x+rr.uniform(-.014,.014),y+rr.uniform(.004,.026))],(217,211,196),2)
def paw(im):
 # Individual dense furry ring highlights distinguish source gold paw motif;
 # irregular authored shallow contour and many strand tips, not blurry circles.
 d=ImageDraw.Draw(im);centers=[(.26,.38,.114,.12),(.40,.24,.108,.121),(.60,.24,.108,.121),(.74,.38,.114,.119),(.34,.65,.116,.12),(.66,.65,.116,.12),(.50,.52,.19,.17)]
 for idx,(cx,cy,w,h) in enumerate(centers):
  rr=np.random.default_rng(902+idx)
  for k in range(28,0,-1):
   t=k/28;col=tuple(int(a+(1-t)*(z-a)) for a,z in zip((129,86,54),(255,230,191)))
   pts=[]
   for j in range(45):
    a=j*2*math.pi/45;s=1+.04*math.sin(j*2.9+idx)
    pts.append((cx+w*t*math.cos(a)*s,cy+h*t*math.sin(a)*s))
   poly(d,pts,col)
  for j in range(195):
   a=rr.uniform(0,2*math.pi);t=rr.uniform(.55,1);x=cx+w*t*math.cos(a);y=cy+h*t*math.sin(a)
   col=(207+int(rr.integers(0,40)),170+int(rr.integers(0,42)),124+int(rr.integers(0,45))) if t<.83 else (178+int(rr.integers(0,25)),130+int(rr.integers(0,28)),89+int(rr.integers(0,20)))
   path(d,[(x,y),(x+w*.11*math.cos(a),y+h*.11*math.sin(a))],col,1)
 d.arc((int(.48*N),int(.66*N),int(.67*N),int(.82*N)),55,215,fill=(191,135,86),width=11)
def distressed(im,seed,spots):
 d=ImageDraw.Draw(im);rr=np.random.default_rng(seed)
 for cx,cy,w,h in spots:
  for _ in range(98):
   a=rr.uniform(0,2*math.pi);r=rr.random()**.7;x=cx+w*r*math.cos(a);y=cy+h*r*math.sin(a)
   v=int(rr.integers(28,65));s=rr.uniform(.002,.013)
   ellipse(d,(x-s,y-s*.8,x+s,y+s*.8),(v,v-2,v-5))
def tile(role,zone,i,side):
 front=i==0
 if role=='AP01':
  t=base((197,17,22) if i in (0,2,3) else (168,13,17),3,7);d=ImageDraw.Draw(t)
  folds(d,(110,9,15),(223,44,43))
  if zone=='torso':
   if front:
    # bright track jacket, zipped placket, collar, black slant pocket openings and fine ribbed bottom.
    path(d,[(.5,0),(.5,.91)],(62,12,14),9);path(d,[(.493,.02),(.493,.91)],(159,147,130),3)
    poly(d,[(.19,0),(.44,0),(.50,.13),(.37,.21)],(112,11,16));poly(d,[(.78,0),(.56,0),(.50,.13),(.65,.20)],(112,11,16))
    path(d,[(.18,.0),(.33,.06),(.37,.21)],(231,67,62),4);path(d,[(.82,0),(.67,.06),(.65,.20)],(231,67,62),4)
    for q in (-1,1):
     x=.5+q*.31;path(d,[(x,.64),(x-q*.065,.85)],(42,15,18),13);path(d,[(x-q*.020,.63),(x-q*.084,.83)],(241,83,70),3)
    path(d,[(.17,.10),(.24,.10),(.27,.12),(.30,.10)],(245,239,219),4)
    d.polygon([(int(.73*N),int(.11*N)),(int(.78*N),int(.095*N)),(int(.81*N),int(.12*N))],fill=(249,232,208))
   rect(d,(0,.91,1,1),(79,13,14))
   for y in range(int(.91*N),N,4):d.line((0,y,N,y),fill=(107,20,19),width=1)
  elif zone=='arm':
   if i in (0,2,3):
    # source white triple piping travels outside sleeve; front one tiny stitch.
    for x in [.055,.083,.111]:path(d,[(x,.18),(x,.94)],(231,224,204),3)
    if i==0:
     for yy in [.055,.080,.105]:path(d,[(.01,yy),(.98,yy)],(247,236,216),4)
    rect(d,(0,.91,1,.99),(111,12,16))
   if i==5:rect(d,(0,0,1,1),(205,144,83))
  else:
   if front:
    path(d,[(.06,.15),(.13,.20),(.19,.26)],(87,12,14),4);path(d,[(.97,.12),(.87,.20),(.84,.34)],(96,12,16),3)
    # white small track insignia, not a copied branded logo
    x=.18 if side=='L' else .68
    path(d,[(x,.17),(x+.045,.15),(x+.09,.19)],(239,231,212),4)
    path(d,[(x+.015,.20),(x+.055,.205)],(242,231,214),3)
   if i in (0,2,3):
    for x in [.045,.073,.1]:path(d,[(x,.12),(x,.77)],(221,210,193),3)
   rect(d,(0,.77,1,1),(245,239,220));rect(d,(0,.77,1,.82),(174,170,157));path(d,[(.02,.89),(.98,.89)],(215,211,199),3)
   if front:
    rect(d,(.3,.8,.71,.87),(173,174,164))
    for y in [.817,.84,.864]:path(d,[(.35,y),(.65,y)],(246,242,223),3)
  return t
 if role=='AP02':
  t=base((14,13,14) if zone=='torso' else (18,17,17),4,6);d=ImageDraw.Draw(t)
  if zone=='torso':
   if front:
    paw(t);d=ImageDraw.Draw(t)
    rect(d,(0,.875,1,.965),(17,15,16))
    path(d,[(0,.885),(1,.885)],(159,153,144),3);path(d,[(0,.963),(1,.963)],(86,85,83),3)
    ellipse(d,(.40,.884,.58,.97),(189,184,172),(229,226,213),3);ellipse(d,(.43,.90,.56,.956),(27,25,24));path(d,[(.47,.926),(.58,.926)],(247,241,222),4)
    for j in range(13):
     x=.03+j*.076;ellipse(d,(x,.907,x+.025,.929),(132,127,120),(211,207,192),1)
   else:folds(d,(7,7,8),(35,32,31))
  elif zone=='arm':
   if i in (0,1,2,3):rect(d,(0,.35,1,1),(246,224,174));path(d,[(0,.34),(1,.34)],(13,13,14),4)
   if i==5:rect(d,(0,0,1,1),(246,224,174))
   if i==4:distressed(t,31,[(.26,.22,.17,.13)])
  else:
   if front:
    path(d,[(.13,.01),(.07,.11),(.11,.28)],(132,125,110),3);path(d,[(.85,.01),(.91,.11),(.88,.32)],(126,122,113),3)
    chain(d,(.04,.055),(.92,.19),11,.10,.046)
    if side=='L':chain(d,(.05,.12),(.66,.065),8,.048,.040)
    if side=='L':torn(d,.40,.51,.38,.37,16);path(d,[(.13,.69),(.23,.74),(.36,.73)],(184,180,171),4)
    else:
     torn(d,.26,.33,.15,.11,25);path(d,[(.09,.56),(.19,.61),(.32,.60)],(191,183,166),3)
    path(d,[(.18,.83),(.35,.86),(.48,.84)],(157,149,139),4)
    path(d,[(.63,.82),(.72,.87),(.89,.85)],(206,197,180),4)
   if i in (2,3):chain(d,(.05,.04),(.88,.23),10,.07,.044)
   rect(d,(0,.91,1,1),(20,21,22));path(d,[(.06,.94),(.93,.94)],(69,71,68),3)
  return t
 if role=='AP03':
  if zone in ('arm','torso'):
   # evenly spaced bold two-direction red/black check weave, source bright red
   k=5;yd=(Y//(N//(6 if zone=='arm' else k)))%2;xd=(X//(N//(3 if zone=='arm' else k)))%2
   grid=(yd+xd)%2;col=np.array([(222,17,22),(35,13,19)])
   g=smooth(80,95)*4+smooth(12,15)*9+1.8*np.sin(X*.7+Y*.6)
   t=Image.fromarray(np.uint8(np.clip(col[grid]+g[...,None],0,255)));d=ImageDraw.Draw(t)
   if zone=='torso' and front:
    poly(d,[(.34,0),(.64,0),(.67,.99),(.30,.99)],(17,16,17))
    path(d,[(.33,.02),(.30,.95)],(234,47,46),6);path(d,[(.65,.02),(.67,.95)],(212,36,41),6)
    for j in range(6):
     y=.1+j*.142;ellipse(d,(.66,y,.68,y+.020),(56,38,35),(225,125,90),1)
    path(d,[(.07,.26),(.29,.26)],(100,13,20),4)
   if zone=='arm':
    if i in (0,1,2,3):rect(d,(0,.92,1,1),(239,200,151))
    if i==5:rect(d,(0,0,1,1),(239,200,151))
  else:
   t=base((165,177,181),9,15);d=ImageDraw.Draw(t)
   if front:
    path(d,[(.08,.12),(.25,.14),(.31,.25)],(85,100,112),5);path(d,[(.88,.12),(.71,.15),(.65,.24)],(105,115,126),4)
    path(d,[(.47,.01),(.47,.76)],(107,120,126),4);path(d,[(.48,.02),(.48,.78)],(212,210,191),2)
    for j,(x,y,ww,hh) in enumerate([(0.27,.19,.40,.17),(.38,.37,.42,.11),(.39,.60,.28,.10)] if side=='L' else [(.58,.29,.27,.07),(.67,.64,.22,.08)]):torn(d,x,y,ww,hh,82+j+(side=='R')*10)
    if side=='R':
     path(d,[(.67,.30),(.69,.45),(.70,.56)],(39,48,51),6);path(d,[(.32,.68),(.32,.84)],(42,49,51),5)
    folds(d,(116,127,136),(197,207,200))
   rect(d,(0,.88,1,1),(149,88,46));path(d,[(.03,.91),(.97,.91)],(87,53,27),2)
  return t
 if role=='SON':
  t=base((11,10,11) if zone!='legs' else (16,15,15),5,5);d=ImageDraw.Draw(t)
  if zone!='legs':distressed(t,64+i,[(.18,.07,.17,.15),(.83,.24,.13,.18),(.22,.53,.095,.15),(.82,.82,.12,.15)]);d=ImageDraw.Draw(t)
  if zone=='torso' and front:
   path(d,[(.50,.05),(.50,1)],(218,213,203),5);path(d,[(.49,.05),(.49,1)],(103,99,90),2)
   for y in np.linspace(.09,.95,36):path(d,[(.485,y),(.515,y)],(243,234,222),2)
   path(d,[(.31,.00),(.43,.12),(.49,.06)],(52,47,43),4);path(d,[(.69,.00),(.57,.12),(.51,.06)],(51,47,44),4)
   for si in (-1,1):path(d,[(.5+si*.30,.66),(.5+si*.21,.82)],(61,57,52),4)
  if zone=='arm':
   # source black long sleeve and broad stock bare palm
   if i==5:rect(d,(0,0,1,1),(245,220,166))
   if i in (0,1,2,3):rect(d,(0,.87,1,1),(244,220,166))
  return t
 if role=='MOM':
  if zone=='legs':
   t=base((249,243,224),2,3,'knit');d=ImageDraw.Draw(t)
   if i in (0,1,2,3):rect(d,(0,.29,1,.68),(246,221,176))
   path(d,[(0,.285),(1,.285)],(225,220,202),3)
   for y in [.72,.75,.79,.83]:path(d,[(0,y),(1,y)],(227,224,207),3)
   rect(d,(0,.94,1,1),(74,194,226));return t
  t=base((182,226,218),4,6,'knit');d=ImageDraw.Draw(t)
  if zone=='torso' and front:
   ellipse(d,(.252,-.18,.503,.29),(255,251,239));ellipse(d,(.497,-.18,.747,.29),(255,251,239));ellipse(d,(.352,-.19,.648,.135),(248,226,172))
   path(d,[(.30,.16),(.40,.26),(.50,.19)],(231,230,219),2);path(d,[(.70,.16),(.60,.26),(.50,.19)],(231,230,219),2)
  if zone=='arm':
   if i in (0,1,2,3):rect(d,(0,.93,1,1),(245,220,176))
   if i==5:rect(d,(0,0,1,1),(245,220,176))
  return t
 raise ValueError(role)
for role in ['AP01','AP02','AP03','SON','MOM']:
 for zone in ['torso','arm','legs']:
  sides=('L','R') if zone=='legs' and role in ('AP01','AP02','AP03') else ('X',)
  for side in sides:
   out=Image.new('RGB',(3*N,2*N))
   for i in range(6):
    t=tile(role,zone,i,side);out.paste(t,(i%3*N,i//3*N))
   out.save(D/f'{role}_{zone}_{side}.png')
print('Authored new texture files',len(list(D.glob('*.png'))))
