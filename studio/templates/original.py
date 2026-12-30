"""Compile an original story plan, without loading source shots or changing the active request."""
import argparse
import json
import re
from pathlib import Path

def compile_plan(brief, *, archived=False):
    episode=brief['episode']
    match=re.fullmatch(r'ep([0-9]{2,})(?:v[1-9][0-9]*)?',episode)
    if not match or int(match[1])<5:
        raise ValueError('Use an original episode ID from ep05 onward')
    if not isinstance(brief['sets'],dict) or not brief['sets']:
        raise ValueError('Declare sets before staging action')
    for key,files in brief['sets'].items():
        if not re.fullmatch('[a-z][a-z0-9_]*',key) or key=='overlay' or not isinstance(files,list):
            raise ValueError('Invalid set declaration')
    if not brief['premise'].strip():raise ValueError('Missing original premise')
    goal=brief.get('goal')
    if goal is not None and (type(goal) is not int or goal<=0):
        raise ValueError('Invalid subscriber goal')
    # Old briefs are read as history. A newly compiled production gets the approved AI1 cast.
    beats=brief['shots']
    if not beats or beats[0].get('beat') not in ('hook','bullying'):
        raise ValueError('Missing opening beat')
    pov=brief.get('format')=='school_pov'
    if pov:
        if goal is not None or 'click_frames' in brief or beats[0]['beat']!='hook' or 0 not in beats[0]['contacts']:
            raise ValueError('Open the POV on the situation without a channel goal')
        if any(s['beat'] in ('loading','reveal','bullying') or s.get('phone_taps') or
               any('subscribe' in a or 'counter' in a for a in s['assets']) for s in beats):
            raise ValueError('Unexpected subscriber or bullying beat in the school recut')
    if not archived and not pov and (beats[0]['beat'] != 'bullying' or 0 not in beats[0].get('contacts', [])):
        raise ValueError('Open with physical bullying and declare shoulder or body contact at frame zero')
    cuts=[0]
    scenes={}
    cues=[]
    contacts=[]
    uses={}
    for shot in beats:
        name=shot['name']
        if not re.fullmatch('[a-z][a-z0-9_]*',name) or name in scenes:raise ValueError(name)
        if shot['set'] not in brief['sets']:raise ValueError('Unknown set for '+name)
        start=cuts[-1]
        length=shot['duration_frames']
        if type(length) is not int or length<=0:raise ValueError('Invalid duration for '+name)
        stop=start+length
        if stop>1200:raise ValueError('Story exceeds 40 seconds')
        if not all(shot[k].strip() for k in ('action','camera','sound')):
            raise ValueError('Write action, camera and sound for '+name)
        rel=shot.get('contacts',[])
        if any(type(f) is not int or not 0<=f<length for f in rel):raise ValueError('Contact outside '+name)
        contacts.extend(start+f for f in rel)
        scenes[name]=dict(frames=[start,stop],set=shot['set'])
        cuts.append(stop)
        cues.append(dict(name=name,frames=[start,stop],sound=shot['sound']))
        assets=shot.get('assets',[])
        if not isinstance(assets,list) or not all(isinstance(a,str) and a.strip() for a in assets) or len(set(assets))!=len(assets):
            raise ValueError('Provide unique asset names or IDs for '+name)
        uses[name]=assets
    if not archived:
        from prevention import review
        review(brief)
    clock=dict(CUTS=cuts,END=cuts[-1])
    beats_by_name=[s['beat'] for s in beats]
    if not pov:
        if beats_by_name.count('loading')!=1 or beats_by_name.count('reveal')!=1:
            raise ValueError('Include one loading and one reveal')
        i=beats_by_name.index('loading')
        load,reveal=cuts[i:i+2]
        window=brief.get('click_frames',29)
        if type(window) is not int or window not in (29,43):raise ValueError('Unsupported click window')
        if beats_by_name.index('reveal')!=i+1 or reveal-load<=window:
            raise ValueError('Loading must reach 99% before the click run, then cut to reveal')
        scenes[beats[i]['name']]['overlay']={'subscribe':True}
        clock.update(LOAD=load,CLICK=reveal-window,REVEAL=reveal)
    suffix=episode[2:]
    spec=dict(episode=episode,renderer='render'+suffix,mix='mix'+suffix,checker='check_'+episode,
              routes='check_routes'+suffix,contacts=sorted(set(contacts)),sets=brief['sets'],scenes=scenes)
    if not archived:
        spec['cast_profile']='jax20_ai1'
    return dict(status='draft',story=brief,spec=spec,cues=cues,usage=uses,
                clock=clock)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('brief',type=Path)
    cli.add_argument('--out',type=Path,required=True)
    args=cli.parse_args()
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    result=compile_plan(json.loads(args.brief.read_text()))
    args.out.mkdir(exist_ok=False,parents=True)
    episode=result['spec']['episode']
    meta=dict(status='draft',fps=30,frame_count=result['clock']['END'])
    for name,value in (('plan',result),(episode,meta),(episode+'.scenes',result['spec']),(episode+'.usage',result['usage'])):
        (args.out/(name+'.json')).write_text(json.dumps(value,indent=2)+'\n')
    (args.out/(episode+'_clock.py')).write_text(''.join(f'{k}={v!r}\n' for k,v in result['clock'].items()))
    print('Draft only.',result['clock'])
