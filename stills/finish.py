import os,math,random,json,zipfile
assert os.environ.get('GITHUB_ACTIONS')=='true'
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter,ImageChops
from math import sin,cos,pi
import numpy as np,subprocess
def clean(pic,height=1920):
 arr=np.asarray(pic).astype('<f4')/255
 w,h=pic.size
 with open('out/rgb.pfm','wb') as f:
  f.write(('PF\n%d %d\n-1.0\n'%(w,h)).encode())
  arr[::-1].tofile(f)
 subprocess.run(['/tmp/oidn/bin/oidnDenoise','-d','cpu','--ldr','out/rgb.pfm','--srgb','-o','out/n.pfm'],check=True,stdout=subprocess.DEVNULL)
 with open('out/n.pfm','rb') as f:
  for _ in range(3):f.readline()
  a=np.fromfile(f,dtype='<f4').reshape(h,w,3)[::-1]
 return Image.fromarray(np.clip(255*(a*.94+arr*.06)+.5,0,255).astype('uint8')).resize((1080,height),Image.Resampling.LANCZOS)
def font(n):return ImageFont.truetype('input/Montserrat-900.ttf',int(n))
def title(x,y,s,size,cap,fill='white'):
 f=font(size)
 while f.getlength(s)>cap:
  size-=1;f=font(size)
 sw=int(size*.107)
 sh=Image.new('RGBA',im.size)
 ImageDraw.Draw(sh).text((x,y+8),s,anchor='mm',font=f,fill='#0e091d',stroke_width=sw+3,stroke_fill='#0e091d')
 im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
 d.text((x,y),s,anchor='mm',font=f,fill=fill,stroke_width=sw,stroke_fill='#0c0813')
def star(x,y,r):
 p=[(x+sin(t*pi/4)*r*(.24 if t%2 else 1),y+cos(t*pi/4)*r*(.24 if t%2 else 1)) for t in range(8)]
 d.polygon(p,'#ffce31')
 d.polygon([(x+(a-x)*.65,y+(b-y)*.65) for a,b in p],'white')
def particles(n):
 for _ in range(n):
  x=random.choice([random.randint(-10,230),random.randint(850,1100)])
  y=random.randint(240,1880)
  s=random.uniform(6,18);a=random.random()*pi
  col=random.choice(['#ffda23','#38e9ff','#ff385c','#925eff','#ff8a22'])
  d.polygon([(x+s*u*cos(a)-s*v*sin(a),y+s*u*sin(a)+s*v*cos(a)) for u,v in [(-1,-.45),(-1,.45),(1,.45),(1,-.45)]],col)
def streak(x,y,r1,r2,a,c='white',w=8):
 d.polygon([(x+cos(a)*r2,y+sin(a)*r2),(x+cos(a)*r1-w*sin(a),y+sin(a)*r1+w*cos(a)),(x+cos(a)*r1+w*sin(a),y+sin(a)*r1-w*cos(a))],c)
def halves(i):
 global im,d
 top=[]
 for frame in {5:(235,544),6:(626,637),7:(655,691)}[i]:
  pos=json.loads(Path('out/F'+str(frame)+'.json').read_text())
  im=clean(Image.open('out/F'+str(frame)+'.png').convert('RGB'),960)
  im=ImageEnhance.Color(im).enhance(1.21)
  im=ImageEnhance.Contrast(im).enhance(1.06).convert('RGBA')
  d=ImageDraw.Draw(im)
  if frame<642:
   x,y=pos['preview'];y//=2
   w=167 if frame==235 else 150;h=int(w*.62)
   mini=im.resize((w,h),Image.Resampling.LANCZOS)
   im.alpha_composite(mini,(x-w//2,y-h//2))
   d.ellipse((x-w//2+6,y-h//2+6,x-w//2+16,y-h//2+16),fill='#ff0025')
   sy=60 if len(top) else 82
   if frame!=637:
    d.ellipse((64,sy-15,94,sy+15),'#ff1435')
    title(165,sy,'REC',47,114)
   if frame==544:
    x,y=pos['jax'];y//=2
    for a in [-2.65,-2.37,-1.86,-1.43,-1.04,-.65,-.2]:
     streak(x,y,118,random.randrange(157,203),a,w=7)
    title(849,171,'POP!',83,266,'#ffdf42')
   if frame==637:
    for _ in range(76):
     t=random.random()*2*pi
     streak(550,501,random.randint(412,615),815,t,random.choice(['#fff6fe','#ff9dce']),random.uniform(2,8))
   if frame==235:title(540,843,'BUBBLE GUM CHALLENGE',61,918,'#ffcf3f')
  if frame==691:
   for x,y in [(116,292),(607,323),(741,639),(182,712)]:star(x,y,39)
  top.append(im.convert('RGB'))
 whole=Image.new('RGB',(1080,1920))
 for j,t in enumerate(top):whole.paste(t,(0,960*j))
 ImageDraw.Draw(whole).rectangle((0,953,1080,967),fill='#121021')
 return whole
def finish(i):
 global im,d,pos
 random.seed(i)
 if i in (5,6,7):return halves(i)
 name=f'EP01-{i:02d}'
 pos=json.loads(Path('out/'+name+'.json').read_text())
 im=Image.open('out/'+name+'.png').convert('RGB')
 im=clean(im)
 im=ImageEnhance.Color(im).enhance(1.24)
 im=ImageEnhance.Contrast(im).enhance(1.055)
 im=im.filter(ImageFilter.UnsharpMask(1.7,65,4)).convert('RGBA')
 d=ImageDraw.Draw(im)
 if i==1:
  x,y=pos['phone']
  for a in [-2.81,-2.53,-2.27,.0,.28,.48]:streak(x,y,255,random.randint(340,460),a,w=10)
 if i in [3,4,8]:
  x,y=pos['phone']
  for sign in [-1,1]:
   for yy in [-46,251]:
    star(x+sign*random.randrange(230,288),y+yy+random.randrange(-57,54),random.randint(24,57))
 if i in [4,8]:particles(43 if i==4 else 86)
 if i==9:
  for _ in range(105):
   a=random.random()*2*pi
   r=min(548/max(abs(cos(a)),.001),969/max(abs(sin(a)),.001))
   streak(540,961,r*random.uniform(.7,1.02),r*1.12,a,random.choice(['#ffe784','#ff9322','white']) if False else 'white',random.uniform(2,9))
 title(540,186,'When you have 0 subscribers',63,960)
 return im.convert('RGB')
page=Image.new('RGB',(1232,2160),'#141528')
with zipfile.ZipFile('frames.zip','w') as z:
 for i in range(1,10):
  im=finish(i)
  assert im.size==(1080,1920)
  n=f'EP01-{i:02d}.png'
  im.save('out/'+n)
  z.write('out/'+n,n)
  page.paste(im.resize((396,704),Image.Resampling.LANCZOS),(11+407*((i-1)%3),12+716*((i-1)//3)))
 page.save('out/EP01.jpg',quality=95,subsampling=0)
 z.write('out/EP01.jpg','EP01.jpg')
