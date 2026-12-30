"""Rebuild only the original approved leg atlas, keeping generator RNG sequence."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
import argparse
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);D=p.parse_args().output;D.mkdir(parents=True,exist_ok=True);N=256;Y,X=np.mgrid[:N,:N];rng=np.random.default_rng(66206)
for who,skin in [('team',(238,201,155)),('son',(244,218,176))]:
 for zone in ('torso','arm','legs'):
  A=Image.new('RGB',(N*3,N*2))
  for i in range(6):
   base=(239,13,23)if zone!='legs'else(19,20,22);grain=rng.normal(0,1.8,(N,N));fold=5*np.cos(X*.025+Y*.014)+2*np.sin(Y*.06)+grain;col=np.uint8(np.clip(np.array(base)[None,None,:]+fold[:,:,None],0,255));t=Image.fromarray(col);d=ImageDraw.Draw(t)
   if zone in ('torso','arm'):
    d.line([(3,12),(23,7),(48,4),(82,4)],fill=(249,246,231),width=4);d.line([(174,4),(205,6),(230,9),(253,15)],fill=(249,246,231),width=4)
    if zone=='torso' and i==0:
     d.arc((90,-37,166,34),0,180,fill=(248,244,230),width=4)
     d.line([(55,8),(36,27),(22,89),(15,152),(12,238)],fill=(253,244,235),width=4);d.line([(201,8),(221,27),(234,89),(241,152),(244,238)],fill=(253,244,235),width=4)
     d.polygon([(184,34),(201,34),(202,48),(193,59),(183,48)],fill=(243,242,222));d.line([(185,36),(201,36),(199,47),(193,55),(185,47),(185,36)],fill=(55,125,65),width=2)
     d.line([(47,42),(60,37),(71,42),(65,44),(53,43)],fill=(254,248,235),width=3)
     d.rounded_rectangle((201,213,236,235),radius=2,fill=(15,17,18));d.text((205,215),'FC',fill=(249,246,234))
    if zone=='arm':
     d.rectangle((0,86,N,94),fill=(247,243,231));d.rectangle((0,95,N,N),fill=skin)
     if i==5:d.rectangle((0,0,N,N),fill=skin)
   if zone=='legs':
    d.rectangle((0,133,N,184),fill=skin);d.rectangle((0,184,N,222),fill=(242,239,220));d.rectangle((0,218,N,N),fill=(252,250,242));d.line((0,221,N,221),fill=(210,215,214),width=2)
   A.paste(t,(i%3*N,i//3*N))
  if zone=='legs':A.save(D/f'{who}_{zone}.png')
