"""V1 compose_scene.py positions and style on the original action clock."""
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageFont, ImageDraw
import json, numpy as np
keys=json.loads(Path(__file__).with_name('v1-words.json').read_text())
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',68)
def cue(n,f):
 if f>=2346:return '',0
 word=next(w for k,w in reversed(keys[n-1]) if k<=f)
 cy=205 if (n==3 and f>=551 or n==4 and f>=743) else 217 if n==11 and 2210<=f<=2284 else 146
 return word,2*cy
@lru_cache(96)
def sprite(word,cy):
 box=font.getbbox(word,anchor='mm',stroke_width=6)
 x,y=540+box[0],cy+box[1]
 w,h=box[2]-box[0],box[3]-box[1]
 assert x>=0 and x+w<=1080 and y>=0 and y+h<=1920
 layer=Image.new('RGBA',(w,h))
 ImageDraw.Draw(layer).text((540-x,cy-y),word,font=font,fill='#fffdfa',stroke_width=6,stroke_fill='#201813',anchor='mm')
 return x,y,layer
def paint(bgr,item):
 if item[0]:
  x,y,layer=sprite(*item)
  patch=bgr[y:y+layer.height,x:x+layer.width]
  img=Image.fromarray(patch[:,:,::-1])
  img.paste(layer,(0,0),layer)
  patch[:]=np.asarray(img)[:,:,::-1]
 return bgr
def write_srt(path,track):
 def stamp(i):
  t=round(1000*i/30)
  return f'00:00:{t//1000:02},{t%1000:03}'
 starts=[i for i,(w,y) in enumerate(track) if not i or track[i-1][0]!=w]+[len(track)]
 text=''.join(f'{j+1}\n{stamp(a)} --> {stamp(b)}\n{track[a][0]}\n\n' for j,(a,b) in enumerate(zip(starts,starts[1:])) if track[a][0])
 path.write_text(text)
