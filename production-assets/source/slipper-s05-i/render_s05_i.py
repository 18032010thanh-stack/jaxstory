#!/usr/bin/env python3
"""Replay S05-I from the pinned exported Slipper S01–03, O, and Q dependencies."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,sys,tempfile
HERE=Path(__file__).resolve().parent
S05_FRAMES=[1283,1292,1383,1384,1388,1419,1438,1439,1480,1481,1519,1580,1602]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def import_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for opt,label in [('base','Published Slipper S01–03 portable source'),('o','Published Slipper S04-O source'),('q','Published Slipper S04-Q correction'),('repo','Authorized pinned canonical jaxstory checkout'),('out','New output directory outside all packages')]:
        p.add_argument('--'+opt,type=Path,required=True,help=label)
    p.add_argument('--blender',default='blender')
    p.add_argument('--frames',nargs='+',type=int,help='Native frames 1283–1602 inclusive')
    p.add_argument('--smoke',action='store_true',help='Representative native scene and cut anchors')
    p.add_argument('--hydrate-only',choices=['S05_I_F1388','S05_I_F1580'],help='Restore one local sampled Blender pose')
    a=p.parse_args()
    base,o,q,repo,out=(z.resolve() for z in (a.base,a.o,a.q,a.repo,a.out))
    if any(out==r or r in out.parents for r in (base,o,q,HERE)):
        p.error('Keep generated output outside the source packages.')
    if a.frames and not all(1283<=f<=1602 for f in a.frames):
        p.error('Native frame range is 1283–1602 inclusive.')
    req=json.loads((HERE/'BASE_REQUIREMENTS.json').read_text())
    for source,key in ((base,'base_manifest_sha256'),(o,'o_manifest_sha256'),(q,'q_manifest_sha256')):
        if sha(source/'MANIFEST.json')!=req[key]:
            raise ValueError(f'Prior package checksum mismatch: {key}')
    # Fully verify Q before loading its reviewed package verifier.
    # O/Q historical outgoing relation is independently recorded and checked.
    for row in json.loads((q/'MANIFEST.json').read_text())['files']:
        rel=Path(row['path'])
        if rel.is_absolute() or '..' in rel.parts:raise ValueError('Invalid Q manifest entry.')
        f=q/rel
        if f.is_symlink() or f.stat().st_size!=row['bytes'] or sha(f)!=row['sha256']:raise ValueError(f'Q dependency file mismatch: {rel}')
    qutil=import_module('slipper_q_replay',q/'render_s04_q.py')
    if (HERE/'MANIFEST.json').is_file():
        qutil.verify_files(HERE,json.loads((HERE/'MANIFEST.json').read_text()))
    with tempfile.TemporaryDirectory(prefix='slipper_s05_i_') as tmp:
        work=Path(tmp)/'merged';work.mkdir()
        qutil.verify_files(base,json.loads((base/'MANIFEST.json').read_text()),work)
        qutil.verify_files(o,json.loads((o/'MANIFEST.json').read_text()))
        qutil.verify_files(o/'payload',json.loads((o/'PAYLOAD_MANIFEST.json').read_text()),work)
        qutil.verify_files(q/'payload',json.loads((q/'PAYLOAD_MANIFEST.json').read_text()),work)
        qutil.apply_patch(work)
        qutil.verify_files(HERE/'payload',json.loads((HERE/'PAYLOAD_MANIFEST.json').read_text()),work)
        qlock=json.loads((work/'locked/SCENE04_Q_APPROVAL.json').read_text())
        if not qlock['outgoing_identical_to_O_decoded'] or qlock['actual_sha256']!=req['current_visual_predecessor_actual_sha256']:
            raise ValueError('Q outgoing continuity does not match the exact historical O setup.')
        slock=json.loads((work/'locked/SCENE05_APPROVAL.json').read_text())
        assert sha(work/slock['source_code'])==slock['source_code_sha256']
        assert sha(work/slock['motion_config'])==slock['motion_config_sha256']
        m=import_module('slipper_base_replay',work/'render_scene.py')
        m.PARTS={'S05':[('scene05_principal_I','SCENE05',1283,1602)]};m.SMOKE={'S05':S05_FRAMES}
        args=['render_scene.py','--repo',str(repo),'--out',str(out),'--blender',a.blender,'--scene','S05']
        if a.frames:args+=['--frames',*map(str,a.frames)]
        if a.smoke:args+=['--smoke']
        if a.hydrate_only:args+=['--hydrate-only',str(work/'pose_snapshots'/(a.hydrate_only+'.blend'))]
        old=sys.argv
        try:
            sys.argv=args;m.main()
        finally:
            sys.argv=old
        if not a.hydrate_only:
            renderer=import_module('caption_s05_i',work/'caption_s05_i.py')
            raw=out/'S05'
            full=all((raw/f'f{f:05d}.png').is_file() for f in range(1283,1603))
            video=out/'S05_I_captioned_replay_silent.mp4' if full else None
            fs=renderer.caption(raw,out/'S05_captioned',video)
            print('S05 authored picture captions composited:',len(fs))
            if full:
                print('Captioned silent replay:',video)
if __name__=='__main__':main()
