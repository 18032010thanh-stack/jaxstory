import os
assert os.environ.get('GITHUB_ACTIONS')=='true'
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
def f(n):return ImageFont.truetype('input/Montserrat-800.ttf',n)
thumb=Image.open('out/F626.png').convert('RGB').filter(ImageFilter.MedianFilter(3))
av=Image.open('out/Jax-portrait.png').convert('RGB')
for done in (False,True):
 a=Image.open('input/07-uploaded.png').convert('RGB').transform((1136,662),Image.Transform.QUAD,(0,143,0,478,568,467,557,135),Image.Resampling.BICUBIC)
 d=ImageDraw.Draw(a);bg=a.getpixel((188,202))
 d.polygon([(1000,662),(1136,662),(1136,322),(1100,479),(1092,561),(1045,567)],fill=bg)
 def place(x,y,w,h,im,r,anchor=(.5,.5)):
  mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w,h),r,fill=255)
  a.paste(ImageOps.fit(im,(w,h),method=Image.Resampling.LANCZOS,centering=anchor),(x,y),mask)
 place(4,119,163,163,av,82)
 place(1034,14,68,68,av,34)
 d.rectangle((10,318,181,367),fill=bg)
 d.text((86,341),'Jax',font=f(31),fill='#16151b',anchor='mm')
 place(283,221,274,435,thumb,17,(.32,.50))
 if not done:
  d.rounded_rectangle((565,215,1086,406),39,fill='#eb1326')
  d.text((828,312),'UPLOAD',font=f(61),anchor='mm',fill='white')
  d.rectangle((562,509,1135,661),fill=bg)
  d.rounded_rectangle((577,527,1079,563),15,fill='#d5c8b8')
  d.rounded_rectangle((577,527,623,563),15,fill='#42b5d2')
  d.text((579,578),'Ready to upload',font=f(24),fill='#2a2433')
 a.save('out/'+('completed' if done else 'upload')+'.png')
p='out/Jax10,000,000.png'
a=Image.open(p);d=ImageDraw.Draw(a)
place(77,1141,387,674,thumb,12,(.32,.5))
d.rectangle((472,1144,927,1262),fill=a.getpixel((866,1139)))
d.text((489,1164),'Giant bubble!',font=f(44),fill='#141222')
a.save(p)
