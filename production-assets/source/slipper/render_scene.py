#!/usr/bin/env python3
"""Replay the approved Slipper picture from native frame code, with no source MP4."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess as sp, sys, tempfile, zipfile

BASE = Path(__file__).resolve().parent
PIN = '80a4d152e7f34c38513b5b0d8279552b41dc468f'
CAST = Path('render/cast-pack-E/Slipper_Cast_Authoring.blend')
PARTS = {
    'S01': [('opening_scene1_supportfix', 'SL01', 0, 97), ('sl02_retake_c', 'SL02', 98, 152),
            ('sl03_retake_a', 'SL03', 153, 209), ('sl04_retake_c', 'SL04', 210, 271)],
    'S02': [('sl05_retake_i', 'SL05', 272, 342), ('sl06_retake_d', 'SL06', 343, 381),
            ('sl07_retake_e', 'SL07', 382, 423), ('sl08_retake_h', 'SL08', 424, 462)],
    'S03': [('sl09_retake_hfinalcheck', 'SL09', 463, 551), ('sl10_retake_f', 'SL10', 552, 581),
            ('scene03_full', 'SCENE03', 582, 809)],
}
SMOKE = {'S01': [92, 113, 169, 250], 'S02': [317, 360, 404, 445], 'S03': [519, 579, 647]}

def check_repo(p):
    actual = sp.check_output(['git', '-C', str(p), 'rev-parse', 'HEAD'], text=True).strip()
    if actual != PIN:
        raise ValueError(f'Use the canonical dependency checkout at {PIN}; got {actual}.')
    changed = sp.check_output(['git', '-C', str(p), 'status', '--porcelain', '--untracked-files=no',
                               '--', 'assets/cast', 'lab', 'scripts', 'handoff/face'], text=True)
    if changed:
        raise ValueError('Canonical tracked asset files must match the pinned checkout.')

def expand_misc(repo, dst):
    for name, expected in [('RbxFacePanelRig_v0.1_MrXen0.zip', 'RbxFacePanelRig_v0.1_MrXen0'),
                           ('exporter-773bc81.zip', 'rbx-faceanim-exporter-')]:
        with zipfile.ZipFile(repo/'handoff/face'/name) as z:
            for entry in z.infolist():
                p = Path(entry.filename)
                if p.is_absolute() or '..' in p.parts or not p.parts[0].startswith(expected):
                    raise ValueError('Unexpected canonical archive entry.')
            z.extractall(dst)

def run_blender(blender, script, args, env, load=None):
    args = list(map(str,args))
    cmd = [blender,'-b','--disable-autoexec','-t','2'] + ([str(load)] if load else ['--factory-startup'])
    sp.run(cmd+['--python-exit-code','11','-P',str(script),'--',*args],env=env,check=True)


def assemble_blend(source, spec, target):
    data=bytearray()
    for part in spec['parts']:
        raw=(source.parent/part['file']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==part['sha256'] and len(raw)==part['bytes'], 'Blend part integrity failure.'
        data.extend(raw)
    assert hashlib.sha256(data).hexdigest()==spec['sha256'], 'Portable blend checksum changed.'
    target.write_bytes(data)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', required=True, type=Path, help='Canonical jaxstory checkout at pinned commit')
    p.add_argument('--blender', default='blender')
    p.add_argument('--out', required=True, type=Path, help='New build directory outside this export')
    p.add_argument('--scene', choices=list(PARTS)+['all'], default='all')
    p.add_argument('--frames', nargs='+', type=int, help='Explicit native-frame numbers')
    p.add_argument('--smoke', action='store_true', help='One representative actual frame per source segment')
    p.add_argument('--hydrate-only', type=Path, help='Prepare a locally usable cast or sampled pose .blend')
    a=p.parse_args()
    repo=a.repo.resolve();out=a.out.resolve()
    if out == BASE or BASE in out.parents:
        p.error('Select a build directory outside the portable export.')
    if a.hydrate_only and not a.hydrate_only.resolve().is_relative_to(BASE):
        p.error('Use a source snapshot from this export.')
    version=sp.check_output([a.blender,'--version'],text=True).splitlines()[0]
    if not version.startswith('Blender 4.3.2'):
        print('Warning: approval used Blender 4.3.2; exact appearance may vary.', file=sys.stderr)
    check_repo(repo)
    out.mkdir(parents=True,exist_ok=True)
    # The original build scripts expect a relative Misc tree and create diagnostic
    # subdirectories next to themselves. Use an isolated writable copy for that.
    with tempfile.TemporaryDirectory(prefix='slipper_replay_') as w:
        W=Path(w); P=W/'workspace'
        shutil.copytree(BASE,P,ignore=shutil.ignore_patterns('pose_snapshots','__pycache__','.git','*.blend1','*.blend.part*'))
        locks=json.loads((BASE/'locked/CAST_E/APPROVAL.json').read_text())
        assemble_blend(BASE/CAST,locks,P/CAST)
        misc=P/'Misc';expand_misc(repo,misc)
        local_cast=W/'Slipper_Cast_Runtime.blend'
        env=os.environ.copy()
        for k in tuple(env):
            if k.startswith('SL') and (k.endswith('_OUT') or k in ('SL_WIDTH','SL10_CAM')):
                env.pop(k)
        env.update(JAX_STORYTIME_REPO=str(repo),SLIPPER_CAST_RUNTIME=str(local_cast),SL_WIDTH='432')
        if a.hydrate_only:
            f=a.hydrate_only.resolve()
            if f == BASE/CAST:
                f = P/CAST
            elif not f.is_file():
                spec=json.loads(f.with_name(f.name+'.json').read_text())
                target=W/f.name
                assemble_blend(f,spec,target)
                f=target
            dst=out/f'{f.stem}_local.blend'
            run_blender(a.blender,P/'hydrate_blend.py',[repo,misc,dst],env,load=f)
            assert dst.is_file()
            return
        run_blender(a.blender,P/'hydrate_blend.py',[repo,misc,local_cast],env,load=P/CAST)
        assert local_cast.is_file()
        for scene in PARTS if a.scene=='all' else [a.scene]:
            wanted=set(a.frames if a.frames else SMOKE[scene] if a.smoke else range(PARTS[scene][0][2],PARTS[scene][-1][3]+1))
            dest=out/scene
            dest.mkdir(parents=True,exist_ok=True)
            count=0
            for script,tag,first,last in PARTS[scene]:
                frames=sorted(wanted & set(range(first,last+1)))
                if not frames:continue
                render_dir=P/'build'/tag
                shot_env=dict(env,**{tag+'_OUT':str(render_dir)})
                mode='motion' if len(frames)==last-first+1 else 'keys'
                run_blender(a.blender,P/(script+'.py'),[mode,*(frames if mode=='keys' else [])],shot_env)
                if tag=='SL08':
                    sp.run([sys.executable,str(P/'audit/composite_spa_g.py'),str(render_dir)],check=True)
                for f in frames:
                    file=f'f{f:05d}.png';shutil.copy2(render_dir/file,dest/file);count+=1
            if not count:
                raise ValueError(f'No requested frames belong to {scene}.')
            if count==PARTS[scene][-1][3]-PARTS[scene][0][2]+1:
                sp.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-framerate','60',
                        '-start_number',str(PARTS[scene][0][2]),'-i',str(dest/'f%05d.png'),'-frames:v',str(count),
                        '-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-movflags','+faststart',
                        str(out/f'{scene}_replay_silent.mp4')],check=True)
            print(f'{scene}: {count} regenerated native PNGs', flush=True)
if __name__=='__main__':main()
