"""Short-stem silent reply at the projected wrist, with a direct cut at 80."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

for p in Path("frames").glob("*.png"):
    f = int(p.stem)
    if not (47 <= f < 65 or 77 <= f <= 92):
        continue
    (x,y),(hx,hy) = json.loads(p.with_suffix(".json").read_text())
    im = Image.open(p).convert("RGB")
    assert im.size == (640,360)
    d = ImageDraw.Draw(im)
    text = "ARE YOU SURE?" if f < 80 else "OKAY!"
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 27 if f<80 else 34)
    w = int(d.textlength(text,font)/2)+18
    cx = min(630-w, max(x,hx+w+60))
    bottom = max(67,y-54)
    ink = "#171623"
    d.line((cx,bottom-5,x,y-26),ink,11)
    d.line((cx,bottom-5,x,y-26),"white",5)
    d.rounded_rectangle((cx-w,bottom-57,cx+w,bottom),19,fill="#fffbec",outline=ink,width=4)
    d.text((cx,bottom-30),text,font=font,fill=ink,anchor="mm")
    im.save(p)
