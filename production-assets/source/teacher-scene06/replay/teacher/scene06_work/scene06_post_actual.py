"""Complete S06 narrative caption and native-source visual QA. Muted scene proof only."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import sys,hashlib,json,subprocess,os
D=Path(__file__).resolve().parent;T=D.parent;R=T.parent
sys.path.insert(0,str(T))
P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene06_r6');N=P/'native';O=P/'composite';O.mkdir(exist_ok=True)
FONT=Path(os.environ.get('STORYTIME_DEJAVU_BOLD','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
font=ImageFont.truetype(str(FONT),34)
keys=[(1103,'A'),(1106,'I'),(1114,'SAID'),(1126,'BRO'),(1140,'I'),(1152,'STUDIED'),(1167,'ALL'),(1181,'WEEK'),(1196,'FOR'),(1205,'A'),(1215,'STAIRCASE')]
for f in range(1103,1243):
 im=Image.open(N/f'render_{f:04d}.png').convert('RGB');d=ImageDraw.Draw(im);word=next(t for n,t in reversed(keys) if n<=f)
 d.text((270,146),word,font=font,fill='#fffdfa',stroke_width=3,stroke_fill='#201813',anchor='mm');im.save(O/f'render_{f:04d}.png',compress_level=4)
actual=P/'Teacher_S06_F1103-1242_C6_scene_mute_60fps.mp4'
subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-framerate','60','-start_number','1103','-i',str(O/'render_%04d.png'),'-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-an','-r','60','-frames:v','140',str(actual)],check=True)
print('Actual-only silent scene SHA256',hashlib.sha256(actual.read_bytes()).hexdigest())
