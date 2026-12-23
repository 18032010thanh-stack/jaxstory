"""Compose timing and reusable scene calls without copying the episode source."""
import sys, json, argparse
from pathlib import Path
from importlib import import_module
from uuid import uuid5,NAMESPACE_URL
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import catalog, registry

SPEC=catalog.ROOT/'studio/episodes/ep03v2.scenes.json'
LIB=Path(__file__).parent/'scenes.json'
def read(p):return json.loads(p.read_text())
def save(p,data):p.write_text(json.dumps(data,indent=2)+'\n')
def register():
    spec=read(SPEC)
    index={}
    for name,s in spec['scenes'].items():
        first,stop=s['frames']
        assets=['gala_stage','press_camera','ruby_creator_award'] if s['set']=='press' else ['jax_house']
        if first<87:assets+=['jax','party_popper','rising_subscriber_count']
        if 87<=first<196 or 404<=first<611:assets+=['mimi','ziggy']
        if 245<=first<1080:assets+=['ace','theo']
        if 310<=first<404 or 429<=first<611:assets+=['garden_path','ruby_creator_award']
        if first in (510,543,578):assets+=['decline_and_push','drop_both_phones']
        if first in (708,738):assets+=['tap_channel']
        if first==797:assets+=['tap_creator_share']
        if first==848:assets+=['subscribe_prompt','continuous_mouse_clicks','dual_display_reveal']
        if first>=928:assets+=['rising_counter']
        if first==1013:assets+=['bow']
        if first==1080:assets+=['fire_party_popper','confetti']
        index[name]=dict(id=str(uuid5(NAMESPACE_URL,'jaxstory/ep03v2/'+name)),spec=SPEC.name,
                         source=name,assets=[catalog.lookup(key)[1]['id'] for key in assets])
        file=catalog.CAT/'scenes'/('scene_'+name+'.json')
        catalog.store(file,dict(id=index[name]['id'],source='studio/episodes/ep03v2.py',entry='frame',
            episode='EP03',version=2,frames=[first,(first+stop)//2,stop-1],
            notes=f"{name.replace('_',' ').capitalize()} · {stop-first} frames. Reuse with templates/story.py."))
    save(LIB,index)

def recipes():
    index=read(LIB)
    index.update(registry.shot_recipes())
    return index

def compile_story(names):
    index=recipes()
    assets={k:p.stem for p,a in catalog.entries() for k in [a['id'],p.stem,*a.get('aliases',[])]}
    result=[]
    start=0
    for name in names:
        entry=index[name]
        spec=read(SPEC.with_name(entry['spec']))
        scene=spec['scenes'][entry['source']]
        a,b=scene['frames']
        result.append(dict(template=name,id=entry['id'],frames=[start,start+b-a],
            source_frame=a,source_episode=spec['episode'],assets=[assets[uid] for uid in entry['assets']],
            parameters={k:v for k,v in scene.items() if k not in ('set','frames')}))
        start+=b-a
    return dict(fps=30,frame_count=start,shots=result)

def sample(shot,frame):
    """Return the original 3D picture and effects at a new global timeline position."""
    a,b=shot['frames']
    if not a<=frame<b:raise IndexError(frame)
    entry=recipes()[shot['template']]
    if shot['id']!=entry['id']:raise ValueError('Template identity mismatch')
    from episodes.framing import framed
    spec=read(SPEC.with_name(entry['spec']))
    renderer=import_module(spec['renderer'])
    f=shot['source_frame']+frame-a
    params=dict(shot['parameters'])
    layer=params.pop('overlay',{})
    original=renderer.title
    try:
        if 'heading' in layer:renderer.title=renderer.heading(layer['heading'])
        with framed(spec['episode'],params) as options:
            return renderer.finish(renderer.frame(f,**options),f)
    finally:renderer.title=original

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('names',nargs='*')
    cli.add_argument('--register',action='store_true')
    cli.add_argument('--out',type=Path)
    args=cli.parse_args()
    if args.register:register()
    result=compile_story(args.names or list(read(LIB)))
    if args.out:save(args.out,result)
    else:print(json.dumps(result,indent=2))
