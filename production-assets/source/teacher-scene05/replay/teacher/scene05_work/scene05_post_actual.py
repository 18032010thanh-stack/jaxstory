"""Complete S05 narrative caption and native-source visual QA. Muted scene proof only."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import os,sys,subprocess
D=Path(__file__).resolve().parent;T=D.parent;R=T.parent
sys.path.insert(0,str(T))
P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene05_r5');N=P/'native';O=P/'composite';O.mkdir(exist_ok=True)
FONT=os.environ.get('STORYTIME_DEJAVU_BOLD','DejaVuSans-Bold.ttf')
font=ImageFont.truetype(str(FONT),34)
keys=[(781,'BEAR'),(785,'HE'),(792,"DIDN'T"),(802,'HEAR'),(809,'US'),(818,'HE'),(826,'KEPT'),(835,'GOING'),(852,'THESE'),(862,'KIDS'),(871,'ARE'),(879,'IDIOTS'),(904,'I'),(909,"DON'T"),(914,'EVEN'),(926,'GRADE'),(940,'THEIR'),(948,'TESTS'),(976,'THROW'),(986,'THEM'),(993,'DOWN'),(1000,'THE'),(1008,'STAIRS'),(1032,'WHATEVER'),(1047,'LANDS'),(1059,'FIRST'),(1078,'GETS'),(1088,'AN'),(1095,'A')]
for f in range(781,1103):
 im=Image.open(N/f'render_{f:04d}.png').convert('RGB');d=ImageDraw.Draw(im);word=next(t for n,t in reversed(keys) if n<=f)
 d.text((270,146),word,font=font,fill='#fffdfa',stroke_width=3,stroke_fill='#201813',anchor='mm');im.save(O/f'render_{f:04d}.png',compress_level=4)
actual=P/'Teacher_S05_F781-1102_C6_scene_mute_60fps.mp4'
subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-framerate','60','-start_number','781','-i',str(O/'render_%04d.png'),'-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-an','-r','60','-frames:v','322',str(actual)],check=True)
