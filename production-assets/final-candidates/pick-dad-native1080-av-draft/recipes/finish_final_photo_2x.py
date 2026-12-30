"""True native high-resolution inner photo, original accepted own border only,
same proportional image transform at doubled dimensions. No old PNG upscale.
"""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
R=Path(sys.argv[1]);D=Path(sys.argv[2]);D.mkdir(parents=True,exist_ok=True);font=ImageFont.truetype(str(Path(__file__).resolve().parent.parent/'credits/fonts/DejaVuSans-BoldOblique.ttf'),46)
for p in sorted(R.glob('final_*.png')):
 im=Image.open(p).convert('RGB');assert im.size==(1000,1460);o=Image.new('RGB',(1080,1920),'#c4b79b');d=ImageDraw.Draw(o);d.rectangle((60,48,1022,1876),fill='#d0c0a6');d.rectangle((80,76,1000,1660),fill='#cdbfa8');o.paste(im.resize((900,1532),Image.Resampling.LANCZOS),(90,86));d.text((540,1750),'ME VS BEAR - I WON!',font=font,fill='#38372c',anchor='mm');o.save(D/p.name,compress_level=4)
