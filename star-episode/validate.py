"""Check the independently reconstructed edit and the delivered stream."""
import json
import subprocess
import sys
from bisect import bisect_right
import numpy as np
from story import CUTS, FPS, TOTAL, build, counter

assert FPS==30 and TOTAL==794 and len(CUTS)==21
assert all(a<b for a,b in zip(CUTS,CUTS[1:]))
assert [counter(x) for x in (0,12,21,258,733,794)]==['97','98','99','98','gain41','1000000']
for frame in range(TOTAL):
    shot=build(bisect_right(CUTS,frame),frame)
    assert shot.objects
    assert all(np.isfinite(m).all() and np.linalg.det(m[:3,:3])!=0 for _,_,m,_,_ in shot.objects)
print('20 reconstructed shots; 794 frames at source rate; count and poses verified')
if len(sys.argv)>1:
    d=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',sys.argv[1]]))
    v=next(x for x in d['streams'] if x['codec_type']=='video')
    a=next(x for x in d['streams'] if x['codec_type']=='audio')
    assert (v['width'],v['height'],v['codec_name'],v['r_frame_rate'],int(v['nb_frames']))==(1080,1920,'h264','30/1',TOTAL)
    assert abs(float(v['duration'])-TOTAL/FPS)<.0002 and abs(float(a['duration'])-TOTAL/FPS)<.08
    print('1080 × 1920 MP4, 794 frames, audio stream verified')
