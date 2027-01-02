"""Check that shot decisions are traceable and the selected rules are testable."""
from plan import need, intervals, ROOT, PIN, sha, json_file
from learn import direct


def validate_direction(scene, count):
    d = scene['direction']
    book = json_file(ROOT/'lessons.json')
    for src in book['sources'].values():
        pin = PIN[src['pin']]
        need(src['commit']==pin['sha'] and src['path'].startswith(pin['delivery']+'/'), 'Stale delivery pin')
    intervals(d['shots'],count,'shots')
    intervals(d['beats'],count,'acting')
    for shot in d['shots']:
        need(shot['position']!=shot['target'] and 18 <= shot['lens'] <= 120, 'Invalid lens or aim')
    for beat in d['beats']:
        need(all(beat[k].strip() for k in ('action','gaze','read')), 'Missing acting direction')
    source = [{k:b[k] for k in ('frames','action','goals','gaze','read')} for b in d['beats']]
    views = {s['view']:{k:s[k] for k in ('position','target','lens')} for s in d['shots']}
    need(d==direct(book,source,views), 'Direction differs from lesson selection')
    intervals(scene['expressions'],count,'expression')
    need({b['misc'] for b in scene['expressions']}<=set(map(int,json_file(ROOT/'redhead-lock.json')['faces'])), 'Unknown Misc face')
    for beat in d['beats']:
        start,end = beat['frames']
        need(any(p.get('role')==beat['focus'] and start<=p['frames'][0]<p['frames'][1]<=end
                 for p in scene['probes']), 'Missing focus evidence for '+beat['focus'])


def validate_audio(plan, folder=None):
    library=json_file(ROOT/'audio-library.json')
    audio=plan.get('sound')
    need(audio and audio['background']==library['files']['background']['sha256'],'Missing shared soundtrack pin')
    names=set()
    last=-1
    for cue in audio['effects']:
        name=cue['id']
        need(name!='background' and name in library['files'] and cue['why'].strip(),'Missing effect or purpose')
        need(type(cue['frame']) is int and last<cue['frame']<plan['frames'],'Invalid effect time')
        last=cue['frame']
        names.add(name)
    need(len(names)>=5,'Plan five distinct effects per episode')
    if folder:
        for name in names|{'background'}:
            need(sha(folder/(name+'.wav'))==library['files'][name]['sha256'],'Changed audio '+name)
