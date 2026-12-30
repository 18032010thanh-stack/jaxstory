"""Source-consistent authored black suit, no source-image pixels. Six
face tiles match existing stock mesh UV, including real sleeve palm cuff."""
from PIL import Image,ImageDraw
import math,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent;N=448;Y,X=np.mgrid[:N,:N];rng=np.random.default_rng(61920)
def smooth(w,h):
 return np.array(Image.fromarray(rng.integers(0,255,(h,w),dtype=np.uint8),'L').resize((N,N),Image.Resampling.BICUBIC))/127.5-1
def base(co,amp,fold=7):
 v=smooth(70,92)*amp+smooth(10,17)*fold+smooth(4,8)*fold+np.sin(X*.8+Y*.12)*.75
 return Image.fromarray(np.uint8(np.clip(np.array(co)[None,None,:]+v[:,:,None],0,255)))
def line(d,p,co,width):d.line([(round(x*N),round(y*N))for x,y in p],fill=co,width=width,joint='curve')
def poly(d,p,co):d.polygon([(round(x*N),round(y*N))for x,y in p],fill=co)
def rect(d,p,co):d.rectangle(tuple(round(x*N)for x in p),fill=co)
def el(d,p,co,out=None,width=1):d.ellipse(tuple(round(x*N)for x in p),fill=co,outline=out,width=width)
def fold(im,k):
 d=ImageDraw.Draw(im)
 for i in range(5):
  y=.18+i*.15;x=.03+(i%2)*.48
  line(d,[(x,y),(x+.11,y+.025),(x+.24,y+.035),(x+.37,y-.02)],(13,14,16),4)
  line(d,[(x+.02,y-.008),(x+.14,y+.014),(x+.22,y+.022)],(48,47,45),2)
 return im
skin=(251,231,188)
def tile(zone,i,side):
 if zone=='torso':
  t=base((27,28,33)if i in (0,2,3)else(20,22,26),2.5,6);d=ImageDraw.Draw(t)
  if i==0:
   # Actual tailored black tux/business-jacket lapels, white shirt and
   # blue-gray tie at source top, button placket and lower pocket welts.
   poly(d,[(.29,0),(.71,0),(.61,.36),(.50,.53),(.38,.36)],(233,228,212))
   poly(d,[(.485,.06),(.515,.06),(.534,.15),(.51,.18),(.536,.39),(.50,.49),(.463,.39),(.49,.18),(.466,.15)],(65,84,110))
   line(d,[(.477,.12),(.513,.13),(.50,.18),(.51,.31)],(103,120,144),3)
   for sg in (-1,1):
    xf=lambda t:.5+sg*t
    poly(d,[(xf(.20),0),(xf(.32),.12),(xf(.22),.25),(xf(.18),.23),(xf(.22),.33),(xf(.02),.57)],(35,37,43))
    line(d,[(xf(.20),.015),(xf(.31),.12),(xf(.22),.25),(xf(.18),.23),(xf(.21),.33),(xf(.023),.57)],(6,9,13),8)
    line(d,[(xf(.195),.018),(xf(.30),.12),(xf(.22),.234)],(55,56,62),3)
    x=xf(.30);r=(min(x-.115,x+.115),.72,max(x-.115,x+.115),.82);rect(d,r,(27,29,34))
    line(d,[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3]),(r[0],r[1])],(8,10,12),6);line(d,[(r[0]+.02,r[1]+.014),(r[2]-.02,r[1]+.014)],(49,49,53),2)
   line(d,[(.5,.49),(.50,.99)],(8,10,12),7);line(d,[(.51,.50),(.51,.97)],(46,46,49),3)
   for y in (.65,.80,.925):el(d,(.48,y,.52,y+.038),(10,12,16),(62,62,64),3)
   line(d,[(.70,.17),(.89,.17)],(12,13,14),6)
  else:fold(t,i)
  return t
 if zone=='arm':
  if i==5:return Image.new('RGB',(N,N),skin)
  t=base((28,30,36) if i in (0,2,3)else(22,24,30),2,5);d=ImageDraw.Draw(t)
  if i in (0,1,2,3):
   line(d,[(.06,.03),(.07,.33),(.055,.67),(.09,.84)],(11,13,17),4)
   for y in (.30,.53,.67):line(d,[(.04,y),(.22,y+.022),(.43,y+.018)],(38,40,46),2)
   # Real source white cuff and pale palm at 17% distal sleeve end.
   rect(d,(0,.825,1,.872),(234,228,208));rect(d,(0,.872,1,1),skin)
   line(d,[(0,.824),(1,.824)],(12,14,19),5)
   for q in (.12,.22):el(d,(q,.78,q+.031,.813),(12,14,19),(63,65,68),2)
  return t
 # Rich true dark trouser shading and shoe cap; no geometry/shape change.
 t=base((24,24,25),2.8,13);d=ImageDraw.Draw(t)
 if i in (0,1,2,3):
  line(d,[(.50,.01),(.47,.34),(.52,.69),(.49,.825)],(45,43,40),7)
  line(d,[(.47,.01),(.44,.34),(.49,.69),(.47,.825)],(11,12,14),4)
  fold(t,i);d=ImageDraw.Draw(t)
  rect(d,(0,.85,1,1),(11,13,16));line(d,[(.03,.855),(.96,.855)],(53,51,47),4)
  if i==0:
   el(d,(.18,.87,.82,.99),(25,26,29),(4,6,8),4)
   for k in range(3):line(d,[(.31,.88+.022*k),(.69,.89+.020*k)],(54,53,51),3)
 if i==5:rect(d,(0,0,1,1),(10,11,13))
 return t
for zone in ('torso','arm','legs'):
 sides=('L','R')if zone=='legs'else('X',)
 for side in sides:
  im=Image.new('RGB',(N*3,N*2))
  for i in range(6):im.paste(tile(zone,i,side),(i%3*N,i//3*N))
  im.save(D/f'PD_AP06_{zone}_{side}.png')
