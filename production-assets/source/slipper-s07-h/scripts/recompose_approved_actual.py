"""Exact current provisional H encoded-picture routing from local actual G
generated video and current H authored captioned pictures. NO user reference
media. Streaming raw planes, no large decoded temporary YUV file."""
from pathlib import Path
import argparse,hashlib,subprocess as sp,tempfile,json
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--baseline-g-actual',type=Path,required=True);p.add_argument('--current-captioned',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert H(a.baseline_g_actual)=='8a85736fcf68f8f5c80b1d92e5b405ddbc168a62aa742d6b9818be9921556a56'
assert not a.output.exists();a.output.parent.mkdir(exist_ok=True,parents=True)
F=['ffmpeg','-hide_banner','-v','error','-y','-threads','2'];W,H0=432,768;N=615;size=W*H0*3//2
with tempfile.TemporaryDirectory(prefix='slipper_H_actual_stream_',dir=a.output.parent) as d:
 D=Path(d);patch=[]
 for lo,n in [(2046,145),(2474,22)]:
  q=D/f'H_patch_{lo}.mp4';sp.run(F+['-framerate','60','-start_number',str(lo),'-i',str(a.current_captioned.resolve()/'f%05d.png'),'-frames:v',str(n),'-an','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-movflags','+faststart',str(q)],check=True);patch.append(q)
 base=sp.Popen(F+['-i',str(a.baseline_g_actual.resolve()),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=sp.PIPE)
 news=[sp.Popen(F+['-i',str(q),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=sp.PIPE)for q in patch]
 enc=sp.Popen(F+['-f','rawvideo','-pixel_format','yuv420p','-video_size',f'{W}x{H0}','-framerate','60','-i','-','-frames:v',str(N),'-an','-c:v','libx264','-preset','veryfast','-qp','0','-pix_fmt','yuv420p','-movflags','+faststart',str(a.output.resolve())],stdin=sp.PIPE)
 def read(q):v=q.stdout.read(size);assert len(v)==size;return v
 for f in range(1936,2551):
  y=read(base)
  if 2046<=f<=2190:y=read(news[0])
  elif 2474<=f<=2495:y=read(news[1])
  enc.stdin.write(y)
 enc.stdin.close();assert enc.wait()==0
 for q in (base,*news):assert not q.stdout.read(1) and q.wait()==0
 out_hash=H(a.output);assert out_hash=='3d0ea23c278966032b38b88b7b59db7eb201b5610249dae42fa4c3f6e9979b48'
 sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-i',str(a.output),'-f','null','-'],check=True)
 print('Exact current provisional H silent actual MP4',out_hash,flush=True)
