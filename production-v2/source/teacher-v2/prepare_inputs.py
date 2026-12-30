from pathlib import Path
import json,shutil,subprocess,concurrent.futures
d=Path(__file__).resolve().parent;r=d/'repo/production-assets/source';t=d/'replay/teacher';o=d/'restore'
misc=next((d/'private/canonical').rglob('Misc'))
jobs=json.loads((d/'repo/production-assets/final-candidates/teacher-v1-native1080-av/scripts/native1080_jobs.json').read_text())
def relink(pkg,src,dest):
 dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists(): 
  log=d/'setup_logs'/f'{dest.stem}.log';log.parent.mkdir(exist_ok=True)
  with log.open('w') as f: subprocess.run(['blender','-t','2','--disable-autoexec','-b',str(src),'--python-exit-code','97','--python',str(r/pkg/'scripts/relink_project_misc.py'),'--','--misc-dir',str(misc),'--output',str(dest)],stdout=f,stderr=subprocess.STDOUT,check=True)
def copy(src,dest):
 dest.parent.mkdir(parents=True,exist_ok=True)
 if src!=dest:shutil.copy2(src,dest)
plan=[]
def add(pkg,file,rel):
 plan.append((pkg,o/pkg/'native'/file,t/rel))
add('teacher-r4','S01_Interior_0108.blend','scene01_work/scene01_r3/snapshots/S01_Interior_0108.blend')
add('teacher-r4','S01_Yard_0239.blend','scene01_work/scene01_r4/snapshots/S01_Yard_0239.blend')
add('teacher-scene03','S03_Classroom_0577.blend','scene03_work/scene03_r7/snapshots/S03_Classroom_0577.blend')
add('teacher-scene04','S04_Hall_0671.blend','scene04_work/scene04_r4/snapshots/S04_Hall_0671.blend')
for j in jobs:
 n=j['scene'];pkg=f'teacher-scene{n:02d}';stage=Path(j['stage']).parent/'v2_work'
 for f in j['frozen_stage_inputs']:
  if f.endswith('.blend') and not any(k in f for k in ('Stinger','School')): add(pkg,f,stage/f)
  elif f.endswith('.blend'):copy(o/pkg/'native'/f,t/stage/f)
  else:copy(next((t/stage.parent).rglob(f)),t/stage/f)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
 for _ in p.map(lambda z:relink(*z),plan): pass
print('Exact release stages locally rehydrated:',len(plan))
