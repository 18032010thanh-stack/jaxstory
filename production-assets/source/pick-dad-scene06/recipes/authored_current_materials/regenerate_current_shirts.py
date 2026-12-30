"""Rebuild only the original authored current nonbranded team/Son shirt atlases."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import argparse
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);F=p.parse_args().output;F.mkdir(parents=True,exist_ok=True)

N=256;Y,X=np.mgrid[:N,:N];rng=np.random.default_rng(6608)
for who in ('team','son'):
 for zone in ('torso','arm'):
  A=Image.new('RGB',(N*3,N*2));skin=(238,201,155)if who=='team'else(244,218,176)
  for i in range(6):
   z=4*np.cos(X*.022+Y*.015)+rng.normal(0,.85,(N,N));t=Image.fromarray(np.uint8(np.clip(np.array([236,12,20])[None,None,:]+z[:,:,None],0,255)));d=ImageDraw.Draw(t)
   if zone=='torso'and i==0:
    d.arc((88,-34,168,34),0,180,fill=(246,240,229),width=3);d.line([(56,15),(34,27),(19,116),(17,233)],fill=(251,245,238),width=3);d.line([(201,15),(221,27),(236,116),(238,233)],fill=(251,245,238),width=3);d.polygon([(183,36),(200,36),(200,48),(192,57),(183,48)],fill=(246,244,232));d.line([(185,38),(197,38),(196,47),(192,53),(185,47),(185,38)],fill=(66,132,81),width=2);d.line([(45,42),(55,39),(64,42)],fill=(251,247,229),width=3);d.rounded_rectangle((208,213,235,234),radius=2,fill=(17,20,19));d.text((211,215),'FC',fill=(244,240,232))
   if zone=='arm':
    d.rectangle((0,86,N,94),fill=(248,244,230));d.rectangle((0,95,N,N),fill=skin)
    if i==5:d.rectangle((0,0,N,N),fill=skin)
   A.paste(t,(i%3*N,i//3*N))
  path=F/f'{who}_{zone}_clean.png';A.save(path)
