"""Authored translucency and short caption continuity kept in the exact cut grid."""
from PIL import Image,ImageDraw,ImageFont
import json,sys
from pathlib import Path
D=Path(__file__).resolve().parent;R=D/(sys.argv[1] if len(sys.argv)>1 else 'shot02_a04')
P=R/'composite';P.mkdir(exist_ok=True)
K={62:[(263,167,48,80),(237,259,29,96),(348,254,23,92),(650,90,48,0),(649,215,24,0)],
   74:[(136,126,57,74),(108,217,39,94),(250,222,29,91),(646,96,48,10),(639,229,24,20)],
   82:[(-36,85,57,76),(-60,180,37,80),(106,210,31,83),(619,111,55,16),(595,227,20,25)],
   87:[(-103,76,56,45),(-144,150,36,50),(9,161,38,71),(674,115,53,40),(514,276,21,82)],
   95:[(-235,55,54,0),(-255,138,32,8),(-124,177,36,13),(462,90,61,54),(465,198,42,70)],
   108:[(-235,55,54,0),(-255,138,32,0),(209,222,31,62),(271,74,65,22),(292,149,48,75)]}
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
def pts(f):
 if f in K:return K[f]
 a=max(x for x in K if x<f);b=min(x for x in K if x>f);u=(f-a)/(b-a)
 return [tuple(l+(r-l)*u for l,r in zip(x,y)) for x,y in zip(K[a],K[b])]
for p in sorted(R.glob('render_*.png')):
 f=int(p.stem[-4:]);im=Image.open(p).convert('RGBA')
 for x,y,r,o in pts(f):
  if o<4:continue
  z=Image.new('RGBA',im.size);d=ImageDraw.Draw(z);d.ellipse((x-r,y-r,x+r,y+r),fill=(91,63,55,int(o)));im=Image.alpha_composite(im,z)
 d=ImageDraw.Draw(im);txt='ROASTS' if f<68 else 'US' if f<80 else 'EVERY' if f<99 else 'DAY'
 d.text((270,146),txt,font=F,anchor='mm',stroke_width=3,stroke_fill='#201813',fill='#fffdfa')
 im.convert('RGB').save(P/p.name,compress_level=4)
