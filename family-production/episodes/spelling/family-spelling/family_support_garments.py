from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,os
P=Path(os.environ['FAMILY_BUILD_DIR']).resolve()/'clothes';P.mkdir(exist_ok=True);T=256
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def shirt(role,part):
 tiles=[]
 for side in range(6):
  fill={'sister':{'torso':'#17171b','arm':'#17171b','leg':'#f4f0e8'},'grandpa':{'torso':'#eab43b','arm':'#ecb42f','leg':'#f3efe4'},'grandma':{'torso':'#e9e9e0','arm':'#e9e9e0','leg':'#f4f0eb'}}[role][part]
  im=Image.new('RGB',(T,T),fill);d=ImageDraw.Draw(im)
  if role=='sister':
   if part=='torso':
    d.line((0,230,255,230),fill='#323239',width=2);d.line((0,233,255,233),fill='#24242b')
    if side==0:
     d.arc((77,-36,179,21),0,180,fill='#35353b',width=3)
     for label,y,sz in [('MY DAD IS',65,33),('GORILLA',111,39)]:d.text((128,y),label,anchor='mt',font=ImageFont.truetype(font,sz),fill='#f3f4ee',stroke_width=0)
     # Two chalk-print butterfly ribbons at lower hem; not copied texture.
     for x in (57,198):
      for sign in (-1,1):
       d.ellipse((x-11 if sign<0 else x-1,186,x+1 if sign<0 else x+11,199),fill='#f1eee8');d.ellipse((x-8 if sign<0 else x,197,x if sign<0 else x+8,205),fill='#f1eee8')
      d.line((x,192,x-1,201),fill='#24242a',width=2)
   if part=='arm':d.line((0,238,256,238),fill='#333238',width=2);d.rectangle((0,246,255,255),fill='#ede8df')
   if part=='leg':
    d.line((0,45,255,45),fill='#e4ded6',width=2);d.rectangle((0,238,255,255),fill='#ded8d2')
    if side==0:
     d.rounded_rectangle((10,180,246,249),radius=44,fill='#fcf8ef',outline='#ded8cd',width=2)
     d.ellipse((20,168,65,200),fill='#201e20'); d.ellipse((191,168,236,201),fill='#201e20')
     for x in (83,170):d.ellipse((x-13,207,x+13,224),fill='#262326')
     d.ellipse((120,223,135,230),fill='#262326')
  if role=='grandpa':
   if part=='torso':
    d.line((0,239,255,239),fill='#90671a',width=3)
    if side==0:
     d.polygon([(59,0),(195,0),(130,154)],fill='#fff4d3');d.polygon([(113,20),(139,20),(146,38),(131,53),(114,39)],fill='#242027');d.polygon([(131,50),(143,113),(129,136),(115,110)],fill='#282329')
     d.polygon([(0,0),(67,0),(129,151),(81,99),(68,85),(73,69),(45,52)],fill='#f6cc4e',outline='#895f19',width=3);d.polygon([(255,0),(191,0),(129,151),(176,103),(198,80),(177,72),(213,49)],fill='#f8cc46',outline='#895f19',width=3)
     d.line((128,151,129,244),fill='#715522',width=3)
     for y in (163,199):d.ellipse((135,y,145,y+10),fill='#4c3b21',outline='#f9d976',width=1)
     d.polygon([(172,78),(181,61),(192,76),(200,65),(210,80)],fill='#2b2628');d.rectangle((167,80,216,86),fill='#a27628')
     for x in (33,170):d.rounded_rectangle((x,176,x+49,183),radius=2,fill='#e1a839',outline='#785b29')
    if side==1:
     d.line((128,19,128,229),fill='#d49d31',width=2);d.line((59,13,34,94,16,134),fill='#e0a530',width=3)
   if part=='arm':
    d.rectangle((0,216,255,255),fill='#24232a');d.line((0,212,255,212),fill='#a17623',width=3)
    if side in [2,3]:
     for y in (174,184,194):d.ellipse((154,y,161,y+6),fill='#493c25')
   if part=='leg':
    d.rectangle((0,219,255,255),fill='#262326');d.line((0,211,255,212),fill='#cbc3b6',width=3)
    if side==0:d.line((129,26,126,195),fill='#e3dcd1',width=2);d.arc((28,0,76,74),0,90,fill='#cdc3b5',width=2)
  if role=='grandma':
   if part in ('torso','arm'):
    for j,(x,y) in enumerate([(17,20),(102,42),(187,19),(61,100),(163,106),(233,146),(23,167),(111,184),(192,216),(60,251)]):
     x=(x+side*19)%T; y=(y+side*8)%T;d.line((x-10,y+27,x+2,y-11),fill='#616f60',width=3);d.ellipse((x-19,y+7,x-4,y+13),fill='#7f9671')
     for k in range(6):
      a=k*math.pi/3;xx=x+6*math.cos(a);yy=y+6*math.sin(a);d.ellipse((xx-7,yy-6,xx+7,yy+6),fill=('#b96783','#d39aa9','#c37a91')[j%3])
     d.ellipse((x-4,y-4,x+4,y+4),fill='#ebc46e')
    d.line((0,238,255,238),fill='#90997a',width=2)
   else:
    d.rectangle((0,220,255,255),fill='#e4eaeb');d.line((0,246,255,246),fill='#bacacd',width=5)
  tiles.append(im)
 out=Image.new('RGB',(T*3,T*2))
 for idx,im in enumerate(tiles):out.paste(im,(idx%3*T,idx//3*T))
 out.save(P/f'{role}-{part}.png')
for role in ('sister','grandpa','grandma'):
 for part in ('torso','arm','leg'):shirt(role,part)
