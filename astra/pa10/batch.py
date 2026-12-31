"""Run exactly one sparse review batch. Keep checkpoints off artifact storage."""
import sys,os,json,shutil
from pathlib import Path
base=Path(os.environ['GITHUB_WORKSPACE'])
work=Path(os.environ['RUNNER_TEMP'])/'astra'
root=work/'job'
here=Path(__file__).resolve().parent
system=base/'production-v1-system'
sys.path.insert(0,str(system))
import v1
assert os.environ.get('GITHUB_RUN_ATTEMPT')=='1'
# Use V1's unmodified job, checkpoint, range and receipt functions.
# Only the Blender entry point needs a per-cut native snapshot loader.
v1.HERE=work/'per-cut'
v1.HERE.mkdir()
shutil.copyfile(here/'keys_worker.py',v1.HERE/'blender_worker.py')
cuts=v1.read(here/'cuts.json')
keys=[k for start,k,stem,tag in cuts]
assert len(set(keys))==len(keys)==10 and keys==sorted(keys) and 0<=keys[0]<keys[-1]<300
deps=['fabric.py','cuts.json','stage.py','bootstrap.sh','batch.py','keys_worker.py']
for name in deps: shutil.copyfile(here/name,root/name)
shutil.copyfile(system/'pins.json',root/'pins.json')
deps.append('pins.json')
v1.fresh(root/'clock.json',dict(schema=1,source_sha256=v1.digest(root/'cuts.json'),
    time_base='1/30',output_fps='30/1',output_to_source_ordinal=list(range(300)),
    note='Original 10-second editorial clock. Only the ten keys are authored for still review.'))
native=[f'key-{k}.blend' for k in keys]
spec=dict(schema=1,episode='astra-pa',scene='intro',attempt='one',backend='ubuntu24-blender432-cpu',
          source_clock='clock.json',native_blend=native[0],dependencies=deps+native[1:],
          output_ordinals=[0,299],blender_first_frame=1,resolution=[1080,1920],engine='CYCLES')
v1.fresh(root/'spec.json',spec)
print('Lock',v1.init(root)['job_sha256'])
print('Input checkpoint',v1.checkpoint(root,work/'checkpoints','inputs')['manifest_sha256'])
try:
    result=v1.run_render(root,4,10,[f'{k}:{k}' for k in keys])
except Exception:
    for log in (root/'staging').glob('*/blender.log'):
        for line in log.read_text(errors='replace').splitlines():
            if line.startswith(('V1_ACTUAL_FRAME','ValueError:','AssertionError:','RuntimeError:','KeyError:','TypeError:','AttributeError:')) or 'blender_worker.py", line' in line:
                print(line[:200])
    raise
assert result['rendered']==10
print('Output checkpoint',v1.checkpoint(root,work/'checkpoints','stills')['manifest_sha256'])
out=base/'delivery'
out.mkdir()
files,_=v1.scan(root,v1.load_job(root),deep=True)
assert sorted(files)==keys
for i,(_,k,stem,tag) in enumerate(cuts,1):
    png,receipt=files[k]
    target=out/f'{i:02d}_{k/30:05.2f}s_{tag}.png'
    shutil.copyfile(png,target)
    assert v1.digest(target)==receipt['file_sha256']
    print(target.name,receipt['width'],receipt['height'],target.stat().st_size)
