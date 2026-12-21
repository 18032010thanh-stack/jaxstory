import os,math,random,json,zipfile
assert os.environ.get('GITHUB_ACTIONS')=='true'
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter,ImageChops
from math import sin,cos,pi
import numpy as np,subprocess
def clean(pic):
 arr=np.asarray(pic).astype('<f4')/255
 w,h=pic.size
 with open('out/rgb.pfm','wb') as f:
  f.write(('PF\n%d %d\n-1.0\n'%(w,h)).encode())
  arr[::-1].tofile(f)
 subprocess.run(['/tmp/oidn/bin/oidnDenoise','-d','cpu','--ldr','out/rgb.pfm','--srgb','-o','out/n.pfm'],check=True,stdout=subprocess.DEVNULL)
 with open('out/n.pfm','rb') as f:
  for _ in range(3):f.readline()
  a=np.fromfile(f,dtype='<f4').reshape(h,w,3)[::-1]
 return Image.fromarray(np.clip(255*(a*.94+arr*.06)+.5,0,255).astype('uint8')).resize((1080,1920),Image.Resampling.LANCZOS)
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
def flames(x,y):
 f=Image.new('RGBA',im.size);b=ImageDraw.Draw(f)
 for i,col in enumerate(['#ff4505','#ff9405','#ffd424','#fff7a1','#fffef4']):
  for j in range(42):
   t=j/41;k=1-i*.155;w=(10+t*155)*k
   p=x+t*(428-i*34)+13*sin(14*t)*t;q=y-t*(484-i*44)-36*sin(13*t)*t
   b.ellipse((p-w,q-w,p+w,q+w),col)
   if random.random()<.24:
    b.polygon([(p-w*.8,q),(p+w*.7,q),(p+w*random.uniform(-.4,1.7),q-w*random.uniform(1,2.3))],col)
 glow=f.filter(ImageFilter.GaussianBlur(54))
 im.alpha_composite(glow);im.alpha_composite(f.filter(ImageFilter.GaussianBlur(2)))
 for _ in range(70):
  t=random.random();xx=x+t*430+random.gauss(0,130)*t;yy=y-665*t+random.gauss(0,145)*t
  d.ellipse((xx-4,yy-8,xx+4,yy+6),random.choice(['#ffe97b','#ffd13c','#fffed2']))
def finish(i):
 global im,d,pos
 random.seed(i)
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
   for yy in [-240,-40,270]:
    star(x+sign*random.randrange(230,288),y+yy+random.randrange(-57,54),random.randint(24,57))
 if i in [4,8]:particles(43 if i==4 else 86)
 if i==6:flames(*pos['fire'])
 if i in [5,6,7]:
  d.ellipse((67,296,104,333),'#ff1643')
  title(184,315,'REC',50,130)
  title(886,315,'LEVEL '+str({5:1,6:3,7:4}[i]),53,299,'#ffdc38')
  s={5:'100',6:'100,000',7:'1,000,000'}[i]
  title(540,1566,s+' SUBS',92,865,'#ffe143')
 if i==7 or i==9:
  for _ in range(105):
   a=random.random()*2*pi
   r=min(548/max(abs(cos(a)),.001),969/max(abs(sin(a)),.001))
   streak(540,961,r*random.uniform(.7,1.02),r*1.12,a,random.choice(['#ffe784','#ff9322','white']) if i==7 else 'white',random.uniform(2,9))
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
