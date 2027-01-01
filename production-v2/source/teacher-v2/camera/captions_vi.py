"""de-CH test. Phrases follow the measured Piper intervals and are laid out after mirroring."""
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import numpy as np, json
from pathlib import Path
from captions_v1 import write_srt

def caption_track():
    cues=json.loads(Path('voiced/timing.json').read_text())
    locks=[line.split('\t') for line in (Path(__file__).parent/'vi/lines.tsv').read_text().splitlines()]
    assert len(cues)==len(locks)==38
    track=[('',0)]*1180
    end=0
    assert any("Herr Meier" in c["caption"] for c in cues) and all(all(w not in c["caption"].lower() for w in ("davis","duy","thầy","ß")) for c in cues)
    for c,lock in zip(cues,locks):
        a,b=c['start'],c['end']
        assert [str(a),c['role'],c['caption']]==lock
        assert a==end and b>a and b<=1180 and c['spoken_seconds']<=(b-a)/30+.001
        end=b
        y=300
        if 121<=a<166 or 1101<=a<1142:y=1475
        elif 201<=a<289:y=354
        elif 487<=a<554:y=240
        elif 759<=a<844:y=245
        elif 1079<=a<1101:y=365
        item=(c['caption'],y)
        sprite(*item)
        track[a:b]=[item]*(b-a)
    assert end==1178
    return track

@lru_cache(None)
def sprite(text,center):
    for size in (66,62,58,54,50,46):
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
        if font.getlength(text)<=940:
            rows=[text];break
        w=text.split()
        opts=[[' '.join(w[:i]),' '.join(w[i:])] for i in range(1,len(w))]
        rows=min(opts,key=lambda pair:max(map(font.getlength,pair)))
        if max(map(font.getlength,rows))<940:break
    else:raise ValueError(text)
    line=size+22
    layer=Image.new('RGBA',(1000,len(rows)*line+28))
    d=ImageDraw.Draw(layer)
    for j,row in enumerate(rows):
        loc=(500,14+line*(.5+j))
        box=d.textbbox(loc,row,font=font,stroke_width=6,anchor='mm')
        assert box[0]>=0 and box[1]>=0 and box[2]<=layer.width and box[3]<=layer.height,(row,box)
        d.text(loc,row,anchor='mm',font=font,stroke_width=6,stroke_fill='#201813',fill='#fffdf7')
    return 40,center-layer.height//2,layer

def paint(bgr,item):
    if item[0]:
        x,y,layer=sprite(*item)
        patch=bgr[y:y+layer.height,x:x+layer.width]
        img=Image.fromarray(patch[:,:,::-1]);img.paste(layer,(0,0),layer)
        patch[:]=np.asarray(img)[:,:,::-1]
