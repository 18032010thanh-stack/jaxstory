"""Offline checks for studio-reviewed deliveries. No renderer or media downloads."""
from pathlib import Path
import json
import re
import subprocess
import sys

from templates.original import compile_plan

ROOT=Path(__file__).resolve().parents[1]

def read(file):
    return json.loads(file.read_text())

def verify():
    changed=0
    series=read(ROOT/'studio/series.json')
    for name,label in series.get('studio_reviewed',{}).items():
        key=name.lower()
        folder=ROOT/'studio/episodes'
        meta=read(folder/(key+'.json'))
        assert label==f"{meta['name']} V{meta['version']}"
        assert meta['status']=='studio-reviewed' and meta['review_notes'].strip()
        history=ROOT/meta['review']
        assert re.fullmatch('[0-9a-f]{64}',meta['sha256'])
        assert (history/'SHA256SUMS').read_text().split()==[meta['sha256'],meta['production_file']]
        for field in ('delivery_commit','source_commit'):
            assert re.fullmatch('[0-9a-f]{40}',meta[field])
        assert meta['source_commit']!=meta['delivery_commit']
        assert meta['download'].endswith('/'+meta['delivery_commit']+'/'+meta['production_file'])
        assert (history/'review.jpg').stat().st_size>0
        assert read(history/'routes.json')
        timing=read(history/'timing.json')
        assert timing['episode']==key and timing['count']==meta['frame_count']
        spec=read(folder/(key+'.scenes.json'))
        assert set(timing['segments'])==set(spec['scenes'])
        brief=ROOT/'studio/templates'/(key+'.brief.json')
        if brief.exists():
            draft=compile_plan(read(brief), archived=key in {'ep06','ep06v2','ep07','ep07v2'})
            assert draft['usage']==read(folder/(key+'.usage.json'))
            assert draft['clock']['END']==meta['frame_count']
            for shot,values in draft['spec']['scenes'].items():
                assert spec['scenes'][shot]['frames']==values['frames']
        subprocess.run([sys.executable,str(ROOT/'studio'/('check_'+key+'.py')),str(history)],check=True)
        changed+=1
    print('Validated',changed,'studio-reviewed records, delivery paths and stored media checks.')

if __name__=='__main__':verify()
