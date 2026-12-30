#!/usr/bin/env python3
"""Replay whole Slipper S06-G from exact earlier published authorized packages.
No private original source video or scene comparison assets required.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,sys,tempfile
HERE=Path(__file__).resolve().parent
NATIVE=range(1603,1936)
POSES=[1630,1703,1753,1770,1826,1844,1868,1906]
SMOKE=[1603,1630,1682,1683,1703,1753,1754,1770,1815,1816,1825,1826,1844,1849,1868,1876,1877,1906,1935]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def verify(p):
    j=json.loads((p/'MANIFEST.json').read_text())
    for row in j['files']:
        path=Path(row['path'])
        if path.is_absolute() or '..' in path.parts:raise ValueError('Unsafe manifest entry')
        f=p/path
        if f.is_symlink() or f.stat().st_size!=row['bytes'] or sha(f)!=row['sha256']:raise ValueError(f'Manifest mismatch: {path}')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('base','o','q','s05','repo','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--blender',default='blender')
    p.add_argument('--frames',nargs='+',type=int)
    p.add_argument('--smoke',action='store_true',help='All-native physical guard then source representative picture rebuild')
    p.add_argument('--guard-only',action='store_true',help='All native physical guard, no picture rendering')
    p.add_argument('--hydrate-only',type=int,choices=POSES,help='Restore one editable actual native sampled pose locally')
    a=p.parse_args()
    base,o,q,s05,repo,out=(getattr(a,k).resolve() for k in ('base','o','q','s05','repo','out'))
    if any(out==r or r in out.parents for r in (base,o,q,s05,HERE)):p.error('Keep generated output outside fixed packages.')
    frames=sorted(set(a.frames or (SMOKE if a.smoke else NATIVE)))
    assert frames and all(f in NATIVE for f in frames)
    req=json.loads((HERE/'BASE_REQUIREMENTS.json').read_text())
    for pkg,name in ((base,'base'),(o,'o'),(q,'q'),(s05,'s05')):
        assert sha(pkg/'MANIFEST.json')==req[name+'_manifest_sha256'],name
    verify(q);qutil=module('slipper_prior_q',q/'render_s04_q.py')
    if (HERE/'MANIFEST.json').is_file():verify(HERE)
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='slipper_s06_g_') as tmp:
        W=Path(tmp);work=W/'merged';work.mkdir()
        qutil.verify_files(base,json.loads((base/'MANIFEST.json').read_text()),work)
        for pkg in (o,q):
            if pkg!=q:verify(pkg)
            qutil.verify_files(pkg/'payload',json.loads((pkg/'PAYLOAD_MANIFEST.json').read_text()),work)
        qutil.apply_patch(work)
        verify(s05)
        qutil.verify_files(s05/'payload',json.loads((s05/'PAYLOAD_MANIFEST.json').read_text()),work)
        qutil.verify_files(HERE/'payload',json.loads((HERE/'PAYLOAD_MANIFEST.json').read_text()),work)
        assert sha(work/'audit/rigid_footplant_path.py')==req['prior_shared_footplant_sha256']
        previous=json.loads((work/'locked/SCENE05_APPROVAL.json').read_text())
        assert previous['status']=='INDEPENDENT_SCENE_PASS' and previous['actual_sha256']==req['current_visual_predecessor_actual_sha256']
        assert sha(work/previous['source_code'])==previous['source_code_sha256'] and sha(work/previous['motion_config'])==previous['motion_config_sha256']
        lock=json.loads((work/'locked/SCENE06_APPROVAL.json').read_text())
        for key,ck in (('source_code','source_code_sha256'),('immutable_base_F','immutable_base_F_sha256'),('motion_config','motion_config_sha256'),('award_config','award_config_sha256'),('outgoing_state','outgoing_state_sha256')):
            assert sha(work/lock[key])==lock[ck],key
        m=module('slipper_base_replay',work/'render_scene.py')
        m.check_repo(repo)
        misc=work/'Misc';m.expand_misc(repo,misc)
        misc_path,=misc.rglob('textures/Misc')
        env=os.environ.copy()
        for k in tuple(env):
            if k.startswith('SL') and (k.endswith('_OUT') or k in ('SL_WIDTH','SL10_CAM')):env.pop(k)
        env.update(JAX_STORYTIME_REPO=str(repo),SL_WIDTH='432')
        if a.hydrate_only:
            stored=W/'restored';subprocess.run([sys.executable,str(HERE/'scripts/restore_transport.py'),'--group','scene06','--output',str(stored)],check=True)
            native=stored/'native'/f'S06_F{a.hydrate_only}_reopen.blend'
            output=out/f'S06_F{a.hydrate_only}_local.blend'
            m.run_blender(a.blender,HERE/'scripts/relink_project_misc.py',['--misc-dir',misc_path,'--output',output],env,load=native)
            assert output.is_file()
            return
        # Reuse the actual previously published original donor. Distributable cast
        # carries no raw original face/hair, genuine local base hydrate restores it.
        cast_path=work/m.CAST
        acl=json.loads((work/'locked/CAST_E/APPROVAL.json').read_text())
        m.assemble_blend(cast_path,acl,cast_path)
        local_cast=W/'Slipper_Cast_Runtime.blend'
        m.run_blender(a.blender,work/'hydrate_blend.py',[repo,misc,local_cast],env,load=cast_path)
        env.update(SLIPPER_CAST_RUNTIME=str(local_cast),SLIPPER_CURRENT_OUTPUT=str(out/'S06'))
        mode='guard' if a.guard_only else 'full' if frames==list(NATIVE) else 'snap'
        m.run_blender(a.blender,work/'audit/scene06_guard_current.py',[mode,*frames],env)
        for n in ('S06_G_portable_full_guard.json','S06_G_required_misc_inventory.json'):
            shutil.copy2(work/'audit'/n,out/n)
        if not a.guard_only:
            cap=module('caption_s06_g',work/'caption_s06_g.py')
            movie=out/'S06_G_captioned_replay_silent.mp4' if frames==list(NATIVE) else None
            got=cap.caption(out/'S06',out/'S06_captioned',movie)
            assert got==frames
            print('Actual S06-G authored raw and captioned native replay:',len(got),flush=True)
if __name__=='__main__':main()
