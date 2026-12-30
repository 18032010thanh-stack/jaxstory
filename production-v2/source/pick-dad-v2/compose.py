"""Native authored frame encoder. 1080x1920 frames decoded from actual render;
never upscale a review proxy into native delivery. Caption-off separate QA."""
from pathlib import Path
import argparse,subprocess,json,hashlib,os,sys
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent
P=argparse.ArgumentParser();P.add_argument('--raw',type=Path,default=D.parent/'work/native');P.add_argument('--output',type=Path,required=True)
P.add_argument('--font',type=Path,required=True);P.add_argument('--scene',choices=[f'S{i:02d}' for i in range(1,8)]);P.add_argument('--mute-clean',action='store_true');P.add_argument('--audio',type=Path)
o=P.parse_args();meta=json.loads((D/'edit_plan.json').read_text()); rows=[r for r in meta['frames'] if not o.scene or r['name'].startswith(o.scene)]
assert rows and [r['out'] for r in rows]==list(range(rows[0]['out'],rows[-1]['out']+1))
o.output.parent.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype(o.font,54); tiny=ImageFont.truetype(o.font,43)
W,H=1080,1920
cues=meta['captions_native_beats']
def photo(im,src):
 card=Image.new('RGB',(W,H),(219,214,201)); d=ImageDraw.Draw(card)
 d.rounded_rectangle((18,118,1062,1785),radius=23,fill=(249,244,231),outline=(178,163,143),width=4)
 card.paste(im,(40,150))
 title='ME VS. BEAR  /  I WON'
 d.text((540,1698),title,font=tiny,fill=(69,53,44),anchor='mm')
 return card
cmd=['ffmpeg','-v','error','-y','-threads','1','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-']
if o.audio:
 cmd+=['-ss',str(rows[0]['out']/30),'-i',str(o.audio)]
cmd+=['-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
if o.audio:cmd+=['-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-t',f'{len(rows)/30:.9f}']
cmd+=['-movflags','+faststart',str(o.output)]
r=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for v in rows:
  f=v['out'];source=v['src']
  im=Image.open(o.raw/f'F{f:04d}.png').convert('RGB')
  if v['name']=='S04_FOREST':
   assert im.size==(1000,1460),(f,im.size)
   im=photo(im,source)
  assert im.size==(W,H),(f,im.size)
  if not o.mute_clean:
   txt=next((txt for a,z,txt in cues if a<=source<=z),None)
   if txt:
    # All lettering leaves core prop evidence open. On the source picture's
    # clock/Polaroid inserts nearby permanent 3D labels remain visible.
    y=1470
    if 430<source<482 or 719<source<760 or 1130<source<1180 or 1450<source<1487 or 1742<source<1790:y=160
    if v['name']=='S04_FOREST':y=130
    if 22<=source<60:y=1487
    d=ImageDraw.Draw(im); bbox=d.textbbox((0,0),txt,font=font,stroke_width=1)
    if (bbox[2]-bbox[0])>986:
     z=ImageFont.truetype(o.font,48)
    else:z=font
    d.text((540,y),txt,font=z,fill=(255,253,246),anchor='mm',stroke_width=5,stroke_fill=(19,24,29))
  r.stdin.write(im.tobytes())
finally:
 r.stdin.close()
 assert r.wait()==0
print(o.output,'native frames',len(rows),'duration',len(rows)/30,'sha256',hashlib.file_digest(o.output.open('rb'),'sha256').hexdigest())
