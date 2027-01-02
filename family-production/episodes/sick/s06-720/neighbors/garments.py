"""Four original story-specific pajama sets on canonical six UV tiles, no private or source textures."""
import math
from PIL import Image,ImageDraw
from pathlib import Path
def main(out):
 out.mkdir(parents=True,exist_ok=True);T=384
 styles={'stripeadult':('#2f3958','#ddba9c'),'dottedwoman':('#191624','#edd0b5'),'stripechild':('#30324c','#a46740'),'starman':('#183b99','#dbb58a')}
 for role,(base,skin) in styles.items():
  for part in ('torso','arm','leg'):
   result=Image.new('RGB',(T*3,T*2))
   for side in range(6):
    im=Image.new('RGB',(T,T),base);d=ImageDraw.Draw(im)
    if role.startswith('stripe'):
     for x in range(-26,T+32,57 if role=='stripeadult' else 49):
      d.rectangle((x,0,x+16,T),fill='#61718e' if role=='stripeadult' else '#6d7b97');d.line((x+19,0,x+19,T),fill='#a5b1c9',width=2)
    elif role=='dottedwoman':
     colors=['#df777d','#c94d95','#f7b738','#a044b4']
     for i in range(6):
      for q in range(6):
       x=(i*78+(q%2)*40)%T;y=q*76;d.ellipse((x-17,y-17,x+17,y+17),fill=colors[(i+q+side)%4]);d.arc((x-14,y-14,x+12,y+12),193,246,fill='#f1a99f',width=2)
    else:
     for i in range(5):
      for q in range(5):
       x=i*98+(q%2)*44-4;y=q*95+7;v=[(x+(28 if k%2==0 else 13)*math.cos(k*math.pi/5-math.pi/2+.12),y+(28 if k%2==0 else 13)*math.sin(k*math.pi/5-math.pi/2+.12)) for k in range(10)];d.polygon(v,fill=['#ffdc39','#f7c72f','#efce55'][(i+q)%3])
    if part=='torso':
     d.line((0,356,T,356),fill='#40404b',width=4)
     if side==0:
      d.polygon([(105,0),(266,0),(192,92)],fill=skin);d.line([(99,0),(190,94),(269,0)],fill='#ada5a4',width=5);d.line((191,92,191,350),fill='#aaa2a1',width=4)
      for y in [127,182,237,291]:d.ellipse((197,y,205,y+8),fill='#f0e5d7')
    if part in ('arm','leg'):
     cut=273 if part=='arm' else 350;d.line((0,cut-6,T,cut-6),fill='#b4aab5',width=4);d.rectangle((0,cut,T,T),fill=skin)
     if side==5:d.rectangle((0,0,T,T),fill=skin)
    result.paste(im,(side%3*T,side//3*T))
   result.save(out/f'{role}-{part}.png',compress_level=6)
if __name__=='__main__':
 import sys;main(Path(sys.argv[1]))
