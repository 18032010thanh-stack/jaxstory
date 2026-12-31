"""A restricted native retake never overwrites the already approved part of the scene."""
from pathlib import Path as P
import subprocess as sp,hashlib
from curb_splice import ys
def bounded(old,new,dest,prefix,length,total):
 before=ys(old);patch=ys(new);assert len(before)==total and len(patch)==length
 after=prefix+length;assert 0<=prefix<after<=total
 if prefix and after<total:filters=f'[0:v]split[u][v];[u]trim=end_frame={prefix},setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[v]trim=start_frame={after},setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[z]'
 elif prefix:filters=f'[0:v]trim=end_frame={prefix},setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[z]'
 else:filters=f'[1:v]setpts=PTS-STARTPTS[a];[0:v]trim=start_frame={after},setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[z]'
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(old),'-i',str(new),'-filter_complex',filters,'-map','[z]','-an','-pix_fmt','yuv420p','-c:v','libx264','-threads','3','-qp','0','-preset','fast','-video_track_timescale','15360',str(dest)],check=True)
 want=before[:prefix]+patch+before[after:];assert ys(dest)==want;return dict(method='Lossless native edit; every prior + replacement decoded YUV picture verified',prefix_samples=prefix,patch_samples=length,suffix_samples=total-after,patch_sha256=hashlib.sha256(new.read_bytes()).hexdigest(),result_sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
