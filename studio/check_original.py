"""Verify an independent brief, reusable shots and set-local changes without EGL."""
import copy
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import scene_build as build
import catalog
import registry
from templates.original import compile_plan
from templates.story import compile_story

def rejects(fn,*args):
    try:fn(*args)
    except ValueError:return
    raise AssertionError(f'{fn.__name__} accepted invalid input')

brief=build.read(Path('studio/templates/original.example.json'))
plan=compile_plan(brief)
assert plan['spec']['cast_profile']=='jax20_ai1'
assert 'cast_profile' not in compile_plan(brief,archived=True)['spec']
from prevention import interaction
# School POV preserves acting checks and excludes the subscriber sequence.
for episode,frames in [('ep10v3',330),('ep11v3',340)]:
    school=build.read(Path('studio/templates/'+episode+'.brief.json'))
    result=compile_plan(school)
    assert result['clock']['END']==frames and set(result['clock'])=={'CUTS','END'}
    assert all('overlay' not in shot for shot in result['spec']['scenes'].values())
    assert interaction(school)
    for cue in ({'goal':1000000},{'click_frames':29}):
        rejects(compile_plan,{**school,**cue})
    for cue in ({'beat':'loading'},{'beat':'reveal'},{'phone_taps':[5]},{'assets':['subscribe']}):
        bad=copy.deepcopy(school)
        bad['shots'][-1].update(cue)
        rejects(compile_plan,bad)
    bad=copy.deepcopy(school)
    bad['interaction']['adjustment']=bad['interaction']['cue']
    rejects(interaction,bad)
for old in ('mimi','ziggy'):
    for key in (old,catalog.lookup(old)[1]['id']):
        stale=copy.deepcopy(brief)
        stale['shots'][0]['assets'].append(key)
        rejects(interaction,stale)
assert plan['clock']==dict(CUTS=[0,97,473,553,695],END=695,LOAD=473,CLICK=524,REVEAL=553)
assert plan['spec']['contacts']==[0,8,26,33,45,57,74,90]
assert plan['spec']['scenes']['wait']['overlay']=={'subscribe':True}
assert plan['cues'][1]['frames']==[97,473]
for assets in plan['usage'].values():
    for asset in assets:catalog.lookup(asset)
for key,bad in [('goal',-2),('episode','ep04'),('premise',' ')]:
    rejects(compile_plan,{**brief,key:bad})
for index,key,bad in [(0,'duration_frames',603),(0,'contacts',[97]),(1,'set','plaza'),
                      (0,'beat','setup'),(1,'sound',''),(2,'duration_frames',29),
                      (3,'beat','cutaway'),(3,'name','wait'),(0,'assets','jax')]:
    invalid=copy.deepcopy(brief)
    invalid['shots'][index][key]=bad
    rejects(compile_plan,invalid)
# Old records remain readable. A quiet family opening cannot start a new cut.
family=copy.deepcopy(brief)
family['premise']='Jax learns to ride a bike with his family.'
family['shots'][0].update(name='discovery',beat='hook',action='Dad steadies the bike while Jax reaches for a pedal.',
                          camera='Frame the wheel and both hands.',sound='A freewheel ticks.',assets=['jax'])
rejects(compile_plan,family)
assert compile_plan(family,archived=True)['clock']==plan['clock']
rejects(compile_plan,dict(family,shots=[]))
for field,bad in [('beat',''),('action',''),('camera',''),('sound','')]:
    invalid=copy.deepcopy(brief)
    invalid['shots'][0][field]=bad
    rejects(compile_plan,invalid)
limit=copy.deepcopy(brief)
limit['shots'][0]['duration_frames']=602
assert compile_plan(limit)['clock']['END']==1200
spec=build.read(Path('studio/episodes/ep04.scenes.json'))
moved=compile_story(['ep04_sour_face','live_reveal','ep04_barrier'])
assert [s['frames'] for s in moved['shots']]==[[0,65],[65,112],[112,145]]
assert [s['source_frame'] for s in moved['shots']]==[264,928,21]
assert 'sour_lips' in moved['shots'][0]['assets']
history=registry.usage(list(catalog.entries()))
assert any(u.get('shot')=='sour_face' for u in history[catalog.lookup('sour_lips')[1]['id']])
spec['sets']['plaza']=spec['sets'].pop('montage')
rejects(build.plan_for,spec)
for s in spec['scenes'].values():
    if s['set']=='montage':s['set']='plaza'
def targets():return {j['name']:j['target'] for j in build.plan_for(spec)}
before=targets()
checksum=build.checksum
with patch.object(build,'checksum',lambda p:'changed' if p.name=='lemon.glb' else checksum(p)):
    after=targets()
assert {n for n in before if before[n]!=after[n]}=={n for n,s in spec['scenes'].items() if s['set']=='plaza'}
# A new sidecar registers by name, keeps a stable ID and requires rights.
with TemporaryDirectory() as d:
    folder=Path(d)
    (folder/'ep04').symlink_to(registry.LIB/'ep04',target_is_directory=True)
    (folder/'catalog').symlink_to(registry.LIB/'catalog',target_is_directory=True)
    path=folder/'desk_lamp.asset.json'
    data=dict(category='props',source='studio/library/furnishings.py',entry='floor_lamp',notes='Test lamp')
    path.write_text(json.dumps(data))
    rejects(list,registry.discovered(folder))
    path.write_text(json.dumps(dict(data,license='Original studio geometry')))
    def entry():
        return next(row for group,name,row in registry.discovered(folder) if name=='desk_lamp')
    assert entry()['entry']=='floor_lamp'
    with patch.object(registry,'discovered',lambda:iter([('props','desk_lamp',data.copy())])):
        first=next(registry.entries(catalog.CAT))[1]['id']
        assert first==next(registry.entries(catalog.CAT))[1]['id']
print('Original brief, 40s cap, usage, mixed episode timing and scoped set edits passed.')
