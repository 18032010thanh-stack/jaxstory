"""Merge the approved 14 retakes into the locked 52-scene edit."""
from cuts_v2 import CAM, base, spans
import json
from pathlib import Path

# Absolute frame numbers keep the V2 action independent of batch boundaries.
edges = [0, 300, 485, 760, 990, 1270, 1520, 1740, 1978, 2228, 2490,
         2740, 2980, 3260, 3500, 3820, 4160, 4510, 4851, 5130, 5370]
scenes = []
shots = []
chapters = []
offset = 0
for i, scene in enumerate(base['scenes'], 1):
    a, b = scene['start'], scene['end']
    assert scene['scene'] == i and a == len(scenes)
    scenes.extend([i] * (b - a))
    if i in CAM:
        intervals = spans(i)
        chapters.append(dict(scene=i, preview=offset, original=a, frames=b-a))
        offset += b-a
    else:
        intervals = [(s['start'],s['end']) for s in base['shots'] if s['scene']==i]
    for left, right in intervals:
        assert left == (shots[-1]['end'] if shots else 0) and a <= left < right <= b
        shots.append(dict(id=len(shots)+1, scene=i, start=left, end=right,
                          frames=[left,(left+right)//2,right-1]))
    assert shots[-1]['end'] == b

approval = json.loads(Path(__file__).with_name('qa-v2').joinpath('report.json').read_text())
assert chapters == approval['chapters'] and offset == approval['frames'] == 1589
assert len(scenes) == base['frames'] == edges[-1] == 5370
assert len(shots) == 149 and len(CAM) == 14 and len(base['scenes']) == 52
plan = dict(base, shots=shots, width=1080, height=1920, retakes=list(CAM))
if __name__ == '__main__':
    print(len(shots), 'shots;', offset, 'retake frames;', len(scenes)-offset, 'original frames')
    Path('fullhd-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=1)+'\n')
