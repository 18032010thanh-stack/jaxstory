#!/usr/bin/env python3
"""Apply the verified Q-only source correction and replay Slipper S04-Q."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, shutil, sys, tempfile

HERE = Path(__file__).resolve().parent
SMOKE_FRAMES = [810,850,879,880,914,948,949,1100,1282]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify_files(source, manifest, target=None):
    for row in manifest['files']:
        rel=Path(row['path'])
        if rel.is_absolute() or '..' in rel.parts:
            raise ValueError('Invalid package manifest entry.')
        f=source/rel
        if f.is_symlink() or f.stat().st_size!=row['bytes'] or sha(f)!=row['sha256']:
            raise ValueError(f'Package file mismatch: {rel}')
        if target is not None:
            dst=target/rel
            if dst.exists():
                raise ValueError(f'Duplicate payload path: {rel}')
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(f,dst)

def apply_patch(work):
    patch=json.loads((HERE/'SCENE04_Q_PATCH.json').read_text())
    src=work/patch['source_file'];dst=work/patch['output_file']
    if src.name!='scene04_school.py' or dst.name!='scene04_school_Q.py':
        raise ValueError('Invalid Q source patch paths.')
    if sha(src)!=patch['portable_previous_sha256']:
        raise ValueError('O script does not match the pinned portable source.')
    lines=src.read_text().splitlines(keepends=True)
    for e in reversed(patch['edits']):
        i,j=e['start_line_0based'],e['end_line_exclusive']
        if not 0<=i<=j<=len(lines) or lines[i:j]!=e['old']:
            raise ValueError(f'Q patch does not match source at line {i+1}.')
        lines[i:j]=e['new']
    dst.write_bytes(''.join(lines).encode('utf-8'))
    if sha(dst)!=patch['portable_current_sha256']:
        raise ValueError('Reconstructed Q script checksum mismatch.')
    lock=json.loads((work/'locked/SCENE04_Q_APPROVAL.json').read_text())
    if lock['source_code_sha256']!=sha(dst) or lock['status']!='INDEPENDENT_SCENE_PASS':
        raise ValueError('Q scope/checksum does not match the current approval.')
    return dst

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True,help='Exact published S01–03 source export')
    p.add_argument('--o',type=Path,required=True,help='Exact published S04-O incremental source export')
    p.add_argument('--repo',type=Path,required=True,help='Separate canonical authorized jaxstory checkout at pinned commit')
    p.add_argument('--out',type=Path,required=True,help='Output outside base/O/Q export trees')
    p.add_argument('--blender',default='blender')
    p.add_argument('--frames',nargs='+',type=int,help='Native frames 810–1282 inclusive')
    p.add_argument('--smoke',action='store_true',help='Changed opening, cut-boundary and stable tail sample frames')
    p.add_argument('--hydrate-only',choices=['S04_Q_F850','S04_Q_F914'],help='Restore a new editable pose .blend locally')
    a=p.parse_args()
    base,o,repo,out=(z.resolve() for z in (a.base,a.o,a.repo,a.out))
    if any(out==r or r in out.parents for r in (base,o,HERE)):
        p.error('Keep generated output outside the three portable exports.')
    if a.frames and not all(810<=f<=1282 for f in a.frames):
        p.error('S04 native frames are 810–1282 inclusive.')
    req=json.loads((HERE/'BASE_REQUIREMENTS.json').read_text())
    if sha(base/'MANIFEST.json')!=req['base_manifest_sha256'] or sha(o/'MANIFEST.json')!=req['o_manifest_sha256']:
        raise ValueError('The prior base/O manifest hashes do not match the Q dependency pin.')
    if (HERE/'MANIFEST.json').is_file():
        verify_files(HERE,json.loads((HERE/'MANIFEST.json').read_text()))
    with tempfile.TemporaryDirectory(prefix='slipper_s04_q_') as tmp:
        work=Path(tmp)/'merged'
        work.mkdir()
        verify_files(base,json.loads((base/'MANIFEST.json').read_text()),work)
        verify_files(o,json.loads((o/'MANIFEST.json').read_text()))
        verify_files(o/'payload',json.loads((o/'PAYLOAD_MANIFEST.json').read_text()),work)
        verify_files(HERE/'payload',json.loads((HERE/'PAYLOAD_MANIFEST.json').read_text()),work)
        apply_patch(work)
        spec=importlib.util.spec_from_file_location('slipper_base_replay',work/'render_scene.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        module.PARTS={'S04':[('scene04_school_Q','SCENE04',810,1282)]}
        module.SMOKE={'S04':SMOKE_FRAMES}
        args=['render_scene.py','--repo',str(repo),'--out',str(out),'--blender',a.blender,'--scene','S04']
        if a.frames:
            args+=['--frames',*map(str,a.frames)]
        if a.smoke:
            args+=['--smoke']
        if a.hydrate_only:
            args+=['--hydrate-only',str(work/'pose_snapshots'/(a.hydrate_only+'.blend'))]
        saved=sys.argv
        try:
            sys.argv=args
            module.main()
        finally:
            sys.argv=saved
if __name__=='__main__':main()
