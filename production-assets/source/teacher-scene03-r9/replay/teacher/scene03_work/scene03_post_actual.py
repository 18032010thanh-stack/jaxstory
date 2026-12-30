"""Complete S03 narrative caption and native-source visual QA. Muted scene proof only."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import os,sys,subprocess
D=Path(__file__).resolve().parent;T=D.parent;R=T.parent
sys.path.insert(0,str(T))
P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene03_r9');N=P/'native';O=P/'composite';O.mkdir(exist_ok=True)
FONT=os.environ.get('STORYTIME_DEJAVU_BOLD','DejaVuSans-Bold.ttf')
font=ImageFont.truetype(str(FONT),34)
keys=[(400,'OFF'),(409,'FIRST'),(420,'HE'),(428,'WENT'),(435,'TO'),(437,'THE'),(442,'BATHROOM'),(468,'SINGING'),(483,'A'),(488,'LOVE'),(500,'SONG'),(516,'THE'),(526,'WHOLE'),(545,'SCHOOL'),(567,'HEARD')]
for f in range(400,578):
 im=Image.open(N/f'render_{f:04d}.png').convert('RGB');d=ImageDraw.Draw(im);word=next(t for n,t in reversed(keys) if n<=f)
 d.text((270,205 if f>=551 else 146),word,font=font,fill='#fffdfa',stroke_width=3,stroke_fill='#201813',anchor='mm');im.save(O/f'render_{f:04d}.png',compress_level=4)
actual=P/'Teacher_S03_F400-577_C6_scene_mute_60fps.mp4'
subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-framerate','60','-start_number','400','-i',str(O/'render_%04d.png'),'-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-an','-r','60','-frames:v','178',str(actual)],check=True)
