"""Compare all final frames with the corresponding approved video at thumbnail size."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from statistics import mean
from fullhd import CAM, scenes, approval

root = Path(__file__).parent
size = 36 * 64 * 3

def decode(path, ref):
    with path.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest() == ref['sha256']
    return subprocess.Popen([
        'ffmpeg','-xerror','-loglevel','error','-nostdin','-threads','2','-i',str(path),
        '-an','-vf','scale=36:64:flags=area','-pix_fmt','rgb24','-threads','1',
        '-vsync','0','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)

def compare(final, old, preview):
    full = decode(final, json.loads((root/'qa-fullhd/report.json').read_text()))
    v1 = decode(old, json.loads((root/'qa/report.json').read_text()))
    v2 = decode(preview, approval)
    rows=[]
    for f, scene in enumerate(scenes):
        ref = v1.stdout.read(size)
        if scene in CAM:
            ref = v2.stdout.read(size)
        result = full.stdout.read(size)
        assert len(ref) == len(result) == size, f
        delta = sum(abs(a-b) for a,b in zip(ref,result))/size
        rows.append((round(delta,3),scene,f))
    for process in (full,v1,v2):
        assert not process.stdout.read(1) and process.wait()==0
    for name, group in [('V1',False),('V2',True)]:
        data=[entry for entry in rows if (entry[1] in CAM)==group]
        print(name,len(data),'frames, average absolute error',round(mean(d for d,i,f in data),3),
              'peak (difference/255, scene, frame)',max(data),flush=True)
    # A different shot, empty output or a sustained offset should be investigated.
    print('Largest differences',sorted(rows,reverse=True)[:12])
    assert mean(d for d,i,f in rows)<6 and max(rows)[0]<24, 'Inspect the conform before release'

if __name__=='__main__':
    compare(*(Path(p) for p in sys.argv[1:]))
