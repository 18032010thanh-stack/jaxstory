"""Complete S04 narrative caption and native-source visual QA. Muted scene proof only."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import os,sys,subprocess
D=Path(__file__).resolve().parent;T=D.parent;R=T.parent
sys.path.insert(0,str(T))
P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene04_r4');N=P/'native';O=P/'composite';O.mkdir(exist_ok=True)
FONT=os.environ.get('STORYTIME_DEJAVU_BOLD','DejaVuSans-Bold.ttf')
font=ImageFont.truetype(str(FONT),34)
keys=[(578,'HEARD'),(583,'THEN'),(595,'HIS'),(605,'PHONE'),(619,'RANG'),(631,'HI'),(643,'POOKIE'),(658,'BEAR'),(675,'500'),(708,'KIDS'),(725,'SCREAMED'),(746,'POOKIE'),(766,'BEAR')]
for f in range(578,781):
 im=Image.open((P/'school_graded' if 672<=f<=742 else N)/f'render_{f:04d}.png').convert('RGB');d=ImageDraw.Draw(im);word=next(t for n,t in reversed(keys) if n<=f)
 d.text((270,205 if f>=743 else 146),word,font=font,fill='#fffdfa',stroke_width=3,stroke_fill='#201813',anchor='mm');im.save(O/f'render_{f:04d}.png',compress_level=4)
actual=P/'Teacher_S04_F578-780_C6_scene_mute_60fps.mp4'
subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-framerate','60','-start_number','578','-i',str(O/'render_%04d.png'),'-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-an','-r','60','-frames:v','203',str(actual)],check=True)
