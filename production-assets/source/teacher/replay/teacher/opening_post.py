"""Local transparent smoke and exact word overlay for SH01.
Time anchors observed on authorized source, graphics wholly authored and never copied.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys, re, math
D=Path(__file__).resolve().parent
stage=D/(sys.argv[1] if len(sys.argv)>1 else 'opening_w07')
OUT=stage/'composite';OUT.mkdir(exist_ok=True)
# Four separate particles with camera framing dependent center, radius, opacity.
K={
 0:[(193,157,56,41),(186,234,37,65),(340,254,17,76),(379,237,20,74)],
 1:[(173,130,49,39),(169,216,41,63),(282,261,18,74),(319,239,21,70)],
 16:[(161,149,55,39),(126,291,0,0),(213,251,25,48),(249,234,29,50)],
 38:[(151,72,50,10),(128,222,39,63),(216,202,37,48),(103,118,54,0)],
 61:[(104,128,57,43),(135,228,40,73),(190,288,20,69),(267,150,0,0)],
}
def mix(a,b,u):return tuple(x*(1-u)+y*u for x,y in zip(a,b))
def smoke(f):
 if f in K:return K[f]
 a=max(x for x in K if x<f);c=min(x for x in K if x>f); u=(f-a)/(c-a)
 return [mix(q,p,u) for q,p in zip(K[a],K[c])]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
for p in sorted(stage.glob('render_*.png')):
 f=int(re.search(r'(\d{4})\.png$',p.name).group(1))
 raw=Image.open(p).convert('RGBA');sx,sy=raw.width/540,raw.height/960
 j=Image.new('RGBA',raw.size)
 for x,y,r,op in smoke(f):
  if r>2 and op>2:
   # Separate composited paths preserve overlap and depth tint without opaque physical spheres.
   sub=Image.new('RGBA',raw.size); w=ImageDraw.Draw(sub)
   w.ellipse((round((x-r)*sx),round((y-r)*sy),round((x+r)*sx),round((y+r)*sy)),fill=(102,73,62,int(op)))
   j=Image.alpha_composite(j,sub)
 raw=Image.alpha_composite(raw,j);dr=ImageDraw.Draw(raw)
 word=('OUR' if f<15 else 'MATH' if f<29 else 'TEACHER' if f<48 else 'ROASTS')
 dr.text((270*sx,146*sy),word,font=font,fill='#fffdfa',stroke_fill='#201a16',stroke_width=3,anchor='mm')
 raw.convert('RGB').save(OUT/p.name,compress_level=4)
