"""Compose only the physically rendered exterior; classroom composites are already produced."""
import os,sys
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
from guided_denoise import denoise
D=Path(__file__).resolve().parent;P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene01_r4')
N=P/'native';G=P/'guides';C=P/'graded';O=P/'composite'
C.mkdir(exist_ok=True);O.mkdir(exist_ok=True)
font=ImageFont.truetype(os.environ.get('STORYTIME_DEJAVU_BOLD','DejaVuSans-Bold.ttf'),34)
keys=[(112,'TODAY'),(134,'HE'),(141,'ROASTED'),(158,'HIMSELF'),(182,'IN'),(192,'FRONT'),(199,'OF'),(205,'THE'),(208,'WHOLE'),(223,'SCHOOL')]
for f in range(109):
 assert (N/f'render_{f:04d}.png').is_file() and (O/f'render_{f:04d}.png').is_file()
for f in range(109,240):
 n=f'render_{f:04d}.png';im=denoise(N/n,G/n);im.save(C/n,compress_level=5)
 word=next((t for q,t in reversed(keys) if q<=f),'DAY');d=ImageDraw.Draw(im)
 d.text((270,146),word,font=font,fill='#fffdfa',stroke_width=3,stroke_fill='#201813',anchor='mm')
 im.save(O/n,compress_level=4)
