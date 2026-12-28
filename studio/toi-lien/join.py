"""Join native renders, then inspect the actual encoded timeline."""
import hashlib,json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw
from imageio_ffmpeg import get_ffmpeg_exe
import numpy as np
from story import SHOTS,TOTAL
out=Path('delivery')
out.mkdir(exist_ok=True)
movie=out/'Toi-lien-JAX-FullHD.mp4'
ff=get_ffmpeg_exe()
parts=sorted(Path('parts').glob('part-*.mp4'))
assert len(parts)==20
edges=[]
for i,p in enumerate(parts):
    assert p.stem==f'part-{i:02}'
    a,b=map(int,p.with_suffix('.txt').read_text().split())
    assert (a,b)==(TOTAL*i//20,TOTAL*(i+1)//20)
    edges.append(a)
Path('list.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
subprocess.run([ff,'-v','error','-f','concat','-safe','0','-i','list.txt','-map','0:v:0','-an',
                '-c:v','copy','-bsf:v','setts=pts=N*3000:dts=N*3000:duration=3000','-video_track_timescale',
                '90000','-movflags','+faststart',str(movie)],check=True)
cuts={s['start'] for s in SHOTS}
samples=[(s['start'],(s['start']+s['end'])//2,s['end']-1) for s in SHOTS]
keep={f for triplet in samples for f in triplet}
inspect=set(keep)
for edge in edges[1:]:inspect.update((edge-1,edge))
pipe=subprocess.Popen([ff,'-v','error','-xerror','-i',str(movie),'-an','-vf','scale=180:320:flags=lanczos',
                       '-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
images={};still=[];motion=[];prev=None
for f in range(TOTAL):
    buf=pipe.stdout.read(180*320*3)
    im=np.frombuffer(buf,'u1').reshape(320,180,3).astype('i2')
    assert im.std()>8,f
    if f not in cuts:
        diff=abs(im-prev).mean()
        if diff>26:motion.append([f,round(float(diff),2)])
        if diff<.05:still.append(f)
    if f in inspect:images[f]=Image.frombytes('RGB',(180,320),buf)
    prev=im
assert not pipe.stdout.read() and pipe.wait()==0
for i in range(0,len(samples),6):
    page=Image.new('RGB',(540,342*6),'#102330')
    for y,triple in enumerate(samples[i:i+6]):
        for x,f in enumerate(triple):
            page.paste(images[f],(x*180,y*342))
            ImageDraw.Draw(page).text((x*180+5,y*342+322),f"{SHOTS[i+y]['name']} / {f}",fill='white')
    page.save(out/f'proof-{i//6:02}.jpg',quality=92)
page=Image.new('RGB',(4*365,5*342),'#102330')
for i,n in enumerate(edges[1:]):
    x,y=i%4*365,i//4*342
    page.paste(images[n-1],(x,y));page.paste(images[n],(x+180,y))
    ImageDraw.Draw(page).text((x,y+322),str(n),fill='white')
page.save(out/'edges.jpg',quality=91)
report=dict(frames=TOTAL,shots=len(SHOTS),scenes=len({s['scene'] for s in SHOTS}),review=len(keep),
            jumps=motion,near_static=still,sha256=hashlib.sha256(movie.read_bytes()).hexdigest())
print(report)
(out/'report.json').write_text(json.dumps(report,indent=1)+'\n')
