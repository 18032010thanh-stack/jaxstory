"""Source-linked ordinary AP5 cyan polo refinement, preserving original
body/UV and physical lanyard. Remove redundant painted whistle from own
existing atlas, brighten fabric only, retain white sash and subtle blue mark.
Applied identically in court and source fantasy coach."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import argparse
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--own-source-dir',type=Path,required=True,help='Original authored Applicant 5 atlas folder; use same project source, not reference footage.');a=p.parse_args();D=a.output;D.mkdir(parents=True,exist_ok=True);rng=np.random.default_rng(6609)
for zone in ('torso','arm'):
 p=a.own_source_dir/f'applicant_5_{zone}.png';im=Image.open(p).convert('RGB');ar=np.asarray(im,dtype=np.float32).copy();N=280;Y,X=np.mgrid[:N,:N]
 if zone=='torso':
  # Existing own atlas contains a painted V and whistle; the actual actor
  # already has physical lanyard/metal whistle, so restore underlying cloth.
  q=ar[:N,:N];mask=(q[:,:,0]<80)&(q[:,:,1]<85)&(q[:,:,2]<90)&(Y<145)&(X>100)&(X<175);sash=(X>=14+.675*Y)&(X<=79+.675*Y);under=np.where(sash[:,:,None],np.array([248,245,232]),np.array([156,205,216]));q[mask]=under[mask]
 # Brighten pale cloth hue, preserve tan forearms, white diagonal sash,
 # original dark logo/edge and original feathered fabric variation.
 r,g,b=ar[:,:,0],ar[:,:,1],ar[:,:,2];sel=(b-r>10)&(g-r>5)&(g>75)&(r>45);target=np.array([213,235,240]);ar[sel]=ar[sel]*.29+target*.71
 out=Image.fromarray(np.uint8(np.clip(ar,0,255)))
 if zone=='torso':
  d=ImageDraw.Draw(out);# small generic blue sports emblem with polo silhouette, not copied brand pixels
  d.ellipse((208,52,214,58),fill=(44,108,190));d.polygon([(204,61),(209,58),(213,62),(218,62),(216,68),(213,73),(209,72),(207,67),(204,68)],fill=(55,119,200));d.line((211,58,215,47),fill=(49,113,197),width=2);d.line((207,67,205,76),fill=(55,119,200),width=2);d.line((215,67,216,75),fill=(55,119,200),width=2)
 out.save(D/f'polo_{zone}.png')
