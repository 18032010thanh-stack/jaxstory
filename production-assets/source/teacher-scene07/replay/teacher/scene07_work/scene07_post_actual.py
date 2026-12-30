"""Complete S07 narrative caption and native-source visual QA. Muted scene proof only."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import sys,hashlib,json,subprocess,os
D=Path(__file__).resolve().parent;T=D.parent;R=T.parent
sys.path.insert(0,str(T))
P=D/(sys.argv[1] if len(sys.argv)>1 else 'scene07_r4');N=P/'native';O=P/'composite';O.mkdir(exist_ok=True)
FONT=Path(os.environ.get('STORYTIME_DEJAVU_BOLD','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
font=ImageFont.truetype(str(FONT),34)
keys=[(1243,'STAIRCASE'),(1248,'THEN'),(1258,'HE'),(1263,'SAID'),(1275,'AND'),(1282,'THE'),(1287,'PRINCIPAL'),(1310,'MR'),(1326,'SHINY'),(1343,'HEAD'),(1359,'I'),(1367,'CAN'),(1373,'FIX'),(1382,'MY'),(1392,'HAIR'),(1405,'IN'),(1410,'HIS'),(1416,'REFLECTION'),(1445,'THE'),(1452,'PRINCIPAL'),(1474,'SPAT'),(1489,'OUT'),(1496,'HIS'),(1503,'COFFEE')]
for f in range(1243,1518):
 im=Image.open(N/f'render_{f:04d}.png').convert('RGB')
 # Source story memory has a motivated pink/lavender ambient wash, not new character pigmentation.
 # Original 3D raw retains the exact same wardrobe, skin, lights and scene materials. Deterministic mild color grading.
 if 1355<=f<1442:
  import numpy as np
  arr=np.asarray(im,dtype=np.float32);arr=arr*np.array([1.025,.94,1.075],dtype=np.float32)+np.array([2.,0.,6.],dtype=np.float32)
  im=Image.fromarray(np.uint8(np.clip(arr,0,255)),'RGB')
 d=ImageDraw.Draw(im);word=next(t for n,t in reversed(keys) if n<=f)
 d.text((270,146),word,font=font,fill='#fffdfa',stroke_width=3,stroke_fill='#201813',anchor='mm');im.save(O/f'render_{f:04d}.png',compress_level=4)
actual=P/'Teacher_S07_F1243-1517_C6_scene_mute_60fps.mp4'
subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-framerate','60','-start_number','1243','-i',str(O/'render_%04d.png'),'-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-an','-r','60','-frames:v','275',str(actual)],check=True)
print('Actual-only silent scene SHA256',hashlib.sha256(actual.read_bytes()).hexdigest())
