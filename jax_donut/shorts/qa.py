"""Regression on real HD faces, plus the original 300-frame contact study."""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw
from cast_profile import CAST, verify
from . import FACES, r6, r6_checks, motion, beat
from .director import Director, camera, draw, performance, rescue as rescue_frame
from .plan import sample_frames

out = Path('proof')
out.mkdir(exist_ok=False)
verify(CAST)
plan = json.loads(Path(__file__).with_name('example.json').read_text())
director = Director(plan, 270)
assert 'bpy' not in sys.modules
assert len(set(FACES)) == 30
for i in range(len(FACES)):
    assert r6.hd(i) == f'R6-HD-{i}'
assert abs(camera([[0,0,1,2,3,179,1,0,.5],[4,0,1,2,3,-179,1,0,.5]],2)[4]-180)<.001


def sheet(name, frames, cols=6):
    sheet = Image.new('RGB',(cols*135,((len(frames)+cols-1)//cols)*260),'#18252f')
    pen = ImageDraw.Draw(sheet)
    for i,(label,image) in enumerate(frames):
        assert np.std(image)>10 and image.size == (270,480)
        x,y=i%cols*135,i//cols*260
        sheet.paste(image.resize((135,240)),(x,y))
        pen.text((x+4,y+241),str(label),fill='white')
    sheet.save(out/name,quality=91)


stills = [(f,director.frame(f)) for f in sample_frames(plan)]
sheet('words.jpg',stills)
cast = []
for i,name in enumerate(CAST):
    actor = dict(at=[0,1,0],cues=[[0,'idle','Friendly Smile',0]])
    pose = performance(name,actor,0,30)
    template = r6.template(name)
    assert len({row[0] for row in template}) == 6
    assert [row[0] for row in template if row[5]==3] == ['head']
    cast.append((name,draw('board_wall',(0,2.7,1,4.8,0,4,0,.55),{name:pose})))
sheet('cast.jpg',cast,4)
for action in ('run','walk'):
    for f in range(30):
        actor = dict(at=[0,0,90],cues=[[0,action,'Thinking',4]])
        m,_,_ = performance('jax',actor,f,30)
        assert abs(m['body'][2,3]) < .001
        if f==29:
            assert abs(m['body'][0,3]-4)<.001

counts = Counter()
peaks = {}
rescue = []
for f in range(300):
    players,plant = rescue_frame(f)
    poses = [players[name][0] for name in ('jax','dad')]
    data = r6_checks.audit(f,dict(matrices=poses,plant=plant))
    for k,value in data.items():
        counts[k]+=1
        error = max(0,-value) if k=='leg_min_y' else abs(value)
        assert error < 1e-5, (f,k,value)
        peaks[k]=max(peaks.get(k,0),error)
    if f in (0,24,25,59,75,87,101,116,124,152,166,171,195,205,215,252,280,299):
        view = beat.camera_at(f,*motion.actors(f),False)
        rescue.append((f,draw('street',view,players)))
assert [counts[k] for k in ('rigid_error','sole_error','brace_error','grip_error')]==[300,28,32,44]
sheet('rescue.jpg',rescue)
# The short form must produce the same frame as the original movement and HD cues.
frame = 195
view = beat.camera_at(frame,*motion.actors(frame),False)
shot = dict(start=0,end=44,scene=1,lines=[],set='street',cut_on_word='grip',
            rescue_at=162,camera=[[0,*view]])
test = Director(dict(fps=30,frames=44,words={'grip':0},shots=[shot]),270)
assert np.array_equal(test.frame(frame-162),dict(rescue)[frame])
summary = f'{len(cast)} actors | {len(FACES)} HD | {len(stills)} shot samples | {len(rescue)} rescue samples\n{dict(counts)}\n{peaks}\n'
print(summary)
(out/'summary.txt').write_text(summary)
