from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,hashlib,json,sys,zipfile,io
src=Path(sys.argv[1]);p=Path(sys.argv[2]);p.mkdir(exist_ok=False)
H=lambda b:hashlib.sha256(b).hexdigest();assert H(src.read_bytes())=='26bebd0499d2760067a26cdc307b5ca82acd3618005fcf679bd1ed36ecd2754e'
W,Ht=216,384
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size=13)
def frames(nums):
 filt='select='+ '+'.join(f'eq(n\\,{2*i})'for i in sorted(nums))+f',scale={W}:{Ht}'
 q=subprocess.run(['ffmpeg','-hide_banner','-v','error','-i',str(src),'-vf',filt,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
 n=W*Ht*3;assert len(q)==n*len(nums),(len(q),len(nums))
 return {f:Image.frombytes('RGB',(W,Ht),q[j*n:(j+1)*n])for j,f in enumerate(sorted(nums))}
groups={'Grandma source appearance':[0,8,16,164,180,192,202,214,226,238,260,319],
 'Green-shirt adult source recurrence':[62,73,90,101,723,790,817,835,855,870,890,950]}
z=frames(set(sum(groups.values(),[])))
for name,ns in groups.items():
 can=Image.new('RGB',(6*W+24,2*(Ht+26)+35),(236,233,226));d=ImageDraw.Draw(can);d.text((6,6),name+' | actual original source only; role correspondence must be verified',font=font,fill='black')
 for j,f in enumerate(ns):
  x=5+(j%6)*(W+3);y=30+(j//6)*(Ht+26);d.text((x,y),f'n{f} / source {2*f} / {f/30:.2f}s',font=font,fill='black');can.paste(z[f],(x,y+20))
 can.save(p/('grandma-source-views.jpg' if name.startswith('Grandma')else 'stranger-source-views.jpg'),quality=94)
print('Source-only exact role view board, no character generation or render')
