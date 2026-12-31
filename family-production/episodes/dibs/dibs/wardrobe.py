"""Generate a new DIBS front print from vector lettering; retain all other canonical atlas tiles unchanged."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os
P=Path(os.environ['JAX_DIBS_STAGE']);REPO=Path(os.environ['JAX_CANONICAL_REPO'])
src=REPO/'production-assets/source/slipper/fabric/brother_torso.png'
im=Image.open(src).convert('RGBA');out=im.copy();d=ImageDraw.Draw(out)
# Replace only the modest upper front rectangle with a garment patch (material torso only, never skin/arm/hair).
d.rounded_rectangle((51,41,204,207),radius=10,fill=(25,25,32,255),outline=(42,43,49,255),width=2)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',28)
for i,word in enumerate(["DON’T","MAKE","ME","MAD"]):d.text((128,63+34*i),word,font=f,anchor='mm',fill=(228,223,204))
out.save(P/'younger-dibs-shirt.png');assert im.crop((256,0,768,512)).tobytes()==out.crop((256,0,768,512)).tobytes() and im.crop((0,256,256,512)).tobytes()==out.crop((0,256,256,512)).tobytes()
