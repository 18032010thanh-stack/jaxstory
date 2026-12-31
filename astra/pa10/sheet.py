from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import os
src=Path(os.environ['RUNNER_TEMP'])/'astra'
out=Path('delivery')
out.mkdir(exist_ok=True)
names='Lead Orange Brunette LeftStudent Sport BlondDark BlondWhite Nerd CatBlack AuburnPlaid SkyBlue Redhead Davis Principal'.split()
def sheet(indices,cols,name):
 w=940*cols+60
 h=210+700*((len(indices)+cols-1)//cols)
 a=Image.new('RGB',(w,h),'#e5e9ed')
 d=ImageDraw.Draw(a)
 def label(x,y,t,size,c='#18304a',anchor='lm'):
  d.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size),fill=c,anchor=anchor)
 label(54,65,'TEACHER   /   C6',44)
 label(54,135,'Đối chiếu trang phục',36)
 label(w-55,67,'V1    /    BẢN MỚI',32,'#14645d','rm')
 for n,i in enumerate(indices):
  role=names[i]
  x=42+n%cols*940;y=190+n//cols*700
  d.rounded_rectangle((x,y,x+916,y+674),24,'#ffffff')
  label(x+30,y+47,f'{i+1:02}    '+{'Lead':'Lead · Nhân vật chính cũ','Redhead':'Redhead · Nhân vật chính mới','Principal':'Principal · Hiệu trưởng','Davis':'Thầy Davis'}.get(role,role),29)
  for v in (0,1):
   xx=x+24+v*444
   d.rounded_rectangle((xx,y+85,xx+424,y+607),14,('#f1f3f6' if not v or i>=14 else '#e5f3f0'))
   if v and i>=14:
    label(xx+212,y+345,'Giữ nguyên áo V1',27,'#607081','mm')
    continue
   im=Image.open(src/f'{role}-{v}.png').convert('RGBA')
   im.thumbnail((410,516),Image.Resampling.LANCZOS)
   a.paste(im,(xx+(424-im.width)//2,y+87),im)
   label(xx+212,y+640,['V1','BẢN MỚI'][v],24,['#45576a','#14645d'][v],'mm')
 a.save(out/name)
sheet(range(14),2,'Teacher-C6.png')
for j in range(0,14,4):sheet(range(j,min(j+4,14)),2,f'Cast-{j+1:02}.png')
for ver in (0,1): (out/f"Redhead-{ver}.png").write_bytes((src/f"Redhead-{ver}.png").read_bytes())
for staff in ['Davis','Principal']:
 (out/f'{staff}.png').write_bytes((src/f'{staff}-1.png').read_bytes())
