"""Validate the integer frame sequence, concatenate losslessly, decode every frame."""
import json, subprocess, hashlib, sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe
ff=get_ffmpeg_exe()
out=Path('delivery')
out.mkdir(exist_ok=True)
hd='--fullhd' in sys.argv
filename=out/('Ben-May-52-V2-FullHD-Silent.mp4' if hd else 'Ben-May-52-Silent.mp4')
plan=json.loads(Path('studio/ben-may-film/picture-plan.json').read_text())
if hd:
    from fullhd import plan
parts=sorted(Path('parts').glob('part-*.mp4'))
assert len(parts)==20
rows=[]
for i,p in enumerate(parts):
    assert p.stem==f'part-{i:02}'
    rows+=json.loads(p.with_suffix('.json').read_text())
assert [r[0] for r in rows]==list(range(5370))
assert all(p[1]<q[1] for p,q in zip(rows,rows[1:]))
Path('list.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
subprocess.run([ff,'-v','error','-f','concat','-safe','0','-i','list.txt',
                '-map','0:v:0','-c:v','copy','-an','-bsf:v','setts=pts=N*3000:dts=N*3000:duration=3000','-movflags','+faststart',
                '-video_track_timescale','90000',str(filename)],check=True)
# Check encoded frames including segment boundaries and produce review pages.
cuts={s['start'] for s in plan['shots']}
review={f for s in plan['shots'] for f in s['frames']}
images={}; still=[]; jumps=[]; prev=None
proc=subprocess.Popen([ff,'-xerror','-v','error','-i',str(filename),'-an','-vf','scale=144:256',
                       '-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
for n in range(5370):
    buf=proc.stdout.read(144*256*3)
    assert len(buf)==144*256*3,n
    pixels=np.frombuffer(buf,'u1').reshape(256,144,3).astype('i2')
    assert pixels.std()>8,n
    if prev is not None:
        change=float(abs(pixels-prev).mean())
        if n not in cuts and change>27:jumps.append([n,round(change,2)])
        if change<.05:still.append(n)
    prev=pixels
    if n in review:images[n]=Image.frombytes('RGB',(144,256),buf)
assert not proc.stdout.read() and proc.wait()==0
for offset in range(0,len(plan['shots']),8):
    page=Image.new('RGB',(432,8*276),'#112335')
    for j,s in enumerate(plan['shots'][offset:offset+8]):
        for k,n in enumerate(s['frames']):
            page.paste(images[n],(k*144,j*276))
            ImageDraw.Draw(page).text((k*144+5,j*276+258),f"C{s['scene']:02} / {n}",fill='white')
    page.save(out/f"final-{offset//8:02}.jpg",quality=92)
digest=hashlib.sha256(filename.read_bytes()).hexdigest()
report=dict(frames=5370,shots=len(plan['shots']),scenes=52,review=len(review),jumps=jumps,near_static=still,sha256=digest)
if hd:report.update(width=1080,height=1920,retakes=plan['retakes'])
(out/'report.json').write_text(json.dumps(report))
print('Frames 5370, shots',len(plan['shots']),'unexpected changes',jumps,'low change count',len(still),'sha256',digest)
