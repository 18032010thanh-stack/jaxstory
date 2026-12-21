import os
assert os.environ.get('GITHUB_ACTIONS')=='true'
from PIL import Image,ImageDraw,ImageFont,ImageFilter
def extract(photo,quad):
 im=Image.open('input/'+photo+'.jpg').convert('RGB')
 warped=im.transform((980,2060),Image.Transform.QUAD,quad,Image.Resampling.BICUBIC)
 return warped.filter(ImageFilter.UnsharpMask(1.85,126,5))
studio=extract('studio',(64,420,77,1447,556,1431,547,428))
sub=extract('sub',(185,166,153,1739,894,1754,929,180))
for name,num in [('Jax','0'),('Jax','1'),('Jax','10,000,000'),('Mia','10,000,000'),('Red','6,700')]:
 low=num in ('0','1')
 im=sub.copy() if low else studio.copy()
 if low:im.paste(studio.crop((0,0,980,223)),(0,0))
 d=ImageDraw.Draw(im)
 fill=im.getpixel((921,314))
 def text(x,y,s,sz):
  f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',sz)
  d.text((x,y),s,font=f,fill='#19120f',anchor='lm')
 def stamp(x,y,w,h,photo,circle=False):
  mask=Image.new('L',(w,h),0);md=ImageDraw.Draw(mask)
  md.rounded_rectangle((0,0,w-1,h-1),radius=w//2 if circle else 9,fill=255)
  from PIL import ImageOps
  im.paste(ImageOps.fit(photo,(w,h),method=Image.Resampling.LANCZOS),(x,y),mask)
 img=Image.open('out/'+name+'-portrait.png')
 stamp(852,113,87,87,img,True)
 stamp(48,249,272,272,img,True)
 d.rectangle((333,257,552,338),fill)
 text(351,301,name,53)
 if num!='1':
  d.rectangle((338,339,900,461),fill)
  if low:d.rectangle((545,286,818,464),fill)
  text(351,398,num,104 if low else 78)
 if low:
  d.rectangle((477,1155,926,1280),fill)
  text(486,1190,'My first video',43)
  stamp(55,1141,383,662,img)
 else:
  stamp(77,1283,388,532,img)
  d.rectangle((86,1146,449,1284),fill='#ffd050')
  text(132,1216,'SHORTS',54)
  d.rectangle((473,1141,917,1248),fill)
  text(489,1191,'New challenge',43)
  if name=='Red':
   d.rectangle((69,820,860,902),fill);text(85,858,'42K',56);text(551,858,'3.6K',56)
 im.save('out/'+name+num+'.png')
