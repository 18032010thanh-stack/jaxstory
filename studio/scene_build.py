"""Build from repository root. Frame ranges are half open, at 30 fps."""
import re, argparse, hashlib, importlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

ROOT=Path.cwd()
OUT=ROOT/'out'
CACHE=ROOT/'.scene-cache'
def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
def checksum(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def write(path,data):
    path.write_text(json.dumps(data,indent=2)+'\n')
def read(path):
    return json.loads(path.read_text())

def set_inputs(spec, files):
    """Scope declared artwork to its sets. Unlisted files stay shared."""
    groups=spec['sets']
    if not groups or not isinstance(groups,dict):
        raise ValueError('Declare the sets used in this episode')
    assets={}
    for name,paths in groups.items():
        if not re.fullmatch('[a-z][a-z0-9_]*',name) or name=='overlay' or not isinstance(paths,list):
            raise ValueError(f'Invalid set {name}')
        for path in paths:
            if not path.startswith('studio/library/') or '..' in Path(path).parts:
                raise ValueError(f'Invalid asset path {path}')
            selected=[p for p in files if (p==path or path.endswith('/') and p.startswith(path))
                      and Path(p).suffix.lower() in ('.png','.glb','.jpg','.jpeg','.obj','.bin')]
            if not selected:raise ValueError(f'No tracked artwork for {path}')
            for p in selected:assets.setdefault(p,set()).add(name)
    for shot in spec['scenes'].values():
        if shot['set'] not in groups:raise ValueError('Unknown set '+shot['set'])
    return assets

def plan_for(spec, force=()):
    scenes=spec['scenes']
    clock=importlib.import_module('episodes.'+spec['episode']+'_clock')
    assert [s['frames'] for s in scenes.values()]==[list(p) for p in zip(clock.CUTS,clock.CUTS[1:])]
    assert clock.CUTS[0]==0 and clock.CUTS[-1]==clock.END and sorted(set(clock.CUTS))==clock.CUTS
    assert set(force)<=set(scenes)
    # Shared rig, renderer and artwork changes invalidate every dependent scene.
    files=subprocess.check_output(['git','ls-files','-z','studio','jax_donut']).decode().split('\0')
    shared={}
    owners=set_inputs(spec,files)
    local={k:{} for k in [*spec['sets'],'overlay']}
    for name in files:
        if not name or name.startswith(('studio/history/','studio/library/catalog/','studio/mix','studio/check','studio/library/audio.py')):
            continue
        # Library reviews never feed pixels. None of the frozen renderers imports JAX20.
        if name.startswith('studio/library/jax20/proof/'):
            continue
        if (name.startswith('studio/library/jax20/') and name not in owners and
                spec['episode'] in ('ep03v2','ep04','ep05','ep06','ep06v2','ep07','ep07v2')):
            continue
        p=Path(name)
        if not (name.startswith(('jax_donut/','studio/library/','studio/episodes/')) or name in
                ('studio/scene_worker.py','studio/renderer.txt','studio/'+spec['renderer']+'.py')):
            continue
        if p.suffix in ('.md','.gif','.webp') or name.endswith(('.scenes.json','.usage.json','.asset.json')):continue
        # Pinned delivery records are added after rendering and never feed the picture.
        if re.fullmatch(r'studio/episodes/ep[0-9]+\.json',name) and 'delivery_commit' in read(p):continue
        if name=='studio/library/subscribe.py':
            local['overlay'][name]=checksum(p)
        elif name in owners:
            value=checksum(p)
            for group in owners[name]:local[group][name]=value
        else:shared[name]=checksum(p)
    common=digest([shared,spec['renderer'],spec['episode'],spec.get('cast_profile')])
    result=[]
    for name,s in scenes.items():
        args={k:v for k,v in s.items() if k not in ('set','frames','overlay')}
        base=digest([common,s['set'],local[s['set']],s['frames'],args,'overlay' in s])
        layer=s.get('overlay')
        key=digest([base,layer,local['overlay'] if layer and layer.get('subscribe') else None])
        target=CACHE/(key+'.h264')
        plate=CACHE/base
        valid=target.is_file() and target.with_suffix('.json').is_file() and target.with_suffix('.sha').is_file() and checksum(target)==target.with_suffix('.sha').read_text()
        reuse=valid and name not in force
        recompose=bool(layer and not reuse and name not in force and all((plate/f'{f}.png').is_file() for f in range(*s['frames'])))
        result.append(dict(name=name,frames=s['frames'],target=str(target),plate=str(plate),options=args,
                           reuse=reuse,recompose=recompose,**({'overlay':layer} if layer else {})))
    return result

def run(*cmd,cwd=ROOT):
    subprocess.run(list(cmd),cwd=cwd,check=True)
def mix_dependencies(mixer,foley):
    script=mixer.read_text()
    if 'from mix_pass import' in script:
        return [Path('studio/mix_pass.py'),*sorted(foley.glob('*.wav'))]
    return []

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('--force',nargs='*',default=[])
    ap.add_argument('--cold',action='store_true')
    ap.add_argument('--workers',type=int,choices=[1,2],default=1)
    ap.add_argument('--plan',action='store_true')
    args=ap.parse_args()
    if not args.plan:
        from pipeline import authorize
        request=read(ROOT/'studio/build.json')
        if request['mode']=='preview' or Path(args.spec).resolve()!=ROOT/'studio/episodes'/(request['spec']+'.scenes.json'):
            raise ValueError('Expected the authorized master spec')
        authorize(request)
    spec=read(Path(args.spec))
    start=time.monotonic()
    jobs=plan_for(spec,spec['scenes'] if args.cold else args.force)
    changes=[j for j in jobs if not j['reuse']]
    def frames(items):return sum(j['frames'][1]-j['frames'][0] for j in items)
    stats=dict(episode=spec['episode'],count=frames(jobs),reused=frames(jobs)-frames(changes),
               rendered=frames([j for j in changes if not j['recompose']]),
               recomposed=frames([j for j in changes if j['recompose']]),changed=[j['name'] for j in changes])
    print(stats,flush=True)
    if args.plan:return
    # Workers share no GL state. Balancing by frames keeps the two queues similar.
    stats['workers']=min(args.workers,len(changes))
    CACHE.mkdir(exist_ok=True)
    if OUT.exists():
        for stale in OUT.glob('review-*.jpg'):stale.unlink()
    OUT.mkdir(exist_ok=True)
    if spec.get('routes') and stats['rendered']:
        run(sys.executable,'../studio/'+spec['routes']+'.py',cwd='jax_donut')
    mixer=Path('studio/'+spec['mix']+'.py')
    audio_inputs=[mixer,Path('studio/library/audio.py'),
                  Path('studio/episodes/'+spec['episode']+'_clock.py'),Path('studio/renderer.txt')]
    audio_inputs[:0]=mix_dependencies(mixer,Path('studio/foley')/spec['episode'])
    audio_key=digest([spec['episode'],*[checksum(p) for p in audio_inputs]])
    audio=CACHE/('audio-'+audio_key)
    stats['reuse_audio']=not args.cold and all((audio/k).exists() for k in ('mix.flac','audio.json'))
    if not stats['reuse_audio']:
        run(sys.executable,'studio/'+spec['mix']+'.py')
        audio.mkdir(exist_ok=True)
    for key in ('mix.flac','audio.json'):
        a,b=OUT/key,audio/key
        shutil.copyfile(b,a) if stats['reuse_audio'] else shutil.copyfile(a,b)
    if spec['episode'].startswith('ep') and spec['episode'][2:].isdigit() and int(spec['episode'][2:])>=8:
        quiet=[(f,v) for f,v in read(OUT/'audio.json')['sections'] if v<=-48]
        if quiet: raise ValueError(f'Check the effects and room tone at frames {quiet} before rendering')
    split=time.monotonic()
    if changes:
        lanes=[[] for _ in range(stats['workers'])]
        for shot in changes:min(lanes,key=frames).append(shot)
        def worker(index):
            plan=OUT/f'work-{index}.json'
            write(plan,dict(episode=spec['episode'],renderer=spec['renderer'],cast_profile=spec.get('cast_profile'),jobs=lanes[index]))
            run(sys.executable,'-u','../studio/scene_worker.py',str(plan),cwd='jax_donut')
        with ThreadPoolExecutor(max_workers=len(lanes)) as pool:
            list(pool.map(worker,range(len(lanes))))
        for j in changes:
            p=Path(j['target'])
            p.with_suffix('.sha').write_text(checksum(p))
    stats['picture_s']=round(time.monotonic()-split,2)
    split=time.monotonic()
    raw=OUT/'all.h264'
    metrics=[]
    with raw.open('wb') as stream:
        for j in jobs:
            p=Path(j['target'])
            metrics.extend(read(p.with_suffix('.json')))
            with p.open('rb') as source:shutil.copyfileobj(source,stream)
    assert [m[0] for m in metrics]==list(range(stats['count']))
    poses={str(row[0]):row[2] for row in metrics if len(row)>2}
    write(OUT/'frames.json',dict(count=len(metrics),min_raw_standard_deviation=min(metrics,key=lambda m:m[1])[:2],
              identical_pairs=[],**({'performance':poses} if poses else {})))
    target=OUT/(spec['episode']+'.mp4')
    run('ffmpeg','-v','error','-y','-r','30','-f','h264','-i',raw,'-i',OUT/'mix.flac','-c:v','copy','-c:a','aac','-b:a','288k','-movflags','+faststart',target)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',target]))
    write(OUT/'probe.json',probe)
    v,a=probe['streams']
    assert (v['width'],v['height'],int(v['nb_frames']),v['avg_frame_rate'],a['channels'])==(1080,1920,stats['count'],'30/1',2)
    assert abs(float(v['duration'])-float(a['duration']))<1/30
    # Decode once. Collect just the changed cuts and their neighbors.
    points=set()
    for j in changes:
        l,h=j['frames']
        points.update([l-1,l,(l+h)//2,h-1,h])
    points.update(f for f in spec.get('contacts',[]) if any(j['frames'][0]<=f<j['frames'][1] for j in changes))
    picks=sorted(f for f in points if 0<=f<len(metrics))
    cmd=['ffmpeg','-v','error','-xerror','-y','-i',target]
    if picks:
        select='+'.join('eq(n,%d)'%f for f in picks)
        cmd+=['-vf',f"select='{select}',scale=216:384,tile=8x{(len(picks)+7)//8}",'-fps_mode','passthrough','-q:v','3',OUT/'review-%d.jpg']
    run(*cmd,'-map','0:a','-map','0:v','-f','null','-')
    run(sys.executable,'studio/'+spec['checker']+'.py','out')
    stats.update(audio_sha256=checksum(OUT/'mix.flac'),video_sha256=checksum(raw),review_frames=picks,export_s=round(time.monotonic()-split,2),
                 total_s=round(time.monotonic()-start,2),segments={j['name']:Path(j['target']).with_suffix('.sha').read_text() for j in jobs})
    write(OUT/'timing.json',stats)
    (OUT/'SHA256SUMS').write_text(checksum(target)+'  '+target.name+'\n')
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:
            print('### Scene build',file=f)
            print('\n|3D frames|Overlay only|Reused|Picture seconds|Total build seconds|\n|---|---|---|---|---|',file=f)
            print('|'.join(str(stats[k]) for k in ('rendered','recomposed','reused','picture_s','total_s')),file=f)
            print('\nChanged shots: '+(', '.join(stats['changed']) or 'none'),file=f)
    print('RESULT',json.dumps({k:v for k,v in stats.items() if k not in ('review_frames','segments')}))
    print('SEGMENTS',json.dumps(stats['segments']))
    raw.unlink()
    keep={audio.name}
    for j in jobs:
        keep.add(Path(j['plate']).name)
        keep.add(Path(j['target']).stem)
    for path in CACHE.iterdir():
        if path.stem not in keep:
            if path.is_dir():shutil.rmtree(path)
            else:path.unlink()
if __name__=='__main__':main()
