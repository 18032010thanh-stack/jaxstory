"""Complete S11 narrative caption and native-source visual QA. Muted scene proof only."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw, ImageFilter
import os,sys,hashlib,json,subprocess
D=Path(__file__).resolve().parent;T=D.parent;R=T.parent
sys.path.insert(0,str(T))
P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene11_r3');N=P/'native';O=P/'composite';O.mkdir(exist_ok=True)
FONT=Path(os.environ.get('DEJAVU_BOLD','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
font=ImageFont.truetype(str(FONT),34)
keys=[(2154,'A'),(2160,'THEN'),(2168,'THE'),(2177,'SPEAKERS'),(2194,'CRACKLED'),(2212,'MR'),(2227,'DAVIS'),(2246,'THIS'),(2253,'IS'),(2260,'SHINY'),(2280,'HEAD'),(2292,'MY'),(2301,'OFFICE'),(2323,'NOW')]
for f in range(2154,2359):
 im=Image.open(N/f'render_{f:04d}.png').convert('RGB')
 if f<2346:
  d=ImageDraw.Draw(im);word=next(t for n,t in reversed(keys) if n<=f);d.text((270,217 if 2210<=f<=2284 else 146),word,font=font,fill='#fffdfa',stroke_width=3,stroke_fill='#201813',anchor='mm')
 else:im=im.filter(ImageFilter.GaussianBlur(radius=1.0))
 im.save(O/f'render_{f:04d}.png',compress_level=4)
actual=P/'Teacher_S11_F2154-2358_C6_scene_mute_60fps.mp4'
subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-framerate','60','-start_number','2154','-i',str(O/'render_%04d.png'),'-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-an','-r','60','-frames:v','205',str(actual)],check=True)

subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(actual),'-f','null','-'],check=True)
print('Actual silent scene SHA256',hashlib.sha256(actual.read_bytes()).hexdigest())
