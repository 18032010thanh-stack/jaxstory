from engine import *
from pathlib import Path
@lru_cache(None)
def font(n,b=True):
 return ImageFont.truetype('A/fonts/Montserrat-800.ttf' if b else 'A/fonts/DejaVuSans.ttf',n)
def face(e):
 key='face'+e
 if key in texs:return key
 im=Image.new('RGBA',(512,512));p=ImageDraw.Draw(im)
 ink='#271624'
 def el(x,y,a,b,c=ink):p.ellipse((x-a,y-b,x+a,y+b),c)
 def line(pts,c=ink,w=10):p.line(pts,c,w,joint='curve')
 def arc(x,y,w,h,a,b,th=10):p.arc((x-w,y-h,x+w,y+h),a,b,ink,th)
 for s in [-1,1]:
  x=256+s*87;y=272
  if e in ('happy','laugh','yum','shut') or (e=='wink' and s==-1):
   if e=='shut':arc(x,256,33,26,5,175)
   else:arc(x,282,32,32,190,350,13)
  elif e=='cry' or e=='sad':
   el(x,278,22,34);el(x-6,267,7,9,'white')
   arc(x+32*s,162,72,65,84 if s>0 else 27,153 if s>0 else 96)
   if e=='cry':el(x,307,25,10,'#5dcfff')
  elif e=='panic':
   el(x,y,49,52);el(x,y,44,47,'white');el(x,y,13,17);el(x-3,y-6,4,4,'white')
   arc(x,209,44,35,198,342)
  elif e=='cool':
   el(x,274,21,25);line([(x-s*39,258),(x+s*32,243)],ink,14)
  else:
   el(x,y,26 if e=='wow' else 22,43 if e=='wow' else 34);el(x-6,y-13,7,9,'white')
   if e=='wow':arc(x,214,29,26,205,335)
  if e in ['happy','wink','laugh','yum','smile']:
   el(x+s*26,332,32,12,'#f29485')
 if e in ['sad','cry','shut']:arc(256,416,44,39,205,335,10)
 elif e in ['wow','panic']:el(256,375,26,29);el(256,390,14,7,'#f56a75')
 elif e in ['happy','laugh','wink']:
  p.chord((190,285,322,420),0,180,ink);p.chord((203,320,309,378),0,180,'white');el(256,403,28,11,'#fa577b')
 elif e=='cool':arc(245,338,61,45,3,117,10)
 elif e=='yum':arc(256,326,55,55,17,163,12)
 else:arc(256,318,66,68,23,157,10)
 texture(key,im);return key
def getmesh(key,p):
 vs,ns=[np.array(p[x])*[1,1,-1] for x in ('verts','normals')]
 geo(key,vs,ns,p['uvs'],p['faces'])
for name in ['jax','mom','remy','rosa','dad']:
 d=Path('A/avatars_classic')/name
 j=json.load(open(d/'avatar.json'))
 a=j['accessories'][0];getmesh(name,a)
 im=Image.open(d/a['texture']).convert('RGBA')
 if name=='remy':
  ar=np.array(im);lum=ar[:,:,:3].mean(2);ar[:,:,:3]=np.clip(np.stack([lum*2+167,lum*1.7+37,lum*1.9+104],2),0,255);im=Image.fromarray(ar)
 texture(name,im)
 if name=='jax':
  texture('hoodie',Image.open(d/'body.png'))
  for k,v in j['parts'].items():
   if k!='Head':getmesh(k,v)
def wood():
 rng=np.random.default_rng(183)
 a=np.zeros((512,512))
 for x,y,amp in [(6,120,8),(15,380,7),(8,15,5),(512,512,3)]:
  a+=cv2.resize(rng.normal(size=(y,x)),(512,512),interpolation=2)*amp
 for i in range(0,512,128):
  a[i:i+128]+=rng.uniform(-12,12);a[i]-=55;a[i+1]+=22
  a[i:i+128,int(rng.uniform(0,512))]-=35
 texture('wood',Image.fromarray(np.clip(a[:,:,None]+[211,168,127],0,255).astype('uint8')))
