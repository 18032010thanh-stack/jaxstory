"""Complete S02 narrative caption and native-source visual QA. Muted scene proof only."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import os,sys,subprocess
D=Path(__file__).resolve().parent;T=D.parent;R=T.parent
sys.path.insert(0,str(T))
P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene02_r8');N=P/'native';O=P/'composite';O.mkdir(exist_ok=True)
FONT=os.environ.get('STORYTIME_DEJAVU_BOLD','DejaVuSans-Bold.ttf')
font=ImageFont.truetype(str(FONT),34)
keys=[(240,'SCHOOL'),(244,'HE'),(249,'WORE'),(259,'THE'),(266,'SCHOOL'),(280,'MIC'),(292,'FOR'),(300,'MORNING'),(312,'ANNOUNCEMENTS'),(338,'AND'),(346,'FORGOT'),(362,'TO'),(370,'TURN'),(377,'IT'),(384,'OFF')]
for f in range(240,400):
 im=Image.open(N/f'render_{f:04d}.png').convert('RGB');d=ImageDraw.Draw(im);word=next(t for n,t in reversed(keys) if n<=f)
 d.text((270,146),word,font=font,fill='#fffdfa',stroke_width=3,stroke_fill='#201813',anchor='mm');im.save(O/f'render_{f:04d}.png',compress_level=4)
actual=P/'Teacher_S02_F240-399_C6_scene_mute_60fps.mp4'
subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-framerate','60','-start_number','240','-i',str(O/'render_%04d.png'),'-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-an','-r','60','-frames:v','160',str(actual)],check=True)
