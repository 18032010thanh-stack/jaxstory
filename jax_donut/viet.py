from stage import *
import actors,stage,faces_v2 as v
stage.face=actors.face=v.face
Path('views').mkdir(exist_ok=True)
setup(360)
sheet=Image.new('RGB',(1860,6*296+85),'#191925')
p=ImageDraw.Draw(sheet)
def f(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
p.text((20,16),'JAX   /   31 BIỂU CẢM     •     V2',font=f(38),fill='#ffd5ba')
for i,name in enumerate(v.names):
 camera((0,4.56,0),2.38,0,0,0,.28)
 actor('j',T(0,3,0),i,sit=False)
 a=Image.fromarray(render()).crop((0,176,360,464)).resize((300,240))
 x=6+i%6*310;y=82+i//6*296
 sheet.paste(a,(x,y));p.text((x+6,y+247),v.labels[i],font=f(23))
sheet.save('views/Jax-V2.jpg',quality=96)
import imageio_ffmpeg as ff
import subprocess
setup(720)
texture('pink',Image.open('pink.png'))
def ramp(t,a,b):
 q=clamp((t-a)/(b-a));return q*q*(3-2*q)
def ring(m):
 box(m,.67,.19,.59,'741435')
 box(m@T(0,.105,0),.59,.05,.53,'fff5dc')
 box(m@T(0,.385,-.27)@X(-12),.67,.59,.106,'9c2046')
 box(m@T(0,.389,-.208)@X(-12),.57,.49,.04,'421931')
 for k in range(24):
  ball(m@T(.133*cos(k*pi/12),.247+.133*sin(k*pi/12),.07),.054,.055,.05,'ffc43a')
 draw('ball',m@T(0,.416,.07)@S(.152,.147,.13),'d8ffff','',6)
from boutique import boutique
def shot(t,mode,u):
 def r(a,b):return ramp(t,a,b)
 boutique()
 k=r(1.4,3.05);lift=r(2.86,4.36);yes=r(7.55,8.6)
 theta=pi*k/2
 height=2+cos(theta)+.06*sin(theta)
 yaw=-38-44*r(.25,1.4)
 m=T(2.31,height,0)@Y(yaw)
 def posing(g,mat,*args):
  if g.endswith(' Leg'):
   s=-1 if g.startswith('Left') else 1
   hip=m@T(s*.5,-1,0)
   ang=-90*k if s<0 else 0
   thigh=hip@X(ang)
   knee=thigh@T(0,-1,0)
   shin=knee@X(90*k)
   if s>0:shin=T(0,.5*k,0)@shin
   box(thigh@T(0,-.47,0),.99,1.06,1,'23253a')
   box(shin if s>0 else knee,.99,.98,.98,'23253a')
   box(shin@T(0,-.42,0),.99,.86,.99,'23253a')
   box(shin@T(0,-.84,.05),1,.32,1.1,'f8efeb')
   return
  draw(g,mat,*args)
 actors.draw=posing
 arm=m@T(1.5,.58,0)@X(-21-46*lift)@T(0,-.58,0)
 actors.actor('lead_m',m,(17 if t<3 else 1 if t<8.2 else 11,-1,1.16<t<1.26 or 5.35<t<5.45),turn=26-9*k,nod=8*sin(t*3)*(1-k)-18*k+5*sin(t*6)*yes,arms=(9-15*k,0),sit=False,arm_pose={1:arm})
 actors.draw=draw
 prop=arm@T(0,-1.12,.52)@X(21+46*lift)@Y(-yaw)
 ring(prop)
 turn=r(.6,1.8)
 female=T(-2.35+.60*yes,3,0)@Y(19+41*turn)
 e=1 if t<1.7 else 25 if t<3.25 else 21 if t<5.94 else 2 if t<7.7 else 11 if t<8.65 else 4
 actors.actor('lead_f',female,(e,1,.74<t<.85 or 3.14<t<3.24 or 5.87<t<5.97),turn=16+6*sin(2*t)-13*r(3,4.7),nod=23*k-9*r(5.8,7)+13*sin(pi*yes)+3*sin(t*3),roll=-7*turn+6*yes,arms=(6+29*r(3.4,4.3)+35*yes,10+29*r(3.7,4.6)+18*yes),sit=False)
 if mode=='C':
  camera((0,4.61-.67*u,0),9.96-1.12*u,6-10*u,3,1+3*u,.46)
 elif mode=='B':
  camera((0,4.78-1.19*u,0),10.28-1.95*u,-14+29*u,4,-1+3*u,.49)
 elif t<3.6:
  camera((0,4.65-1.04*k,0),10.6-2.4*r(0,3.6),12-19*r(0,3.6),1,0,.54)
 elif t<5.25:
  camera(tuple(prop[:3,3]+[0,.28,0]),2.05-.72*r(3.6,5.25),-21+35*r(3.6,5.25),15,0,.31)
 elif t<6.95:
  camera((-2.35,4.53,0),3.28-.69*r(5.25,6.95),23+12*r(5.25,6.95),-4,0,.36)
 elif t<7.95:
  camera((2.31,3.53,0),2.93,-6+7*r(6.95,7.95),6,0,.33)
 else:
  camera((0,4.06,.48),8.95+.85*r(7.95,11),-11+30*r(7.95,11),1,0,.51)
 return render()
for mode,n in [('A',330),('B',114),('C',69)]:
 print(mode,n,flush=True)
 proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-loglevel','error','-f','rawvideo','-s','720x1280','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-movflags','faststart',f'views/{mode}.mp4'],stdin=subprocess.PIPE)
 grid=Image.new('RGB',(6*198,352*2))
 sample=list(np.linspace(0,n-1,12).astype(int))
 for j in range(n):
  u=j/(n-1)
  a=shot(u*329/30,mode,u)
  proc.stdin.write(a.tobytes())
  if j in sample:
   idx=sample.index(j)
   grid.paste(Image.fromarray(a).resize((198,352)),(idx%6*198,idx//6*352))
  if mode=='C' and j==34:Image.fromarray(a).save('views/poster.jpg',quality=97)
 proc.stdin.close();assert proc.wait()==0
 grid.save('views/'+mode+'.jpg',quality=94)
