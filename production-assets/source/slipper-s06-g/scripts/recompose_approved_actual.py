"""Optional exact current S06-G encoded-picture assembly from local approved F
generated actual video plus current actual G captioned pictures. NEVER source
reference footage. Distributable current full replay does not need old F video.
"""
import argparse,hashlib,subprocess as sp,tempfile,shutil
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--baseline-f-actual',type=Path,required=True,help='Existing locally authorized actual prior F generated picture video (exact checksum required).')
p.add_argument('--current-captioned',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert sha(a.baseline_f_actual)=='0484f60e96059acb263b24523e1822ae4537c8f0833e841f2a8f088da81396e1','Exact prior F actual output required'
assert not a.output.exists(),'Use separate new actual-only output'
a.output.parent.mkdir(parents=True,exist_ok=True)
FF=['ffmpeg','-hide_banner','-v','error','-n','-threads','2'];W,H=432,768;N=333;SIZE=W*H*3//2
with tempfile.TemporaryDirectory(prefix='slipper_s06_actual_only_') as d:
 R=Path(d);patch=[]
 for lo,count in ((1683,71),(1816,61)):
  x=R/f'patch_{lo}.mp4';sp.run(FF+['-framerate','60','-start_number',str(lo),'-i',str(a.current_captioned.resolve()/'f%05d.png'),'-frames:v',str(count),'-an','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-movflags','+faststart',str(x)],check=True);patch.append(x)
 parts=[]
 for i,(source,k,n)in enumerate(((a.baseline_f_actual,'trim=end_frame=80',80),(patch[0],None,71),(a.baseline_f_actual,'trim=start_frame=151:end_frame=213',62),(patch[1],None,61),(a.baseline_f_actual,'trim=start_frame=274:end_frame=333',59))):
  y=R/f'part_{i}.yuv';q=['-i',str(source)]+(['-vf',k] if k else [])+['-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p',str(y)];sp.run(FF+q,check=True);assert y.stat().st_size==n*SIZE;parts.append(y)
 allY=R/'all.yuv'
 with allY.open('wb')as o:
  for y in parts:
   with y.open('rb')as f:shutil.copyfileobj(f,o,1024*1024)
 assert allY.stat().st_size==N*SIZE
 intermediate=R/'actual_native.mp4';sp.run(FF+['-f','rawvideo','-pixel_format','yuv420p','-video_size',f'{W}x{H}','-framerate','60','-i',str(allY),'-an','-c:v','libx264','-preset','veryfast','-qp','0','-pix_fmt','yuv420p','-movflags','+faststart',str(intermediate)],check=True)
 cat=R/'concat.ffconcat';cat.write_text("ffconcat version 1.0\nfile '"+str(intermediate)+"'\n");sp.run(FF+['-f','concat','-safe','0','-i',str(cat),'-map','0:v:0','-c:v','copy','-an','-movflags','+faststart',str(a.output.resolve())],check=True)
 sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(a.output.resolve()),'-f','null','-'],check=True)
 print('Reconstructed actual silent MP4',sha(a.output),flush=True)
