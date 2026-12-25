"""Discover approved file families and explicit declarations without importing EGL."""
import ast
import hashlib
import json
import re
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

ROOT=Path(__file__).resolve().parents[1]
LIB=ROOT/'studio/library'

def keys(source,name):
    for n in ast.parse((LIB/source).read_text()).body:
        if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')==name:
            return [ast.literal_eval(k) for k in n.value.keys],n.value.values
    raise ValueError(name)

def discovered(lib=LIB):
    approved=json.loads((lib/'ep04/kenney.json').read_text())
    models=sorted((lib/'ep04').glob('*/*.glb'))
    if {p.relative_to(lib/'ep04').as_posix() for p in models}!=set(approved):
        raise ValueError('Kenney model list differs from the verified manifest')
    for p in models:
        if approved.get(p.relative_to(lib/'ep04').as_posix())!=hashlib.sha256(p.read_bytes()).hexdigest():
            raise ValueError('Confirm model provenance before adding it to the Kenney subset: '+str(p))
        stem=p.stem.replace('-','_')
        yield 'models',stem,dict(source='studio/library/tabletop.py',entry='prop',
            file='studio/library/'+p.relative_to(lib).as_posix(),license='CC0 · Kenney',
            notes='Use prop('+repr(p.stem)+', m). '+('Ice cream cone.' if stem=='ice_cream_cne' else ''))
    for name in keys('materials.py','SWATCHES')[0]:
        yield 'materials','mat_'+name,dict(source='studio/library/materials.py',entry='paint',
            notes=f"Use paint(mesh, m, '{name}'). See surfaces/README.md for CC0 textures.")
    names,labels=keys('awards.py','TIERS')
    for n,label in zip(names,labels):
        yield 'awards','award_'+str(n),dict(source='studio/library/awards.py',entry='award',
            notes=f'{ast.literal_eval(label)} creator award · {n:,} subscribers. Use award(m, {n}).')
    for name,recipe in shot_recipes():
        a,b=recipe['frames']
        ep=recipe['spec'].split('.')[0]
        episode,_,revision=ep.partition('v')
        yield 'scenes','scene_'+name,dict(id=recipe['id'],source='studio/episodes/'+ep+'.py',
             entry='frame',frames=[a,(a+b)//2,b-1],episode=episode.upper(),
             **({'version':int(revision)} if revision else {}),
             notes=f"Use {name} with templates/story.py. Original timing and props.")
    for p in sorted(lib.glob('**/*.asset.json')):
        data=json.loads(p.read_text())
        if not data.get('license') or not data.get('notes'):
            raise ValueError('Provide license and notes in '+str(p))
        if p.name.startswith('jax20_'):
            data.setdefault('collection', p.relative_to(lib/'jax20').parts[0])
        yield data.pop('category'),p.name[:-11],data
    for item in json.loads((lib/'catalog/kit.json').read_text()):
        yield item.pop('category'),item.pop('name'),item

def entries(cat):
    for group,name,data in discovered():
        if not re.fullmatch('[a-z][a-z0-9_]*',group) or not re.fullmatch('[a-z][a-z0-9_]*',name):
            raise ValueError((group,name))
        data.setdefault('id',str(uuid5(NAMESPACE_URL,'jaxstory/library/'+name)))
        data.setdefault('frames',[])
        data.setdefault('episode',None)
        preview=cat/'previews'/(name+'.jpg')
        if preview.is_file():data['preview']=preview.relative_to(ROOT).as_posix()
        data['discovered']=True
        yield cat/group/(name+'.json'),data

def usage(records):
    """Index evidence, keeping source samples distinct from shot-level declarations."""
    by_id={r['id']:[] for p,r in records}
    names={name:r['id'] for p,r in records for name in [p.stem,*r.get('aliases',[])]}
    for p,r in records:
        if r.get('episode') and r['frames']:
            suffix='v'+str(r['version']) if 'version' in r else ''
            by_id[r['id']].append(dict(episode=r['episode'].lower()+suffix,frames=r['frames'],kind='samples'))
    for path in sorted((ROOT/'studio/episodes').glob('*.usage.json')):
        ep=path.name.split('.')[0]
        scenes=json.loads(path.with_name(ep+'.scenes.json').read_text())['scenes']
        rows=json.loads(path.read_text())
        if set(scenes)!=set(rows):raise ValueError('Check usage shots for '+ep)
        for shot,items in rows.items():
            if len(items)!=len(set(items)):raise ValueError('Duplicate asset in '+shot)
            for item in items:
                uid=names.get(item,item)
                if uid not in by_id:raise ValueError(f'{ep} {shot}: unknown asset {item}')
                by_id[uid].append(dict(episode=ep,shot=shot,frames=scenes[shot]['frames'],kind='shot'))
    return by_id

def shot_recipes():
    """New episodes opt in via usage and a corresponding frame adapter."""
    for path in sorted((ROOT/'studio/episodes').glob('*.usage.json')):
        episode=path.name.split('.')[0]
        if episode=='ep03v2':continue  # Frozen names and IDs in templates/scenes.json.
        spec=path.with_name(episode+'.scenes.json')
        shots=json.loads(spec.read_text())['scenes']
        uses=json.loads(path.read_text())
        for key,shot in shots.items():
            name=episode+'_'+key
            yield name,dict(id=str(uuid5(NAMESPACE_URL,'jaxstory/'+episode+'/'+key)),
                source=key,spec=spec.name,assets=uses[key],frames=shot['frames'])
