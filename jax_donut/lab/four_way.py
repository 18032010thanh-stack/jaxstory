"""Check matched samples, present the four approaches, and keep raw timing data."""
import json, statistics, subprocess, os
from pathlib import Path
import imageio_ffmpeg as ff
from PIL import Image, ImageDraw, ImageFont
import tiktoken

src=Path("results")
dst=Path("publish")
dst.mkdir(exist_ok=True)
tags=["V1","Next","Hybrid","R6"]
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
    if tag=='R6':
        rows=[check for p in parts for check in p['checks']]
        assert len(rows)==300
        raw[tag]['checks']=rows
        for key in ['ankle_z_error','sole_error','brace_error','grip_error','leg_min_y','rigid_error']:
            values=[x[key] for x in rows if key in x]
            summary[tag][key]=dict(n=len(values),min=min(values),max=max(values))
        for metric in ('ankle_z_error','sole_error','brace_error','grip_error','rigid_error'):
            assert summary[tag][metric]['max']<1e-4,(metric,summary[tag][metric])
        assert summary[tag]['leg_min_y']['min'] > -1e-4
    if tag=='Hybrid':
        splits=[v for p in parts for v in p['components']]
        assert len(splits)==300
        summary[tag]['component_seconds']=dict(zip(['evaluate','transfer_and_queue','JAX_draw_and_read'],[round(sum(x),4) for x in zip(*splits)]))
        raw[tag]['components']=splits
assert raw['V1']['timeline']==raw['Next']['timeline']==raw['Hybrid']['timeline']==raw['R6']['timeline']
assert len(raw['Next']['pose'])==len(raw['Hybrid']['pose'])==300
different=[i for i,(x,y) in enumerate(zip(raw['Next']['pose'],raw['Hybrid']['pose'])) if x!=y]
summary['matching_poses']=300-len(different)
summary['pose_mismatch_frames']=different
summary['cpu']=[(src/f'cpu-{i}.txt').read_text().strip() for i in range(1,6)]
enc=tiktoken.get_encoding('o200k_base')
sizes={f:len(enc.encode((Path('lab')/f).read_text())) for f in
       ['motion.py','beat.py','town.py','bridge.py','hybrid.py','legacy.py','r6.py','r6_take.py']}
summary['o200k_base']=dict(files=sizes,direction=sizes['beat.py']+sizes['motion.py'],
                         set=sizes['town.py'],r6_extra_direction=sizes['r6_take.py'],adapters=dict(R6=sizes['r6.py'],V1=sizes['legacy.py'],Next=sizes['bridge.py'],Hybrid=sizes['bridge.py']+sizes['hybrid.py']))
summary['notes']=[
 'CPU frame timer includes pose, mesh transfer and image readback. Cycles uses PNG output, JAX uses RAM. Encoding, QA hashing, tools installation and scheduling excluded.',
 'Five consecutive 60-frame sections. Same machine per section for all three. R6 and Hybrid reuse static town commands. V1 uses the previous renderer as written.',
 'Next and Hybrid poses compare world transforms plus deformed limb vertices rounded to 4 decimals. Timeline compares the ordered camera parameters and expression cues.',
 'R6 uses six unscaled rigid groups. Ground checks use the supporting edge of nominal limb boxes. Ankle Z measures fore-aft drift during the planted phase, not the whole swing. Grip compares two pairs of leading palm edges.',
 'R6 consumes the original trajectory and adds an action track specific to the take. V1, Next and Hybrid use the previous action track.',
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

def font(px,bold=False):
    return ImageFont.truetype('A/fonts/Montserrat-800.ttf' if bold else 'A/fonts/DejaVuSans.ttf',px)
bar=Image.new('RGB',(2160,120),'#101a27')
pen=ImageDraw.Draw(bar)
for i,(title,sub,color) in enumerate([
    ('01    JAX V1','R6 cổ điển   /   Mặt V1','#b6c6de'),
    ('02    BLENDER','Blocky   /   Cycles   /   HD','#ffc37a'),
    ('03    KẾT HỢP','Blocky   /   JAX   /   HD','#8bcbff'),
    ('04    R6 MỚI','Nội suy JAX   /   HD','#64f1b8')]):
    x=540*i
    pen.text((x+270,39),title,font=font(33,True),anchor='mm',fill=color)
    pen.text((x+270,82),sub,font=font(24),anchor='mm',fill='#f2f5fb')
    pen.rectangle((x+3,114,x+536,119),fill=color)
bar.save(src/'titles.png')
inputs=sum([['-i',dst/(tag+'.mp4')] for tag in tags],[])
run(*inputs,'-i',src/'titles.png','-filter_complex',
    '[0:v][1:v][2:v][3:v]hstack=inputs=4,pad=2160:1080:0:120[all];[all][4:v]overlay=0:0:repeatlast=1',
    '-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','fast','-movflags','+faststart',dst/'Four.mp4')
check(dst/'Four.mp4')
run('-i',dst/'Four.mp4','-filter_complex','fps=8,scale=800:400:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=4','-loop','0',dst/'Four.gif')
sheet=Image.new('RGB',(1080,6*540),'#101a27')
for k,f in enumerate((36,84,101,119,166,195)):
    run('-ss',str(f/30),'-i',dst/'Four.mp4','-frames:v','1','-vf','scale=1080:540:flags=lanczos',src/'frame.png')
    sheet.paste(Image.open(src/'frame.png'),(0,k*540))
sheet.save(dst/'Comparison.jpg',quality=94)
