"""Record timing from Actions without downloading masters. Run in a gh-authenticated checkout."""
from pathlib import Path
import json, subprocess, statistics, argparse
from timing import diff
H=Path(__file__).parent
DB=H/'scene_runs.json'
def load():return json.loads(DB.read_text()) if DB.exists() else []
def gh(*args):return subprocess.check_output(['gh',*map(str,args)],text=True)
def parse(text,marker):
    lines=[line.split(marker,1)[1] for line in text.splitlines() if marker in line]
    return json.loads(lines[-1]) if lines else {}
def collect(rid):
    meta=json.loads(gh('run','view',rid,'--json','createdAt,updatedAt,headSha,conclusion,url,jobs,displayTitle'))
    if not meta['conclusion']:raise RuntimeError('Run is still active')
    steps={}
    for j in json.loads(gh('api',f'repos/18032010thanh-stack/jaxstory/actions/runs/{rid}/jobs'))['jobs']:
        for s in j['steps']:
            if s['conclusion'] in ('success','failure') and s['completed_at'] and s['started_at']:
                steps[s['name'].split('@')[0]]=diff(s['started_at'],s['completed_at'])
    record=dict(id=int(rid),title=meta['displayTitle'],commit=meta['headSha'],url=meta['url'],
                status=meta['conclusion'],start=meta['createdAt'],end=meta['updatedAt'],
                wall_s=diff(meta['createdAt'],meta['updatedAt']),steps=steps)
    if meta['conclusion']=='success' and int(rid)!=51357291249:
        logs=gh('run','view',rid,'--log')
        stats=parse(logs,'BUILD_METRICS ') or parse(logs,'RESULT ')
        if not stats:raise ValueError('Missing build metrics')
        segments=parse(logs,'SEGMENTS ')
        record.update(metrics=stats,segments=segments)
        if stats.get('mode')=='preview':mode='preview'
        elif stats['rendered']==stats['count']:mode='full'
        elif stats['rendered']:mode='scenes'
        elif stats['recomposed']:mode='overlay'
        elif not stats['reuse_audio']:mode='audio'
        else:mode='reuse'
        record['mode']=mode
    elif int(rid)==51357291249:
        record.update(mode='legacy-patch',metrics=dict(count=1160,rendered=80,reused=1080,picture_s=20))
    return record
def refresh(ids):
    db={r['id']:r for r in load()}
    for rid in ids:
        db[int(rid)]=collect(rid)
        DB.write_text(json.dumps(sorted(db.values(),key=lambda r:r['start']),indent=2)+'\n')
def estimate(mode,frames=None):
    rows=[r for r in load() if r.get('mode')==mode and r['status']=='success'][-10:]
    if not rows:return {'mode':mode,'samples':0}
    times=[]
    for r in rows:
        m=r['metrics']
        units=m.get('rendered',0) or m.get('recomposed',0)
        scale=frames/units if frames and units else 1
        times.append(r['wall_s']+(scale-1)*m.get('picture_s',0))
    return dict(mode=mode,samples=len(rows),median_s=round(statistics.median(times)),range_s=[round(min(times)),round(max(times))])
def report():
    rows=load()
    lines=['# GitHub Actions measurements','','[EP03 benchmark and correctness evidence](EP03_BENCHMARK.md)','','Elapsed time includes queue, runner setup, validation, cache and artifact uploads. It excludes writing code and chat time. All tests run at 1080 × 1920 and 30 fps unless marked preview.','','| Run | Mode | 3D frames | Overlay only | Reused | Picture s | Build s | Workflow s |','|---|---|---:|---:|---:|---:|---:|---:|']
    for r in rows:
        m=r.get('metrics',{})
        vals=[str(m.get(key,'–')) for key in ('rendered','recomposed','reused','picture_s','total_s')]
        lines.append(f"| [{r['id']}]({r['url']}) | {r.get('mode',r['status'])} | "+' | '.join(vals)+f" | {r['wall_s']} |")
    lines+=['','The legacy patch reused source frames but re-encoded the entire picture. Scene builds copy unchanged H.264 streams. Failed and cancelled attempts are excluded from estimates.','', '[Build and segment hashes](scene_runs.json) · [How to use scenes](../SCENES.md)']
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--runs',nargs='+',type=int)
    ap.add_argument('--recent',action='store_true')
    ap.add_argument('--estimate')
    ap.add_argument('--frames',type=int)
    args=ap.parse_args()
    if args.recent:
        known={r['id'] for r in load()}
        data=json.loads(gh('run','list','--branch','render/studio','--limit',100,'--json','databaseId,status,workflowName'))
        args.runs=[r['databaseId'] for r in data if r['workflowName']=='Jax scene build' and r['status']=='completed' and r['databaseId'] not in known]
    if args.runs:
        refresh(args.runs)
        (H/'SCENE_RUNS.md').write_text(report())
    if args.estimate:print(estimate(args.estimate,args.frames))
