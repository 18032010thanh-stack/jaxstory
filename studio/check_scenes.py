"""Cheap invalidation tests. No video, EGL, network or permanent cache needed."""
import copy, json, tempfile
from pathlib import Path
from unittest.mock import patch
import scene_build as b
from templates.story import compile_story
from produce import load

def stale(spec,force=()):
    return [j['name'] for j in b.plan_for(spec,force) if not j['reuse']]

def check():
    load()
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        script=root/'mix.py'
        script.write_text('from mix_pass import mix')
        foley=root/'foley'
        foley.mkdir()
        assert b.mix_dependencies(script,foley)==[Path('studio/mix_pass.py')]
        (foley/'hit.wav').write_bytes(b'fixture')
        (foley/'ignored.dat').touch()
        assert b.mix_dependencies(script,foley)==[Path('studio/mix_pass.py'),foley/'hit.wav']
        script.write_text('from mix_short import mix')
        assert b.mix_dependencies(script,foley)==[Path('studio/mix_short.py')]
    spec=b.read(Path('studio/episodes/ep03v2.scenes.json'))
    scenes=spec['scenes']
    assert len(scenes)==33
    story=compile_story(list(scenes))
    assert [s['frames'] for s in story['shots']]==[s['frames'] for s in scenes.values()]
    assert story['frame_count']==1160
    cut=compile_story(['live_reveal','subscribe_loading','live_reveal'])
    assert [s['frames'] for s in cut['shots']]==[[0,47],[47,127],[127,174]]
    assert [s['source_frame'] for s in cut['shots']]==[928,848,928]
    with tempfile.TemporaryDirectory() as d, patch.object(b,'CACHE',Path(d)):
        original=b.plan_for(spec)
        assert all(not j['reuse'] for j in original)
        for j in original:
            p=Path(j['target'])
            p.write_bytes(j['name'].encode())
            p.with_suffix('.sha').write_text(b.checksum(p))
            p.with_suffix('.json').write_text('[]')
            if 'overlay' in j:
                folder=Path(j['plate'])
                folder.mkdir()
                for f in range(*j['frames']):(folder/f'{f}.png').touch()
        assert stale(spec)==[]
        assert stale(spec,['jax_cries'])==['jax_cries']
        changed=copy.deepcopy(spec)
        changed['scenes']['subscribe_loading']['camera_drop']=.95
        assert stale(changed)==['subscribe_loading']
        assert not b.plan_for(changed)[28]['recompose']
        changed=copy.deepcopy(spec)
        changed['scenes']['subscriber_goal']['overlay']['heading']='Another title'
        assert stale(changed)==['subscriber_goal'] and b.plan_for(changed)[0]['recompose']
        changed['scenes']['run_to_door']['zoom']=1.1
        assert stale(changed)==['subscriber_goal','run_to_door']
        Path(original[7]['target']).write_bytes(b'corrupt')
        assert stale(spec)==['jax_cries']
        bad=copy.deepcopy(spec)
        bad['scenes']['live_reveal']['frames'][0]+=1
        try:b.plan_for(bad)
        except AssertionError:pass
        else:raise RuntimeError('gap not detected')
        assert not load()[0]['release'] or load()[0]['mode']!='preview'
    print('Scene recipes, independent camera, overlay plates, missing frames and corrupt cache checks passed.')
if __name__=='__main__':check()
