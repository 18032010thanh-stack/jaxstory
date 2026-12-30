"""Sequential CPU-light actual native scene composition once each complete final-size scene is truly rendered."""
from pathlib import Path
import subprocess,sys,json,time
D=Path(__file__).resolve().parent.parent;W=D/'final1080_v1';jobs=json.loads((W/'native1080_jobs.json').read_text())
def ready(j):
 q=W/'worker_receipts'/f"{j['id']}.jsonl"
 if not q.exists():return False
 rows=[json.loads(l) for l in q.read_text().splitlines() if l]
 expected={(f,'native') for f in j['even_source_ordinal_frames']}
 if 'yard_scene' in j['id']:expected|={(f,'guides') for f in j['even_source_ordinal_frames']}
 if any(s in j['id'] for s in ('school_reaction','s10_school')):expected|={(f,'school_guides') for f in j['even_source_ordinal_frames']}
 return {(r['source_native_ordinal'],r['file'].split('/')[0]) for r in rows}==expected
done=set();once='--once' in sys.argv
while len(done)<11:
 found=False
 for i in range(1,12):
  if i in done:continue
  p=W/'composite_receipts'/f'S{i:02d}_composite.json';v=W/'scene_videos'/f'Teacher_S{i:02d}_true1080_30_mute.mp4'
  if p.exists() and v.exists():done.add(i);continue
  if not all(ready(j) for j in jobs if j['scene']==i):continue
  print('Full native scene actually ready for 1080 direct composition',i,flush=True)
  l=W/'logs';l.mkdir(exist_ok=True)
  subprocess.run(['python',str(D/'run_measured.py'),str(l/f'compose_S{i:02d}.log'),str(l/f'compose_S{i:02d}_resource.json'),'python',str(W/'compose_scene.py'),str(i)],check=True)
  done.add(i);found=True
 if once or len(done)==11:break
 if not found:time.sleep(20)
print('Whole native scene composition readiness',sorted(done),flush=True)
