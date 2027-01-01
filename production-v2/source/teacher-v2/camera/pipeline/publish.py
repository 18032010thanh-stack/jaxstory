"""No promotion until the video and its receipts can be published together."""
from pathlib import Path
import hashlib,json,os,shutil
from plan import C,ROOT,STATE
assert os.environ['GITHUB_ACTIONS']=='true' and __debug__
plan=json.loads(Path('plan.json').read_text())
assert plan['commit']==os.environ['GITHUB_SHA']
dest=ROOT/'production-v2/delivery/teacher39-de-ch'
fresh=Path('fresh')
if plan['assemble']:
    dest.mkdir(parents=True,exist_ok=True)
    for kind in ['master','mute'] if plan['mute'] else ['master']:
        report=json.loads((fresh/(kind+'.json')).read_text())
        name='TEACHER-39-DE-CH'+('-Mute' if kind=='mute' else '')+'.mp4'
        assert report['file']==name
        p=fresh/name
        assert p.stat().st_size==report['bytes']<100*1024**2
        assert hashlib.sha256(p.read_bytes()).hexdigest()==report['sha256']
        assert report['frames']==1180 and len(report['scenes'])==11 and report['mirrored']
        assert report['captions'].startswith('none' if kind=='mute' else 'DE-CH')
    assert (fresh/'qa-de-ch.json').is_file() and (fresh/'TEACHER-39-DE-CH.srt').is_file()
    for f in fresh.iterdir():
        if f.suffix in {'.mp4','.srt','.jpg','.png','.json'}:shutil.copyfile(f,dest/f.name)
    shutil.copyfile(C/'NOTES-DE-CH.md',dest/'README.md')
else:
    assert plan['seed'] and not fresh.exists()
state={k:plan[k] for k in ['signatures','sources','commit']}
state['bundle']=int(os.environ['GITHUB_RUN_ID'])
STATE.write_text(json.dumps(state,indent=2,sort_keys=True)+'\n')
with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as out:
    if not plan['assemble']:print('Đã lưu mốc đầu vào, không thay đổi video.',file=out)
    print(f"[Tải TEACHER DE-CH](https://github.com/{os.environ['GITHUB_REPOSITORY']}/raw/refs/heads/studio/teacher39-family/production-v2/delivery/teacher39-de-ch/TEACHER-39-DE-CH.mp4)",file=out)
