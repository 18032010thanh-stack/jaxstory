"""Check matched samples, present the three approaches, and keep raw timing data."""
import json, statistics, subprocess, os
from pathlib import Path
import imageio_ffmpeg as ff
from PIL import Image, ImageDraw, ImageFont
import tiktoken

src=Path("results")
dst=Path("publish")
dst.mkdir(exist_ok=True)
tags=["V1","Next","Hybrid"]
summary={}
raw={}
for tag in tags:
    parts=[json.loads((src/f"{tag}-{i}.json").read_text()) for i in range(1,6)]
    assert all(len(p['times'])==60 for p in parts)
    times=[t for p in parts for t in p['times']]
    setup=[p['setup'] for p in parts]
    raw[tag]=dict(seconds=times,setup=setup)
    summary[tag]={'frame_seconds':round(sum(times),4),
        'median_ms':round(1000*statistics.median(times),2),
        'setup_seconds_five_processes':round(sum(setup),3),
        'total_including_setup':round(sum(setup)+sum(times),3)}
    raw[tag]['timeline']=[p['timeline'] for p in parts]
    raw[tag]['pose']=[v for p in parts for v in p['poses']]
    if tag=='Hybrid':
        splits=[v for p in parts for v in p['components']]
        assert len(splits)==300
        summary[tag]['component_seconds']=dict(zip(['evaluate','transfer_and_queue','JAX_draw_and_read'],[round(sum(x),4) for x in zip(*splits)]))
        raw[tag]['components']=splits
assert raw['V1']['timeline']==raw['Next']['timeline']==raw['Hybrid']['timeline']
assert len(raw['Next']['pose'])==len(raw['Hybrid']['pose'])==300
different=[i for i,(x,y) in enumerate(zip(raw['Next']['pose'],raw['Hybrid']['pose'])) if x!=y]
summary['matching_poses']=300-len(different)
summary['pose_mismatch_frames']=different
summary['cpu']=[(src/f'cpu-{i}.txt').read_text().strip() for i in range(1,6)]
enc=tiktoken.get_encoding('o200k_base')
sizes={f:len(enc.encode((Path('lab')/f).read_text())) for f in
       ['motion.py','beat.py','town.py','bridge.py','hybrid.py','legacy.py']}
summary['o200k_base']=dict(files=sizes,direction=sizes['beat.py']+sizes['motion.py'],
                         set=sizes['town.py'],adapters=dict(V1=sizes['legacy.py'],Next=sizes['bridge.py'],Hybrid=sizes['bridge.py']+sizes['hybrid.py']))
summary['notes']=[
 'CPU frame timer includes pose, mesh transfer and image readback. Cycles uses PNG output, JAX uses RAM. Encoding, QA hashing, tools installation and scheduling excluded.',
 'Five consecutive 60-frame sections. Same machine per section for all three. Hybrid reuses static town commands. V1 uses the previous renderer as written.',
 'Poses compare world transforms plus deformed limb vertices rounded to 4 decimals. Timeline compares the ordered camera parameters and expression cues.',
 'Source counts include comments and whitespace. Shared direction and set are counted separately. Adapters are incremental code, excluding the pre-existing engine, harness, workflows and dependencies. These are not chat billing figures.'
]
print(json.dumps(summary,ensure_ascii=False),flush=True)
(dst/'benchmark.json').write_text(json.dumps(dict(summary=summary,samples=raw),indent=2))

def run(*args):
    subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-y',*map(str,args)],check=True)
def check(path):
    n,seconds=ff.count_frames_and_secs(str(path))
    assert (n,round(seconds,3))==(300,10.0),(path,n,seconds)

for tag in tags:
    listing=src/f'{tag}.txt'
    listing.write_text(''.join(f"file '{tag}-{i}.mp4'\n" for i in range(1,6)))
    run('-f','concat','-safe','0','-i',listing,'-c','copy','-movflags','+faststart',dst/f'{tag}.mp4')
    check(dst/f'{tag}.mp4')

def font(px):
    return ImageFont.truetype('A/fonts/DejaVuSans.ttf',px)
def bold(px):
    return ImageFont.truetype('A/fonts/Montserrat-800.ttf',px)
header=Image.new('RGB',(1620,104),'#101929')
paint=ImageDraw.Draw(header)
for i,(title,sub,color) in enumerate([
    ('01   JAX V1','Khớp cứng  /  Mặt V1','#96c5ff'),
    ('02   BLENDER','Blocky  /  Cycles CPU  /  Mặt HD','#ffb271'),
    ('03   KẾT HỢP','Blocky  /  JAX render  /  Mặt HD','#63e9c3')]):
    x=i*540
    paint.rectangle((x+6,99,x+534,103),fill=color)
    paint.text((x+270,32),title,anchor='mm',font=bold(30),fill=color)
    paint.text((x+270,72),sub,anchor='mm',font=font(21),fill='#f4f6fc')
header.save(src/'top.png')
run('-i',dst/'V1.mp4','-i',dst/'Next.mp4','-i',dst/'Hybrid.mp4','-i',src/'top.png',
    '-filter_complex','[0:v][1:v][2:v]hstack=inputs=3,pad=1620:1064:0:104[main];[main][3:v]overlay=0:0:repeatlast=1',
    '-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','fast','-movflags','+faststart',dst/'Three.mp4')
check(dst/'Three.mp4')
run('-i',dst/'Three.mp4','-filter_complex','fps=7,scale=648:426:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=4','-loop','0',dst/'Three.gif')
# Native-time, aligned stills with frame labels.
strip=Image.new('RGB',(1620,4*588),'#101929')
pen=ImageDraw.Draw(strip)
for k,i in enumerate((32,83,101,119,166,195,246,282)):
    run('-ss',str(i/30),'-i',dst/'Three.mp4','-frames:v','1','-vf','scale=810:532:flags=lanczos',src/'panel.png')
    x,y=k%2*810,k//2*588
    strip.paste(Image.open(src/'panel.png'),(x,y))
    pen.text((x+405,y+556),f'{i/30:.2f} s    /    {i:03d}',font=font(22),fill='#e9ecf3',anchor='mm')
strip.save(dst/'Contact.jpg',quality=94)
