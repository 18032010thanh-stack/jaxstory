"""CI entry point. Validate requests before EGL starts or publishing is enabled."""
import json, os, re, subprocess, sys, time
from pathlib import Path
from pipeline import authorize
from scene_build import OUT,CACHE,read,write,plan_for,run,checksum

def load():
    request=read(Path('studio/build.json'))
    assert re.fullmatch('[a-z][a-z0-9_]+',request['spec'])
    path=Path('studio/episodes')/(request['spec']+'.scenes.json')
    spec=read(path)
    assert spec['episode']==request['spec']
    assert request['mode'] in ('auto','full','scenes','overlay','audio','preview')
    assert request['workers'] in (1,2)
    assert type(request['release']) is bool
    assert isinstance(request['shots'],list) and set(request['shots'])<=set(spec['scenes'])
    if request['mode']=='scenes':assert request['shots']
    if request['mode']=='preview':assert not request['release']
    return request,path,spec

def main():
    r,path,spec=load()
    evidence=authorize(r)
    evidence.update(run_id=os.getenv('GITHUB_RUN_ID'),commit=os.getenv('GITHUB_SHA'))
    mode=r['mode']
    shots=r['shots']
    if '--check' in sys.argv:
        if os.getenv('GITHUB_OUTPUT'):
            with open(os.environ['GITHUB_OUTPUT'],'a') as f:
                print('spec='+str(path),file=f)
                print('release='+str(r['release']).lower(),file=f)
                print('mode='+mode,file=f)
        return
    if not __debug__:raise RuntimeError('Keep assertions enabled')
    OUT.mkdir(exist_ok=True)
    if mode=='preview':
        run(sys.executable,'../studio/templates/preview.py',cwd='jax_donut')
        write(OUT/'timing.json',{**read(OUT/'timing.json'),**evidence})
        return
    args=[sys.executable,'-u','studio/scene_build.py',str(path),'--workers',str(r['workers'])]
    if mode=='full':args+=['--cold']
    if mode=='scenes':args+=['--force',*shots]
    if mode in ('audio','overlay','scenes'):
        # Never silently expand a small explicit request into a cold rebuild.
        dirty=[j for j in plan_for(spec) if not j['reuse']]
        blocked=[j['name'] for j in dirty if mode=='audio' or (mode=='overlay' and not j['recompose']) or
                 (shots and j['name'] not in shots)]
        if blocked:raise ValueError(f'Cache missing or other edits detected: {blocked}. Use auto to rebuild.')
    run(*args)
    report=read(OUT/'timing.json')
    report.update(evidence)
    if mode=='audio':assert not report['changed']
    if mode=='overlay':assert not report['rendered']
    if mode=='scenes':assert set(report['changed'])==set(shots)
    write(OUT/'timing.json',report)
    print('BUILD_METRICS '+json.dumps({k:v for k,v in report.items() if k not in ('segments','review_frames')}))
    if os.getenv('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'],'a') as f:
            print('save='+str(bool(report['changed']) or not report['reuse_audio']).lower(),file=f)
if __name__=='__main__':
    try:main()
    except ValueError as exc:sys.exit('LOCKED: '+str(exc))
