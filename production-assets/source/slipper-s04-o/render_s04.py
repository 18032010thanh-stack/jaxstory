#!/usr/bin/env python3
"""Replay S04-O from the approved portable S01–03 base and this add-on."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, shutil, sys, tempfile

HERE = Path(__file__).resolve().parent
S04_FRAMES = [850, 963, 1045, 1100, 1214, 1265]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def install_files(source, target, manifest):
    for row in manifest['files']:
        relative = Path(row['path'])
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError('Invalid package manifest entry.')
        f, dst = source/relative, target/relative
        if f.is_symlink() or dst.exists() or f.stat().st_size!=row['bytes'] or sha(f)!=row['sha256']:
            raise ValueError(f'Input mismatch or duplicate package file: {relative}')
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(f,dst)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path,required=True,help='Slipper S01–03 portable export containing its published MANIFEST.json')
    parser.add_argument('--repo',type=Path,required=True,help='Separate authorized canonical jaxstory pinned checkout')
    parser.add_argument('--out',type=Path,required=True,help='New output directory outside the two packages')
    parser.add_argument('--blender',default='blender')
    parser.add_argument('--frames',nargs='+',type=int,help='Selected native frames 810 to 1282')
    parser.add_argument('--smoke',action='store_true',help='Six representative native frames')
    parser.add_argument('--hydrate-only',choices=['S04_F1100','S04_F1265'],help='Create a local editable pose with restored textures')
    a=parser.parse_args()
    base, repo, out = (p.resolve() for p in (a.base,a.repo,a.out))
    if out==base or base in out.parents or out==HERE or HERE in out.parents:
        parser.error('Keep generated output outside both portable handoff directories.')
    req=json.loads((HERE/'BASE_REQUIREMENT.json').read_text())
    if sha(base/'MANIFEST.json')!=req['base_manifest_sha256']:
        raise ValueError('Use the exact published S01–03 portable base manifest identified in BASE_REQUIREMENT.json.')
    if a.frames and not all(810<=f<=1282 for f in a.frames):
        parser.error('S04 native frames are 810–1282 inclusive.')
    with tempfile.TemporaryDirectory(prefix='slipper_s04_') as tmp:
        work=Path(tmp)/'merged'
        work.mkdir()
        install_files(base, work, json.loads((base/'MANIFEST.json').read_text()))
        install_files(HERE/'payload', work, json.loads((HERE/'PAYLOAD_MANIFEST.json').read_text()))
        spec=importlib.util.spec_from_file_location('slipper_base_replay',work/'render_scene.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        module.PARTS={'S04':[('scene04_school','SCENE04',810,1282)]}
        module.SMOKE={'S04':S04_FRAMES}
        args=['render_scene.py','--repo',str(repo),'--out',str(out),'--blender',a.blender,'--scene','S04']
        if a.frames:
            args+=['--frames',*map(str,a.frames)]
        if a.smoke:
            args+=['--smoke']
        if a.hydrate_only:
            args+=['--hydrate-only',str(work/'pose_snapshots'/(a.hydrate_only+'.blend'))]
        previous=sys.argv
        try:
            sys.argv=args
            module.main()
        finally:
            sys.argv=previous
if __name__=='__main__':main()
