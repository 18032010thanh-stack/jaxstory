"""Materialize trusted artifact IDs into one verified, renewable snapshot."""
import hashlib, json, os, shutil, subprocess, time, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from plan import PARTS, name
assert os.environ['GITHUB_ACTIONS']=='true' and __debug__
plan=json.loads(Path('plan.json').read_text())
run=int(os.environ['GITHUB_RUN_ID'])
base=Path('inputs')
scenes=base/'scenes'
voice=base/'voiced'
def download(owner,artifact,target):
    for attempt in range(3):
        result=subprocess.run(['gh','run','download',str(owner),'--repo',os.environ['GITHUB_REPOSITORY'],
                               '--name',artifact,'--dir',str(target)])
        if result.returncode==0:return
        if attempt<2:time.sleep(3*(attempt+1))
    raise RuntimeError(f'Cannot restore {owner}/{artifact}')
def checksum(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory():
    return {p.relative_to(base).as_posix():checksum(p) for d in (scenes,voice) for p in d.iterdir() if p.is_file()}

if plan['bundle']:
    download(plan['bundle'],'teacher-inputs',base)
    prior=json.loads((base/'index.json').read_text())
    assert prior['files']==inventory(),'Corrupt baseline'
    for k,v in plan['sources'].items():
        if v!=run:assert prior['signatures'][k]==plan['signatures'][k],('Stale baseline',k)
def fetch(item):
    key,owner=item
    if plan['bundle'] and owner!=run:return
    staging=Path('restore')/key
    download(owner,name(key),staging)
    dest=voice if key=='audio' else scenes
    dest.mkdir(exist_ok=True,parents=True)
    if key=='audio':
        expected=['teacher-de-ch.wav','timing.json','MODEL_CARD']
    else:
        prefix=f'{int(key):02d}'
        expected=[prefix+'-AV.mp4',prefix+'-mute.mp4',prefix+'.json',f'scene-{key}.jsonl',f'look-{key}.jsonl']
    for f in expected:
        assert (staging/f).stat().st_size>0,f
        shutil.copyfile(staging/f,dest/f)
with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(fetch,plan['sources'].items()))
proof=[]
for n in [1,12,13,14,*range(2,12)]:
    packed=json.loads((scenes/f'{n:02}.json').read_text())
    rows={r['output']:r for r in map(json.loads,(scenes/f'scene-{n}.jsonl').read_text().splitlines())}
    assert len(rows)==len(packed)
    for i,f,k,h,_ in packed:
        assert (f,k,h)==(2*i,0,rows[i]['sha256'])
        proof.append(i)
assert proof==list(range(1180))
with wave.open(str(voice/'teacher-de-ch.wav')) as w:
    assert (w.getnframes(),w.getframerate())==(1180*1600,48000)
assert len(json.loads((voice/'timing.json').read_text()))==38
(base/'index.json').write_text(json.dumps(dict(signatures=plan['signatures'],files=inventory()),indent=2))
print('Verified 14 parts, 1180 frames and synchronized audio')
