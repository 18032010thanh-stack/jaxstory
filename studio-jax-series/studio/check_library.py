"""Read-only preflight. Runs without a GL context or downloaded music."""
import hashlib
import json
import math
import sys
from pathlib import Path
import catalog
import issues
from history import timing
from library import poses

ROOT = catalog.ROOT
STUDIO = ROOT/'studio'
APPROVED = json.loads((STUDIO/'episodes/ep02.json').read_text())
REPORT = ROOT/APPROVED['review']


def check_matrix(m):
    assert len(m)==4 and all(len(row)==4 for row in m)
    assert m[-1]==[0,0,0,1] and all(math.isfinite(x) for row in m for x in row)
    for i in range(3):
        for j in range(3):
            assert abs(sum(m[k][i]*m[k][j] for k in range(3))-int(i==j))<1e-4


def motions():
    total = 0
    seen=set()
    for p,r in catalog.entries():
        if 'clip' not in r:
            continue
        name=r['clip']
        assert name not in seen
        seen.add(name)
        data=poses.clip(name)
        frames=data['frames']
        assert data['episode']==r['episode']
        assert data['fps']==r['fps']==30 and len(frames)==r['frame_count']
        assert r['frames']==[data['start'],data['key'],data['start']+len(frames)-1]
        assert r['performer']==poses.CAST[data['actor']]
        assert b'ANIM' in (ROOT/r['preview']).read_bytes()[:100]
        for i,b in enumerate(frames):
            check_matrix(b['m'])
            for arm,mat in b.get('arm_pose',{}).items():
                assert arm in ('0','1')
                check_matrix(mat)
            if 'kneel' in b:check_matrix(b['kneel'])
            for obj in b['props']:
                assert obj['kind'] in ('phone','hat')
                check_matrix(obj['m'])
            assert poses.sample(name,i/30)==b
        assert poses.sample(name,len(frames)/30,loop=True)==frames[0]
        assert poses.sample(name,1/30,speed=2)==frames[2]
        assert poses.sample(name,1000)==frames[-1]
        total+=len(frames)
    assert seen=={p.stem for p in poses.BASE.glob('*.json')}
    print('Validated',total,'frames in',len(seen),'motions.')


def gesture_checks():
    for name,n in [('cancel_subscription',9),('press_subscribe',8),('reach_ten',9)]:
        frames=poses.clip(name)['frames']
        for b in frames:
            assert set(b['arm_pose'])=={'0','1'}
        counts=[b['props'][0]['n'] for b in frames]
        delta=-1 if name=='cancel_subscription' else 1
        assert counts[0]==n and counts[-1]==n+delta
        assert sum(a!=b for a,b in zip(counts,counts[1:]))==1
    hold=poses.clip('hold_loading_phone')['frames']
    result=poses.clip('jump_with_phone')['frames']
    pct=[b['props'][0]['n'] for b in hold]
    assert pct[0]==0 and pct==sorted(pct) and pct[34:]==[99]*46
    assert all(b['props'][0]['mode']=='live_load' for b in hold)
    assert all(b['props'][0]['mode']=='live_result' and b['props'][0]['n']==1000000 for b in result)
    assert all('kneel' in f for n in ['kneel_and_bow','opposite_bow'] for f in poses.clip(n)['frames'])
    assert poses.clip('shoulder_strike')['start']==poses.clip('fall_and_drop_hat')['start']==90


def verify_report(directory):
    raw=json.loads((directory/'frames.json').read_text())
    assert raw['count']==APPROVED['frame_count']
    assert not raw['identical_pairs'] and raw['min_raw_standard_deviation'][1]>=12
    video,audio=json.loads((directory/'probe.json').read_text())['streams']
    assert (video['width'],video['height'],int(video['nb_frames']),video['avg_frame_rate'])==(1080,1920,743,'30/1')
    assert (video['codec_name'],audio['codec_name'],audio['channels'])==('h264','aac',2)
    assert abs(float(video['duration'])-float(audio['duration']))<1/30
    cues=json.loads((directory/'audio.json').read_text())['cues']
    assert [(c['frame'],c['clip']) for c in cues if 617<=c['frame']<660]==[(617,'click_run')]
    assert sum(c['clip']=='click_run' for c in cues)==1
    assert {c['clip'] for c in cues if c['frame']==660}=={'ding_2093','reveal'}
    sheet=(directory/'SHA256SUMS').read_text().split()
    if directory.resolve()==REPORT.resolve():
        assert sheet==[APPROVED['sha256'],APPROVED['approved_file']]


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run checks without -O')
    issues.validate()
    assert issues.report()==(issues.DIRECTORY/'README.md').read_text()
    assert timing.report()==(timing.R/'README.md').read_text()
    for file,digest in json.loads((STUDIO/'library/cast_assets.json').read_text()).items():
        assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==digest,file
    from check_jax20 import verify as check_studies
    check_studies()
    motions()
    gesture_checks()
    verify_report(Path(sys.argv[1]) if len(sys.argv)>1 else REPORT)
    print('Cast, contacts, phone sequence, episode report and issue index passed.')
    from check_reviewed import verify as verify_reviewed
    verify_reviewed()
