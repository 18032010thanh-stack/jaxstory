"""Preserve decoded YUV identity of all 64 pre-cut pictures, with a stream-copy path whenever the source cut is an IDR."""
import json,subprocess as sp,hashlib
from pathlib import Path as P
def go(args):return sp.check_output(args,stderr=sp.STDOUT)
def frames(p):
 return json.loads(go(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=key_frame,pict_type','-of','json',str(p)]))['frames']
def ys(p):
 b=go(['ffmpeg','-v','error','-i',str(p),'-map','0:v:0','-an','-pix_fmt','yuv420p','-f','framemd5','-']).decode()
 return [q.split(',')[-1].strip() for q in b.splitlines() if not q.startswith('#') and ',' in q]
def splice(old,tail,p):
 tmp=p.parent;f1=frames(old);f2=frames(tail);assert len(f1)==79 and len(f2)==15
 want=ys(old)[:64]+ys(tail);strategy=''
 if int(f1[64]['key_frame'])==1:
  try:
   go(['ffmpeg','-v','error','-y','-i',str(old),'-c:v','copy','-an','-f','segment','-segment_times','4.266666667','-segment_time_delta','0.001','-reset_timestamps','1',str(tmp/'curb-prefix-%02d.mp4')])
   prefix=tmp/'curb-prefix-00.mp4';assert len(frames(prefix))==64
   ck=tmp/'prefix-edit.ffconcat';ck.write_text("ffconcat version 1.0\nfile '"+str(prefix)+"'\nduration 4.266666667\nfile '"+str(tail)+"'\nduration 1.000000000\n")
   go(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(ck),'-c:v','copy','-an','-video_track_timescale','15360','-movflags','+faststart',str(p)]);assert ys(p)==want
   strategy='stream-copy at verified IDR; all 79 decoded pictures exact'
  except Exception:strategy=''
 if not strategy:
  go(['ffmpeg','-v','error','-y','-i',str(old),'-i',str(tail),'-filter_complex','[0:v]trim=end_frame=64,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]','-map','[v]','-c:v','libx264','-threads','3','-pix_fmt','yuv420p','-qp','0','-preset','fast','-movflags','+faststart',str(p)]);assert ys(p)==want
  strategy='lossless splice of all 79 exact decoded yuv420p pictures; normalize mobile preview only at final export';(tmp/'NORMALIZE').touch()
 return {'method':strategy,'old_prefix':64,'new_tail':15,'prefix_yuv_md5':want[:64],'tail_yuv_md5':want[64:],'new_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
