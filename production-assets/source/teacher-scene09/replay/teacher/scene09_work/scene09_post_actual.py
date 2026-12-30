"""Complete S09 narrative caption and native-source visual QA. Muted scene proof only."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import sys,hashlib,json,subprocess,os
D=Path(__file__).resolve().parent;T=D.parent;R=T.parent
sys.path.insert(0,str(T))
P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene09_r2');N=P/'native';O=P/'composite';O.mkdir(exist_ok=True)
FONT=Path(os.environ.get('STORYTIME_DEJAVU_BOLD','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
font=ImageFont.truetype(str(FONT),34)
keys=[(1682,'STUDENTS'),(1699,'THAT'),(1709,'WAS'),(1733,'A'),(1738,'LISTENING'),(1757,'TEST'),(1773,'I'),(1781,'RAISED'),(1793,'MY'),(1800,'HAND'),(1817,'SIR'),(1832,'IS'),(1839,'THE'),(1843,'BATHROOM'),(1865,'SONG'),(1877,'ON'),(1884,'THE'),(1889,'TEST'),(1905,'HE'),(1915,'SAID'),(1924,'POP'),(1936,'QUIZ'),(1956,'WHAT'),(1960,'DO'),(1965,'I'),(1970,'CALL'),(1980,'MY'),(1987,'WIFE')]
for f in range(1682,2000):
 im=Image.open(N/f'render_{f:04d}.png').convert('RGB');d=ImageDraw.Draw(im);word=next(t for n,t in reversed(keys) if n<=f)
 d.text((270,146),word,font=font,fill='#fffdfa',stroke_width=3,stroke_fill='#201813',anchor='mm');im.save(O/f'render_{f:04d}.png',compress_level=4)
actual=P/'Teacher_S09_F1682-1999_C6_scene_mute_60fps.mp4'
subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-framerate','60','-start_number','1682','-i',str(O/'render_%04d.png'),'-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-an','-r','60','-frames:v','318',str(actual)],check=True)
print('Actual-only silent scene SHA256',hashlib.sha256(actual.read_bytes()).hexdigest())
