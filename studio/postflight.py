"""Verify an Actions export, then archive evidence after the editorial pass."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

def read(path):
    return json.loads(path.read_text())

def validate(root,episode):
    spec=read(Path('studio/episodes')/(episode+'.scenes.json'))
    report=read(root/'timing.json')
    if report['episode']!=episode or report['mode']=='preview':
        raise ValueError('Expected a full movie artifact for '+episode)
    clips=list(root.glob('*.mp4'))
    if len(clips)!=1 or clips[0].stem!=episode: raise ValueError('Unexpected master')
    digest=hashlib.sha256(clips[0].read_bytes()).hexdigest()
    assert (root/'SHA256SUMS').read_text().split()==[digest,clips[0].name]
    assert report['count']==report['rendered']+report['reused']+report['recomposed']
    assert set(report['segments'])==set(spec['scenes'])
    picks=set(report['review_frames'])
    for name in report['changed']:
        a,b=spec['scenes'][name]['frames']
        points={a-1,a,(a+b)//2,b-1,b}|{f for f in spec['contacts'] if a<=f<b}
        assert {f for f in points if 0<=f<report['count']}<=picks, name
    if picks:assert (root/'review-1.jpg').stat().st_size>0
    if report['rendered'] and spec.get('routes'):assert read(root/'routes.json')
    subprocess.run([sys.executable,'studio/'+spec['checker']+'.py',str(root)],check=True)
    return dict(episode=episode,sha256=digest,review_frames=len(picks),
                new_shots=report['changed'],audio_cues=len(read(root/'audio.json')['cues']))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('episode')
    parser.add_argument('artifact',type=Path)
    args=parser.parse_args()
    print(json.dumps(validate(args.artifact,args.episode),indent=2))
