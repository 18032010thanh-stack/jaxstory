"""Read the user's existing project comparison and retain its original-audio track only."""
import os,json,subprocess as sp,hashlib
from pathlib import Path
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
assert os.environ.get('GITHUB_ACTIONS')=='true'
cv.setNumThreads(1)
out=Path('delivery');out.mkdir(exist_ok=True)
orig='teacher-comparison/TEACHER-Goc-V1-V2.mp4'
stages=[(1,0,120),(5,496,695),(8,949,1083)]
def run(*args):
 sp.run(['ffmpeg','-v','error','-y','-nostdin',*map(str,args)],check=True)
def meta(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
def track(p):
 return cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2]) if hasattr(cv,'CAP_PROP_N_THREADS') else cv.VideoCapture(str(p))
def stitch(tag,dest):
 Path('join').write_text(''.join(f"file 'scenes/{n:02}-{tag}.mp4'\nduration {(b-a)/30:.10f}\n" for n,a,b in stages))
 run('-f','concat','-safe',0,'-i','join','-an','-c:v','copy','-movie_timescale',48000,'-video_track_timescale',60000,'-movflags','+faststart',dest)
def mux(src,filename):
 run('-i',src,'-i','selected.wav','-map','0:v','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-movie_timescale',48000,'-video_track_timescale',60000,'-movflags','+faststart',out/filename)
assert len(meta(orig))==4
assert meta(orig)[2]['tags']['handler_name']=='Gốc'
pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',orig,'-map','0:a:1','-vn','-ac','2','-ar','48000','-f','s16le','-']),np.int16).reshape(-1,2)
import wave
with wave.open('selected.wav','wb') as f:
 f.setparams((2,2,48000,0,'NONE','NONE'))
 for n,a,b in stages:f.writeframes(pcm[a*1600:b*1600].tobytes())
stitch('AV','native.mp4');stitch('mute',out/'TEACHER-mute.mp4');mux('native.mp4','TEACHER-camera.mp4')
S=track(orig);N=track('native.mp4')
write=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','1920x1200','-r','30','-pix_fmt','bgr24','-i','-','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-video_track_timescale','60000','versus.mp4'],stdin=sp.PIPE)
from functools import lru_cache
@lru_cache(None)
def banner(n,hold,active):
 im=Image.new('RGB',(1920,90),'#10151e');d=ImageDraw.Draw(im)
 for x,name,c,label in [(20,'GỐC','#F5C469','TẠM DỪNG' if hold else ''),(654,'V2 HIỆN TẠI','#B5C4EF',f'CẢNH {n:02}'),(1288,'V2 THỬ MÁY','#71E4C7',{1:'XOẮN • VÒNG CUNG',5:'BÁM TỜ GIẤY',8:'DOLLY ZOOM'}[n] if active else 'GIỮ GÓC CŨ')]:
  d.rounded_rectangle((x,24,x+7,65),3,fill=c)
  ff='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
  d.text((x+25,44),name,fill='white',anchor='lm',font=ImageFont.truetype(ff,35))
  d.text((x+602,46),label,fill=c,anchor='rm',font=ImageFont.truetype(ff,22))
 return np.asarray(im)[:,:,::-1]
proof={}
for n,a,b in stages:
 S.set(cv.CAP_PROP_POS_FRAMES,a)
 rows={r['output']:r for r in map(json.loads,Path(f'scenes/scene-{n}.jsonl').read_text().splitlines())}
 assert sorted(rows)==list(range(a,b))
 for i in range(a,b):
  ok,frame=S.read();good,new=N.read();assert ok and good
  active=i<31 or 589<=i<=694 or 995<=i<=1062
  if i in (0,19,602,612,624,643,690,1003,1027,1056):
   proof[i]=cv.resize(new,(225,400),interpolation=cv.INTER_AREA)
  frame[:90]=banner(n,rows[i]['new_beated_frame']>0,active)
  frame[90:1178,654:1266]=frame[90:1178,1288:1900].copy()
  frame[90:1178,1288:1900]=cv.resize(new,(612,1088),interpolation=cv.INTER_AREA)
  frame[1178:]=(30,21,16)
  for x,col in zip([20,654,1288],[(105,196,245),(239,196,181),(199,228,113)]):
   frame[1186:1190,x:x+612]=(58,47,37)
   frame[1186:1190,x:x+round(612*(i-a+1)/(b-a))]=col
  write.stdin.write(frame.tobytes())
write.stdin.close();assert write.wait()==0
S.release();N.release()
mux('versus.mp4','TEACHER-compare.mp4')
pics=list(proof.values())
cv.imwrite(str(out/'frames.jpg'),np.vstack([np.hstack(pics[:5]),np.hstack(pics[5:])]))
report={}
for p in out.glob('*.mp4'):
 st=meta(p);v=st[0]
 assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==453
 if len(st)>1:assert abs(float(st[1]['duration'])-15.1)<.002
 pts=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts','-of','csv=p=0',str(p)])
 assert sorted(map(int,pts.splitlines()))==list(range(0,453*2000,2000))
 run('-xerror','-i',p,'-f','null','-')
 report[p.name]=[v['width'],v['height'],v['duration'],len(st),hashlib.sha256(p.read_bytes()).hexdigest()]
print(report)
(out/'technical.json').write_text(json.dumps(report,indent=2))