wood()
headshots={}
def screen(name,n=0,mode='stats'):
 key=f'{name}{n}{mode}'
 if key in texs:return key
 im=Image.new('RGB',(540,1040),'#f9ecde');p=ImageDraw.Draw(im)
 red='#ef2218';ink='#140f0d';mut='#665849';pale='#ebe1d6'
 def txt(x,y,s,size,c=ink,b=True,an='lm'):p.text((x,y),str(s),font=font(size,b),anchor=an,fill=c)
 def btn(x,y,w,h,c,r=20):p.rounded_rectangle((x,y,x+w,y+h),r,c)
 def play(x,y,r):
  btn(x-r,y-r*.73,2*r,1.46*r,red,r*.47);p.polygon([(x-r*.24,y-r*.37),(x+r*.36,y),(x-r*.24,y+r*.37)],'white')
 def pic(x,y,r):
  if name in headshots:
   edge=int(2*r)
   thumb=headshots[name].resize((edge,edge),Image.Resampling.LANCZOS)
   mask=Image.new('L',(edge,edge));ImageDraw.Draw(mask).ellipse((0,0,edge-1,edge-1),255)
   im.paste(thumb,(int(x-r),int(y-r)),mask)
   return
  bg,hair={'Jax':('#69b5ff','#ffcf62'),'Mimi':('#ffbfdf','#c70e30'),'Ziggy':('#ffcc3e','#ff6daf')}[name]
  btn(x-r,y-r,r*2,r*2,bg,r)
  rr=.72*r;btn(x-rr,y-rr,rr*2,rr*2,'#ffd1a0',.34*r)
  for s in [-1,1]:btn(x+.28*s*r-r*.07,y-.08*r,.14*r,.24*r,ink,8)
  p.arc((x-.29*r,y+.04*r,x+.29*r,y+.49*r),20,160,ink,max(2,int(r*.066)))
  p.polygon([(x+a*r,y+b*r) for a,b in [(-.87,0),(-.89,-.45),(-.65,-.85),(-.25,-.78),(.1,-1),(.23,-.74),(.7,-.8),(.86,-.29),(.8,-.02),(.41,-.39),(.23,-.19),(-.2,-.4),(-.24,-.21),(-.6,-.37)]],hair)
 def tile(x,y,w,h,i):
  btn(x,y,w,h,['#ffca40','#55bbee','#ff94be'][i],14)
  pic(x+w*.5,y+h*.42,w*.35)
  txt(x+w/2,y+h*.83,['WOW!','JAX','OMG!'][i],int(w*.2),'white',True,'mm')
 txt(32,27,'7:37',18,ink,False);txt(466,27,'58%',18,ink,False)
 if mode in ('live_load','live_result'):
  play(270,159,76)
  txt(270,301,name,78,ink,True,'mm')
  if mode=='live_load':
   p.ellipse((55,354,485,784),outline='#e7ddd4',width=38)
   if n:p.arc((55,354,485,784),-90,-90+3.6*n,red,38)
   txt(270,565,str(n)+'%',131,ink,True,'mm')
   txt(270,885,'Loading...',65,ink,True,'mm')
  else:
   pic(270,465,110)
   txt(270,683,f'{n:,}',82 if n>=1000000 else 94,ink,True,'mm')
   txt(270,809,'Subscribers',65,ink,True,'mm')
   # Keep the subscriber result free of decorative status bars.
 elif mode=='load':
  play(270,354,95);txt(270,486,'Studio',60,ink,True,'mm')
  p.ellipse((171,572,369,770),outline='#e7e4e0',width=21)
  if n:p.arc((171,572,369,770),-90,-90+3.6*n,red,21)
  txt(270,673,str(n)+'%',40,ink,True,'mm')
 elif mode in ['subscribe','ok','drop','following']:
  txt(32,98,'‹   '+name,32);btn(25,154,490,140,'#cfe6ff')
  for i in range(3):pic(148+i*122,224,53 if i==1 else 36)
  pic(94,380,65);txt(185,350,name,43);txt(185,398,'@JaxPlays',24,mut,False)
  txt(185,437,str(n)+' subscriber'+('s' if n!=1 else ''),21,mut,False)
  color={'drop':'#f1203d','following':'#04a55e','ok':pale,'subscribe':'#0d0c0b'}[mode]
  btn(24,484,492,83,color,41)
  txt(270,525,'Subscribe' if mode in ('subscribe','drop') else 'Subscribed',35,ink if mode=='ok' else 'white',True,'mm')
  txt(50,628,'Home     Shorts     Videos',28);btn(172,663,111,5,ink)
  for i in range(3):tile(19+i*171,698,160,285,i)
 else:
  def outline(x,y,w,h):
   p.rounded_rectangle((x,y,x+w,y+h),radius=21,outline='#e6d7c6',width=2)
  def compact(v):
   for divisor,label in [(1000000,'M'),(1000,'K')]:
    if v>=divisor:return ('%.1f'%(v/divisor)).rstrip('0').rstrip('.')+label
   return str(v)
  # Studio dashboard, in the same proportions as the supplied screenshot.
  p.ellipse((28,57,69,98),red);p.polygon(((43,68),(43,87),(59,77)),'white')
  txt(83,78,'Studio',29)
  for x,ch in [(351,'+'),(404,'?')]:
   p.ellipse((x-19,58,x+19,96),outline=ink,width=2);txt(x,77,ch,25,ink,False,'mm')
  pic(492,78,21)
  pic(98,194,72);txt(189,155,name,27,ink,False)
  count=f'{n:,}'
  font_size=72
  while p.textlength(count,font(font_size))>324:font_size-=1
  txt(187,208,count,font_size,red if mode=='bump' else ink)
  txt(190,257,'Total subscribers',20,mut,False)
  if mode=='bump':
   btn(315,178,126,59,red,29);txt(378,207,'+1',38,'white',True,'mm')
  txt(26,325,'Channel analytics',24);txt(411,326,'Last 28 days',15,mut,False)
  for i,(label,v) in enumerate([('Views',compact(n*17)),('Watch time (hours)',compact(round(n*.032,1)))]):
   x=19+257*i;outline(x,362,243,129)
   txt(x+19,398,label,17,mut,False);txt(x+19,451,v,28)
  txt(26,539,'Latest published content',23)
  outline(19,572,500,355)
  thumb=Image.new('RGB',(200,319),'#ffce57');td=ImageDraw.Draw(thumb)
  for y in range(319):td.line((0,y,199,y),fill=(255,203-y//9,114-y//4))
  td.text((100,44),'MY GIANT DONUT!' if n>2 else 'PICKED LAST!',font=font(14),fill='white',anchor='mm',stroke_width=2,stroke_fill=ink)
  if name in headshots:
   shot=headshots[name].resize((244,244),Image.Resampling.LANCZOS)
   thumb.paste(shot,(-22,75))
  im.paste(thumb,(39,590))
  for k,word in enumerate((name+' and the','giant donut') if n>2 else ('When they pick',name+' last')):
   txt(263,614+27*k,word,20,ink,False)
  txt(263,719,'First 2 hours',18,mut,False)
  for k,word in enumerate([compact(n*17)+' views','♡ '+compact(n*2),compact(n//8)+' comments']):
   txt(263,789+24*k,word,18,ink,False)
  p.line((0,946,540,946),'#e6d7c6',2)
  for i,label in enumerate(['Dashboard','Content','Analytics','Community','Earn']):
   x=53+108*i
   p.rounded_rectangle((x-15,959,x+15,990),7,outline=ink,width=2)
   txt(x,1010,label,13,ink,False,'mm')
 texture(key,im);return key
def phone(m,n=0,name='Jax',mode='stats',w=.98):
 m=m@S(w);box(m,1,1.88,.085,'181523');box(m@T(0,0,-.045),.945,1.83,.025,'302e40')
 if mode!='off':flat(m@T(0,0,.044),.932,1.796,screen(name,n,mode))
 else:
  for x in [-.3,-.13]:cyl(m@T(x,.758,-.072)@X(90),.155,.065,.155,'171520')
 return m
def make_donut():
 for k in range(2):
  rows=[]
  for j in range(33):
   row=[]
   for a in np.linspace(0,2*pi,97):
    b=j/32*2*pi
    if k:b=.07+.165*sin(9*a)+.12*sin(13*a)-.55*max(0,sin(7*a))**9+(3.02-.12*sin(9*a))*j/32
    r=.338+.013*k+.008*sin(8*a)
    R=.65+r*cos(b);row.append([R*sin(a),r*sin(b)*.87,R*cos(a),cos(b)*sin(a),sin(b),cos(b)*cos(a),a/(2*pi),b/(2*pi)])
   rows.append(row)
  grid('ring'+str(k),rows)
make_donut()
def donut(m,r,tilt=0,twist=0):
 m=m@X(tilt)@Y(twist)@S(r)
 draw('ring0',m,'e98832');draw('ring1',m,'ff579c')
 rng=random.Random(123)
 for i in range(78):
  a=rng.uniform(0,6.28);b=rng.uniform(.53,2.62)
  q=m@Y(a*57.3)@T(0,.308*sin(b),.65+.354*cos(b))@X(90-b*57.3)@Y(rng.random()*180)
  box(q,.096,.031,.036,rng.choice(['fff6cc','57ebee','fff13e','fd285c','824cff','ffffff']))
