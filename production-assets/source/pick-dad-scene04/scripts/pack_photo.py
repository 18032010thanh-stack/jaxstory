"""Preserve the authored S04 photograph border and lettering; no reference imagery."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import argparse
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
p.add_argument('--font',type=Path,required=True,help='Local DejaVu Sans Bold Oblique')
a=p.parse_args();font=ImageFont.truetype(str(a.font),23);a.output.mkdir(parents=True,exist_ok=True)
for f in sorted(a.raw.glob('f*.png')):
 n=int(f.stem[1:]);assert 906<=n<=979 or 1055<=n<=1119
 im=Image.open(f).convert('RGB');assert im.size==(500,730)
 R=Image.new('RGB',(540,960),'#c4b79b');d=ImageDraw.Draw(R)
 d.rectangle((30,24,511,938),fill='#d0c0a6');d.rectangle((40,38,500,830),fill='#cdbfa8')
 R.paste(im.resize((450,766),Image.Resampling.LANCZOS),(45,43))
 d.text((270,875),'ME VS BEAR - I WON!',font=font,fill='#38372c',anchor='mm')
 R.save(a.output/f.name,compress_level=4)
