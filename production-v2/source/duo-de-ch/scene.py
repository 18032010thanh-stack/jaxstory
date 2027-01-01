"""Evaluate whole scenes in order, on isolated Blender processes."""
from pathlib import Path
import sys,os,subprocess as sp,json
here=Path(__file__).resolve().parent
ep,scene,mode=sys.argv[1:]
w=Path('work')
assert os.environ['GITHUB_ACTIONS']=='true' and mode in ('qa','render') and __debug__
sp.run([sys.executable,here/'prepare.py',ep,scene],check=True)
tasks=json.loads((w/'tasks.json').read_text())
expected=[]
for j,task in enumerate(tasks):
    if ep=='slipper':
        expected.extend(i//2 for i in task['selected_native'])
    else:expected.extend(f['output_f'] for f in task['frame_map'])
    cmd=['blender','-b','--disable-autoexec','-t','3',task.get('blend','--factory-startup'),
         '--python-exit-code','97','-P',here/'stage_de.py','--',ep,str(j),mode]
    sp.run(cmd,check=True)
rows=sorted(json.loads(line) for line in (w/'poses.jsonl').read_text().splitlines())
start,end={'slipper':[0,136,232,405,642,802,968,1276,1380],
           'pick-dad':[0,114,231,382,590,744,895,1134]}[ep][int(scene[1:])-1:int(scene[1:])+1]
assert [r[0] for r in rows]==sorted(expected)==list(range(start,end)),(scene,len(rows),start,end)
assert all(r[0]*2==r[1] for r in rows)
if scene=='S01' or (ep=='slipper' and scene=='S08'):
    assert any(r[5] for r in rows),'Redhead missing'
proof=Path('proof')/(ep+'-'+scene+'.json')
if mode=='qa':
    assert not list(w.glob('*.png'))
    proof.parent.mkdir(exist_ok=True)
    proof.write_text(json.dumps(rows))
else:
    checked=json.loads(proof.read_text())
    assert [r[:3]+r[5:] for r in rows]==[r[:3]+r[5:] for r in checked]
    assert all(abs(x-y)<.02 for a,b in zip(rows,checked) for x,y in zip(a[3]+[a[4]],b[3]+[b[4]]))
    sp.run([sys.executable,here/'encode.py',ep,scene],check=True)
print(ep,scene,mode,'PASS',len(rows),flush=True)
