"""Assemble only the requested retakes, retaining the original durations, in scene order."""
from cuts_v2 import CAM,spans
from pathlib import Path
import subprocess, json, hashlib
from imageio_ffmpeg import get_ffmpeg_exe
import numpy as np
ff=get_ffmpeg_exe()
dst=Path('review')
dst.mkdir(exist_ok=True)
video=dst/'Ben-May-14-V2-Silent.mp4'
paths=[]
offset=0;chapters=[];cuts=set()
for i in CAM:
    part=Path(f'parts/c{i:02}.mp4')
    paths.append(f"file '{part}'\n")
    row=json.loads(part.with_suffix('.json').read_text())
    a,b=spans(i)[0][0],spans(i)[-1][1]
    assert [row['scene'],row['start'],row['end']]==[i,a,b]
    cuts.update(offset+l-a for l,r in spans(i))
    print(i,offset,round(offset/30,2),b-a,row['changes'])
    chapters.append(dict(scene=i,preview=offset,original=a,frames=b-a))
    offset+=b-a
    part.with_suffix('.jpg').replace(dst/part.with_suffix('.jpg').name)
Path('play.txt').write_text(''.join(paths))
subprocess.run([ff,'-v','error','-f','concat','-safe','0','-i','play.txt','-map','0:v:0','-an','-c:v','copy',
                '-bsf:v','setts=pts=N*3000:dts=N*3000:duration=3000','-video_track_timescale','90000',
                '-movflags','+faststart',str(video)],check=True)
p=subprocess.Popen([ff,'-v','error','-xerror','-i',str(video),'-vf','scale=108:192','-an','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
prev=None; changes=[];still=[]
for n in range(offset):
    im=np.frombuffer(p.stdout.read(108*192*3),np.uint8).reshape(192,108,3).astype(np.int16)
    assert im.std()>8,n
    if n not in cuts:
        diff=abs(im-prev).mean()
        if diff>28:changes.append([n,round(float(diff),2)])
        if diff<.05:still.append(n)
    prev=im
assert not p.stdout.read() and p.wait()==0
digest=hashlib.sha256(video.read_bytes()).hexdigest()
report=dict(frames=offset,shots=len(cuts),chapters=chapters,jumps=changes,near_static=still,sha256=digest)
print(report)
(dst/'report.json').write_text(json.dumps(report,indent=1)+'\n')
