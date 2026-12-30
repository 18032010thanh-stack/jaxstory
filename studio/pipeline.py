"""Jax Studio production gates. Run from the checkout root. No renderer or server."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile
import urllib.request
import os
import zipfile

from automation import owner
import performance
from templates.original import compile_plan

ROOT = Path(__file__).resolve().parents[1]
STUDIO = ROOT/'studio'
STATE = STUDIO/'production.json'
REPO = '18032010thanh-stack/jaxstory'
STEPS = ('ideas', 'prepare', 'preview', 'finish', 'archive')
RAW = 'https://raw.githubusercontent.com/'+REPO+'/'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text())


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def sha(value):
    return isinstance(value, str) and re.fullmatch('[a-f0-9]{64}', value)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def ideas(proposal, past=()):
    pair = proposal['ideas']
    check(len(pair) == 2 and proposal['recommend'] in (1, 2) and text(proposal['why']),
          'Submit exactly two ideas and a reasoned recommendation')
    sample = read(STUDIO/'automation/ideas.example.json')
    for item in pair:
        check(all(text(item[k]) for k in ('title','hook','premise','ending','difference','cost')),
              'Incomplete idea')
        check(0 < item['seconds'] <= 40 and isinstance(item['beats'], list)
              and len(item['beats']) >= 3 and all(map(text, item['beats'])), 'Check timeline')
        check(item['premise'] not in [i['premise'] for i in sample['ideas']], 'Replace the template')
    norm = lambda s: ' '.join(s.casefold().split())
    for field in ('title','premise','hook','ending'):
        check(norm(pair[0][field]) != norm(pair[1][field]), 'Repeated '+field)
    check(not {norm(i['premise']) for i in pair}.intersection(map(norm, past)),
          'Premise already used. Compare against previous episodes.')


def check_logic(proposal):
    """Check evidence and chronology for new submissions. Motive plausibility needs review."""
    example = read(STUDIO/'automation/ideas.example.json')['ideas'][0]['logic']
    def norm(s):
        return ' '.join(s.casefold().split())
    placeholders = {norm(v) for block in (example, example['actors']['Jax'])
                    for v in block.values() if text(v)}
    placeholders.update(norm(v) for v in example['bullying'].values() if text(v))
    tactics = set()
    for i, item in enumerate(proposal['ideas'], 1):
        label = f'Idea {i}'
        logic = item.get('logic')
        check(isinstance(logic, dict), label+' needs a logic review')
        actors = logic.get('actors')
        check(isinstance(actors, dict) and 'Jax' in actors, label+' needs Jax in logic.actors')
        for person in ('Mimi', 'Ziggy'):
            if re.search(r'\b'+person+r'\b', ' '.join([item['hook'], *item['beats']]), re.I):
                check(person in actors, label+' needs a motive for '+person)
        def evidence(block, keys, who):
            for key in keys:
                value = block.get(key)
                check(text(value) and norm(value) not in placeholders, f'{who} needs {key}')
        evidence(logic, ('relationship', 'cause', 'subscription', 'without_ending'), label)
        for person, row in actors.items():
            check(text(person) and isinstance(row, dict), label+' needs named actor notes')
            who = label+' / '+person
            evidence(row, ('presence', 'goal', 'cue', 'response'), who)
            seen, acts = row.get('seen'), row.get('acts')
            check(type(seen) is int and type(acts) is int and
                  1 <= seen <= acts <= len(item['beats']), who+' needs a cue before the response within the timeline')

        rival = logic.get('push_by')
        check(text(rival) and norm(rival) not in placeholders | {'jax'} and rival in actors
              and actors[rival]['acts'] == 1 and actors['Jax']['seen'] == 1,
              label+' needs push_by naming a rival acting in beat one with Jax present')

        conflict = logic.get('bullying')
        check(isinstance(conflict, dict), label+' needs deliberate bullying beyond the push')
        fields = ('target', 'intent', 'tactic', 'loss', 'exchange')
        evidence(conflict, fields, label+' / bullying')
        check(len({norm(conflict[k]) for k in fields}) == len(fields),
              label+' needs distinct bullying evidence')
        who, beat = conflict.get('escalator'), conflict.get('beat')
        check(text(who) and norm(who) != 'jax' and who in actors
              and type(beat) is int and 1 < beat <= len(item['beats'])
              and actors[who]['seen'] <= beat, label+' needs a named rival and a later escalation beat')
        action = item['beats'][beat-1]
        check(re.search(r'(?<!\w)'+re.escape(who)+r'(?!\w)', action, re.I)
              and norm(conflict['tactic']) in norm(action), label+' must show the rival and tactic in that beat')
        tactic = norm(conflict['tactic'])
        shove = re.fullmatch(r'(?:(?:\w+) )?(?:push|shove)(?:es|s|ed)?(?: (?:jax|him))?(?: again)?[.!]?', tactic)
        check(not shove and tactic not in tactics and tactic not in {norm(actors[rival]['response']), norm(item['beats'][0])},
              label+' repeats the shove or another tactic')
        tactics.add(tactic)


def check_risks(proposal):
    """Check fresh pitch notes only. Preserve sealed and already submitted pairs."""
    sample = read(STUDIO/'automation/ideas.example.json')
    fields = ('risk', 'test', 'fallback')
    placeholders = {idea[k].strip().casefold() for idea in sample['ideas'] for k in fields}
    for i, item in enumerate(proposal['ideas'], 1):
        notes = []
        for field in fields:
            value = item.get(field)
            check(text(value) and value.strip().casefold() not in placeholders,
                  f'Idea {i} needs a specific {field} before submission')
            notes.append(' '.join(value.casefold().split()))
        check(len(set(notes)) == len(notes), f'Idea {i} repeats risk, test or fallback')


def library():
    """Only catalog declarations, usage and published previews. Draft geometry stays separate."""
    base = STUDIO/'library'
    files = [*base.rglob('*.asset.json'), *base.joinpath('catalog').rglob('*'),
             *(STUDIO/'episodes').glob('*.usage.json')]
    return {p.relative_to(STUDIO).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in files if p.is_file() and '__pycache__' not in p.parts}


def validate_id(ep):
    match = re.fullmatch(r'ep(\d{2,})(?:v([1-9]\d*))?', ep)
    check(match and int(match[1]) >= 6 and match[1] == f'{int(match[1]):02d}',
          'Preserve EP01–05. Use a new ID.')


def remaining_choice(runs, source, proposal):
    original = next((r for r in runs if r['episode'] == source), None)
    check(original and len(original['events']) == 5 and original['proposal'] == proposal,
          'Use the exact two ideas from a completed episode')
    chosen = original['events'][0]
    check(chosen.get('owner_approved') is True and 'waiver' not in chosen,
          'The previous idea must have been explicitly selected')
    free = 3-chosen['choice']
    premise = proposal['ideas'][free-1]['premise']
    check(all(r['proposal']['ideas'][r['events'][0]['choice']-1]['premise'] != premise
              for r in runs), 'The other idea was already produced')
    return free


def revision_choice(runs, source, episode, proposal):
    family, _, version = episode.partition('v')
    origin, _, old = source.partition('v')
    check(family == origin and int(version or 1) > int(old or 1),
          'A revision needs a higher version of the same episode')
    original = next((r for r in runs if r['episode'] == source), None)
    check(original and len(original['events']) == 5 and original['proposal'] == proposal,
          'Use the unedited proposal from the completed source')
    choice = original['events'][0]
    check(choice.get('owner_approved') is True and 'waiver' not in choice,
          'Original decision must have owner approval')
    return choice['choice']


def begin(state, ep, proposal, from_pair=None, revision_of=None):
    validate(state)
    runs = state['runs']
    check(not runs or len(runs[-1]['events']) == 5, 'Close the current episode first')
    validate_id(ep)
    check(ep not in [r['episode'] for r in runs] and not (STUDIO/'episodes'/f'{ep}.json').exists(),
          'Episode already exists')
    past = [read(p)['premise'] for p in (STUDIO/'templates').glob('ep*.brief.json')]
    past.extend(r['proposal']['ideas'][r['events'][0]['choice']-1]['premise'] for r in runs)
    if from_pair is not None:
        choice = remaining_choice(runs, from_pair, proposal)
        # The other card stays visible for provenance and cannot be selected.
        archived = proposal['ideas'][2-choice]['premise']
        past = [p for p in past if p != archived]
    if revision_of is not None:
        check(from_pair is None, 'Cannot combine revision and second assignment')
        revision_choice(runs, revision_of, ep, proposal)
        # Only the original selected script can be commissioned again.
        past = []
    ideas(proposal, past)
    check_logic(proposal)
    if from_pair is None:
        check_risks(proposal)
    # Compare only the newly selectable card(s) with past chosen tactics.
    prior = {r['proposal']['ideas'][r['events'][0]['choice']-1].get('logic', {})
             .get('bullying', {}).get('tactic', '') for r in runs}
    offered = proposal['ideas'] if from_pair is None else [proposal['ideas'][choice-1]]
    normalize = lambda s: ' '.join(s.casefold().split())
    check(revision_of is not None or not {normalize(i['logic']['bullying']['tactic']) for i in offered}.intersection(map(normalize, prior)),
          'A previous episode used this tactic. Change the conflict.')
    runs.append(dict(episode=ep, id=secrets.token_hex(16), proposal=proposal,
                     library=digest(library()), base=subprocess.check_output(
                         ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(), events=[]))
    if from_pair is not None:
        runs[-1]['from_pair'] = from_pair
    if revision_of is not None:
        runs[-1]['revision_of'] = revision_of


def challenge(run, choice=0):
    step = len(run['events'])+1
    check(step <= 5 and (choice in (1, 2) if step == 1 else choice == 0),
          'Include a choice only for step 1')
    return f"JAX1/{run['episode']}/{step}/{choice}/{digest(run)}"


def prefix(run,index):
    prior = dict(run,events=run['events'][:index])
    if 'revisions' in prior:
        history = [r for r in prior['revisions'] if r['step'] <= index+1]
        if history:
            prior['revisions'] = history
        else:
            del prior['revisions']
    return prior


def validate(state):
    seen = set()
    for position, run in enumerate(state['runs']):
        ep = run['episode']
        validate_id(ep)
        check(ep not in seen, 'Invalid or reused ID')
        seen.add(ep)
        ideas(run['proposal'])
        events = run['events']
        if 'revision_of' in run:
            fixed = revision_choice(state['runs'][:position], run['revision_of'], ep, run['proposal'])
            check('from_pair' not in run and (not events or events[0]['choice'] == fixed),
                  'A revision must keep the selected screenplay')
        if 'pov_treatment' in run:
            check('revision_of' in run and text(run['pov_treatment']), 'POV recuts need their approved source and treatment')
        if 'from_pair' in run:
            free = remaining_choice(state['runs'][:position], run['from_pair'], run['proposal'])
            check(not events or events[0]['choice'] == free, 'Cannot repeat the archived choice')
        check(len(events) <= 5 and (len(events) == 5 or run is state['runs'][-1]),
              'Only the last run can be open')
        for index, event in enumerate(events):
            check(event['seal'] == digest({k:v for k,v in event.items() if k != 'seal'}),
                  'Edited evidence. Reopen the affected step.')
            before = prefix(run,index)
            check(event['step'] == STEPS[index] and event['previous'] == digest(before),
                  'Out of order or edited history')
            if 'waiver' in event:
                owner.verify(challenge(before, event.get('choice', 0)), event['waiver'])
            if index == 0:
                check(type(event['choice']) is int and event['choice'] in (1,2) and ('waiver' in event or
                      (event['owner_approved'] is True and text(event['reference']))),
                      'Explicit owner choice required')
            if index == 1:
                check(sha(event['plan']) and event['critical'], 'Missing shot plan')
                if 'waiver' not in event:
                    check(text(event['staging']) and text(event['reuse']), 'Missing layout or asset check')
            if index == 2:
                check(sha(event['picture']), 'Missing preview scope')
                if 'waiver' not in event:
                    check(event['runs'] and all(str(i).isdigit() for i in event['runs'])
                          and text(event['notes']) and set(events[1]['critical']) <= set(event['shots']),
                          'Incomplete preview evidence')
            if index == 3:
                check(sha(event['master']) and sha(event['audio']) and sha(event['source'])
                      and str(event['run']).isdigit(), 'Missing technical report')
                if 'waiver' not in event:
                    check(event['watched'] is True and event['listened'] is True and text(event['notes']),
                          'Watch the picture and listen to the complete mix')
            if index == 4 and 'waiver' not in event:
                check(event['url'].startswith(RAW) and sha(event['usage']) and text(event['notes']),
                      'Incomplete archive')
                check(digest(read(STUDIO/'episodes'/f'{ep}.usage.json')) == event['usage'],
                      'Archived usage changed')


def active(state):
    validate(state)
    check(state['runs'] and len(state['runs'][-1]['events']) < 5, 'No active production.')
    return state['runs'][-1]


def record(state, step, data, waiver=None):
    run = active(state)
    events = run['events']
    check(STEPS[len(events)] == step, 'Next step is '+STEPS[len(events)])
    if waiver:
        owner.verify(challenge(run, data.get('choice', 0)), waiver)
        data['waiver'] = waiver
    if step == 'finish' and not waiver and data.get('watched') and data.get('listened'):
        from prevention import performance_notes
        performance_notes(data.get('notes'), 'pov_treatment' in run)
    if step != 'archive':
        check(run['library'] == digest(library()), 'Only register assets after final review')
    event = dict(data, step=step, previous=digest(run))
    events.append(dict(event, seal=digest(event)))
    try:
        validate(state)
    except Exception:
        events.pop()
        raise


def plan(run):
    ep = run['episode']
    brief = read(STUDIO/'templates'/f'{ep}.brief.json')
    draft = compile_plan(brief)
    spec = read(STUDIO/'episodes'/f'{ep}.scenes.json')
    chosen = run['proposal']['ideas'][run['events'][0]['choice']-1]
    if len(run['events']) >= 2:
        from prevention import critical
        critical(brief, run['events'][1]['critical'])
        if run.get('performance'):
            performance.plan(brief, run['events'][1]['critical'])
    else:
        from prevention import interaction
        interaction(brief)
    pov = 'pov_treatment' in run
    check(pov == (brief.get('format')=='school_pov'), 'Format differs from the recorded instruction')
    check(brief['premise'] == run.get('pov_treatment', chosen['premise']) and brief['episode'] == ep == spec['episode'],
          'Brief must match the approved premise and episode')
    if pov:
        check(all('overlay' not in s for s in spec['scenes'].values()), 'No prompt in a POV recut')
    check(brief.get('click_frames', 29) == 29, 'Keep the rapid mouse action')
    check(all((STUDIO/'episodes'/f'{ep}{suffix}').is_file() for suffix in ('.py','_clock.py','.json'))
          and (STUDIO/(spec['renderer']+'.py')).is_file(), 'Missing episode files or renderer')
    check(read(STUDIO/'episodes'/f'{ep}.json')['frame_count'] == draft['clock']['END'],
          'Episode length differs from brief')
    check(list(spec['scenes']) == list(draft['spec']['scenes']) and
          spec['contacts'] == draft['spec']['contacts'] and spec['sets'] == brief['sets'],
          'Brief and scene plan differ')
    for key, shot in draft['spec']['scenes'].items():
        check(all(spec['scenes'][key].get(k) == v for k,v in shot.items()), 'Mismatch in '+key)
    for k in ('renderer','mix','checker','routes','cast_profile'):
        check(spec.get(k) == draft['spec'][k], 'Recompile current brief for '+k)
    return draft, spec


def visual(spec):
    from scene_build import plan_for
    # Existing picture keys isolate shots and ignore changes to audio and title overlays.
    return {job['name']: digest([Path(job['plate']).name, job['frames'],
            [x for x in spec['contacts'] if job['frames'][0] <= x < job['frames'][1]]])
            for job in plan_for(spec)}


def fingerprint():
    files = subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard',
                                     '-z','studio','jax_donut','.github/workflows'], cwd=ROOT)
    hashes = {}
    for file in files.decode().split('\0'):
        if not file or file in ('studio/build.json','studio/production.json') or file.endswith('.md'):
            continue
        if file.startswith(('studio/history/','studio/library/catalog/')) or file.endswith(('.usage.json','.asset.json')):
            continue
        p = ROOT/file
        check(not p.is_symlink(), 'Do not link production inputs outside the checkout')
        hashes[file] = hashlib.sha256(p.read_bytes()).hexdigest()
    return digest(hashes)


def authorize(request, state=None):
    """Called before CI setup and again by the renderer. No release capability."""
    check(__debug__, 'Run with assertions enabled')
    run = active(read(STATE) if state is None else state)
    events = run['events']
    preview = request['mode'] == 'preview'
    check(request['release'] is False and request['spec'] == run['episode'], 'Wrong episode or release')
    check(len(events) == (2 if preview else 3), 'Build locked at '+STEPS[len(events)])
    check(run['library'] == digest(library()), 'Library changed before final review')
    draft, spec = plan(run)
    check(events[1]['plan'] == digest(draft), 'Plan changed. Return to preparation.')
    picture = visual(spec)
    if not preview:
        check(events[2]['picture'] == digest(picture), 'Picture changed. Review affected shots again.')
        check(all((STUDIO/(spec[key]+'.py')).is_file() for key in ('mix','checker','routes')),
              'Missing episode mix, technical check or contacts check')
    return dict(episode=run['episode'], gate=digest(prefix(run,1) if preview else run),
                picture=picture, source=fingerprint(),
                shots=request['shots'] or list(picture), mode=request['mode'])


def artifact(run_id, folder):
    """Download the verified Actions artifact, never an arbitrary local receipt."""
    check(str(run_id).isdigit(), 'Use an Actions run ID')
    info = json.loads(subprocess.check_output(['gh','api',f'repos/{REPO}/actions/runs/{run_id}']))
    check(info['conclusion'] == 'success' and info['head_branch'] == 'render/studio'
          and info['path'] == '.github/workflows/scenes.yml', 'Unexpected build')
    cache = os.getenv('JAX_ARTIFACT_DIR')
    local = Path(cache)/f'{run_id}.zip' if cache else None
    if local and local.is_file():
        # Accept a connector download only after the same run and GitHub digest are verified.
        listing = json.loads(subprocess.check_output(['gh','api',f'repos/{REPO}/actions/runs/{run_id}/artifacts']))
        matches = [a for a in listing['artifacts'] if a['name']=='verified-build' and not a['expired']]
        check(len(matches)==1 and matches[0]['digest']=='sha256:'+hashlib.sha256(local.read_bytes()).hexdigest(),
              'Artifact digest differs from GitHub')
        with zipfile.ZipFile(local) as z:
            check(all(Path(n).name == n for n in z.namelist()), 'Invalid artifact path')
            z.extractall(folder)
    else:
        subprocess.run(['gh','run','download',str(run_id),'-R',REPO,'-n','verified-build','-D',folder],check=True)
    summary = read(folder/'timing.json')
    check(summary['run_id'] == str(run_id) and summary['commit'] == info['head_sha'],
          'Artifact identity mismatch')
    return summary


def preview(run, ids, notes, waived=False):
    from prevention import verify_taps
    draft, spec = plan(run)
    prep = run['events'][1]
    if not waived:
        missing = set(draft['story']['prevention']) - set(re.findall(r'\bBUG_\d+\b', notes or ''))
        check(not missing, 'Record preview observations for '+', '.join(sorted(missing)))
    check(prep['plan'] == digest(draft), 'Return to preparation')
    picture = visual(spec)
    checked = set()
    samples = {}
    required = set()
    for number in ids:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            summary = artifact(number, folder)
            check(summary['mode'] == 'preview' and summary['episode'] == run['episode']
                  and summary['gate'] == digest(prefix(run,1)) and (folder/'review-1.jpg').stat().st_size,
                  'Preview belongs to another plan or cut')
            for name in summary['shots']:
                if summary['picture'][name] != picture[name]:
                    continue
                a,b = spec['scenes'][name]['frames']
                frames = {a,(a+b)//2,b-1} | {f for f in spec['contacts'] if a <= f < b}
                check(frames <= set(summary['review_frames']), 'Missing contact frames for '+name)
                verify_taps(draft, name, summary.get('phone_taps', {}))
                checked.add(name)
                if run.get('performance'):
                    for f in frames:
                        samples[str(f)] = summary.get('performance',{}).get(str(f))
                    required.update(frames)
    missing = set(prep['critical'])-checked
    check(waived or not missing, 'Preview missing or stale for '+', '.join(sorted(missing)))
    result = dict(picture=digest(picture), runs=ids, shots=sorted(checked), notes=notes)
    if run.get('performance') and not waived:
        performance.findings(notes)
        result['acting'] = performance.verify(draft['story']['performance'],spec,samples,required)
    return result


def sound(report, ep, *, pov=False):
    check(report['music_start_frame'] == 0 and report['music_speed'] == .82
          and report['original_pitch'] is False, 'Music settings differ')
    cues = report['cues']
    clicks = [c for c in cues if c['clip'] == 'click_run']
    if pov:
        check(not clicks and cues, 'School POV requires original action cues without mouse audio')
    else:
        check(len(clicks) == 1 and clicks[0]['speed'] == 1.5, 'Verify the single fast mouse take')
    effects = [c for c in cues if c['track'] == 'effects' and c['clip'] != 'click_run']
    check(all(c.get('source_episode') == ep for c in effects),
          'Identify fresh action effects with source_episode. Check actual provenance before listening.')
    check(all(c['track'] in ('reactions','effects') for c in cues), 'Unknown sound bus')
    check(not any(c['clip'] in ('reveal','bell_9') and c['track']=='reactions' for c in cues),
          'Effects cannot be relabeled as reactions')
    return digest([(c['frame'], c['clip'], c['track']) for c in cues])


def finish(state, number, notes, watched, listened):
    import postflight
    run = active(state)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        report = artifact(number, folder)
        check(report['gate'] == digest(run) and report['source'] == fingerprint()
              and report['mode'] != 'preview', 'Different master or stale inputs')
        results = postflight.validate(folder, run['episode'])
        cues = sound(read(folder/'audio.json'), run['episode'], pov='pov_treatment' in run)
        audit = {}
        if run.get('performance'):
            draft,spec = plan(run)
            if watched and listened:
                performance.findings(notes)
            audit['acting'] = performance.verify(draft['story']['performance'],spec,
                 read(folder/'frames.json')['performance'],range(draft['clock']['END']))
        check(sha(report['audio_sha256']), 'Missing final mix digest')
        for old in state['runs'][:-1]:
            previous = old['events'][3]
            check(previous['audio'] != report['audio_sha256'] and previous['cues'] != cues,
                  'Reused mix or cue timeline')
        for p in (STUDIO/'history').glob('ep*/timing.json'):
            check(read(p).get('audio_sha256') != report['audio_sha256'], 'Archived mix reused')
        return dict(run=number, notes=notes, watched=watched, listened=listened, cues=cues,
                    source=report['source'], master=results['sha256'], audio=report['audio_sha256'], **audit)


def archive(run, url, notes):
    import catalog
    ep = run['episode']
    final = run['events'][3]
    check(re.fullmatch(re.escape(RAW)+r'[a-f0-9]{40}/[A-Za-z0-9._/-]+\.mp4', url)
          and '..' not in url, 'Provide a pinned direct GitHub MP4 URL')
    draft, _ = plan(run)
    check(fingerprint() == final['source'], 'Master inputs changed after review')
    usage = read(STUDIO/'episodes'/f'{ep}.usage.json')
    check(usage == draft['usage'], 'Verify shot use against the finished episode')
    catalog.validate()
    used = {item for assets in usage.values() for item in assets}
    used_ids = {catalog.lookup(item)[1]['id'] for item in used}
    current = library()
    check(re.fullmatch('[a-f0-9]{40}', run['base']), 'Invalid library baseline')
    old = set(subprocess.check_output(['git','ls-tree','--name-only','-r',
                                      run['base']+':studio'],cwd=ROOT,text=True).splitlines())
    check(digest({k:v for k,v in current.items() if k in old}) == run['library'],
          'Existing library declarations changed during production')
    for name in set(current)-set(old):
        if name == f'episodes/{ep}.usage.json':
            continue
        check(name.startswith('library/'), 'Cannot register another episode')
        if name.endswith('.asset.json'):
            asset = name.split('/')[-1][:-11]
        elif name.endswith('.json'):
            asset = Path(name).stem
        else:
            check(any(r['id'] in used_ids and r.get('preview') == 'studio/'+name
                      for _,r in catalog.entries()), 'Unused preview '+name)
            continue
        check(catalog.lookup(asset)[1]['id'] in used_ids, 'Unused registration '+asset)
    if run.get('performance'):
        performance.findings(notes)
        require_review = run['events'][3]
        if 'waiver' not in require_review:
            check(require_review.get('acting',{}).get('samples')==draft['clock']['END'],
                  'Missing full performance report')
    hasher = hashlib.sha256()
    with urllib.request.urlopen(url, timeout=45) as remote:
        for block in iter(lambda: remote.read(1024*1024), b''):
            hasher.update(block)
    check(hasher.hexdigest() == final['master'], 'Download differs from reviewed file')
    return dict(url=url, notes=notes, usage=digest(usage), assets=len(used_ids))


def save(state, previous):
    validate(state)
    # Do not let two concurrent writers both replace the current gate.
    lock = STATE.with_suffix('.lock')
    with lock.open('x') as f:
        try:
            check(read(STATE) == previous, 'Production changed. Reload status.')
            json.dump(state, f, indent=2)
            f.write('\n')
            f.flush()
            lock.replace(STATE)
        finally:
            lock.unlink(missing_ok=True)


def status(state):
    validate(state)
    runs = state['runs']
    if not runs or len(runs[-1]['events']) == 5:
        print('IDLE | Render locked | No active production')
        print(read(STUDIO/'series.json').get('next_action', 'Awaiting a commission'))
        return
    run = runs[-1]
    print(run['episode'], '|', run['id'])
    events = run['events']
    for i, name in enumerate(STEPS):
        flag = 'NEXT' if i == len(events) else 'LOCKED'
        if i < len(events):
            flag = 'WAIVED' if 'waiver' in events[i] else 'DONE'
        print(f'{i+1}. {name:10} {flag}')
    if events:
        print('Selected:',run['proposal']['ideas'][events[0]['choice']-1]['title'])


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest='action', required=True)
    cmds.add_parser('status')
    new = cmds.add_parser('propose')
    new.add_argument('episode')
    new.add_argument('proposal', type=Path)
    new.add_argument('--from-pair',help='Archived pair explicitly commissioned for its other idea')
    new.add_argument('--revision-of',help='Explicit commission to redirect the exact selected script')
    new.add_argument('--pov-treatment',help='Explicit owner direction for a school POV recut of an existing selection')
    new.add_argument('--replace',action='store_true',help='Replace an unapproved pair on request')
    request = cmds.add_parser('challenge')
    request.add_argument('--choice', type=int, default=0)
    back = cmds.add_parser('reopen')
    back.add_argument('step',type=int,choices=[2,3,4])
    back.add_argument('--reason',required=True)
    for name in STEPS:
        cmd = cmds.add_parser(name)
        cmd.add_argument('--waiver', help='Owner signature only. Never enter a private key.')
        if name == 'ideas':
            cmd.add_argument('choice', type=int, choices=[1,2])
            cmd.add_argument('--owner-approved', action='store_true')
            cmd.add_argument('--reference', help='Non-sensitive decision reference')
        elif name == 'prepare':
            cmd.add_argument('--critical', nargs='+', required=True)
            cmd.add_argument('--staging')
            cmd.add_argument('--reuse')
        else:
            cmd.add_argument('--notes')
            if name == 'preview':
                cmd.add_argument('--runs', nargs='+', type=int, default=[])
            elif name == 'finish':
                cmd.add_argument('--run', type=int, required=True)
                cmd.add_argument('--watched', action='store_true')
                cmd.add_argument('--listened', action='store_true')
            else:
                cmd.add_argument('--url')
    args = parser.parse_args()
    check(Path.cwd() == ROOT and __debug__, 'Use Python without -O from the checkout root')
    before = read(STATE)
    state = json.loads(json.dumps(before))
    name = args.action
    if name == 'status':
        return status(state)
    if name == 'propose':
        if args.replace:
            pending = active(state)
            check(not pending['events'] and pending['episode'] == args.episode,'Only replace the pending pair')
            state['runs'].pop()
        begin(state, args.episode, read(args.proposal), args.from_pair, args.revision_of)
        state['runs'][-1]['performance'] = 1
        if args.pov_treatment is not None:
            check(args.revision_of and text(args.pov_treatment), 'Supply the original cut and updated treatment')
            state['runs'][-1]['pov_treatment'] = args.pov_treatment
    else:
        run = active(state)
        events = run['events']
        if name == 'challenge':
            return print(challenge(run,args.choice))
        if name == 'reopen':
            check(text(args.reason) and args.step <= len(events), 'Only return to a completed step')
            run['revisions'] = [r for r in run.get('revisions', []) if r['step'] <= args.step]
            run['revisions'].append(dict(step=args.step, reason=args.reason,
                                                        old=digest(events[args.step-1:])))
            del events[args.step-1:]
        else:
            check(name == STEPS[len(events)], 'Next step is '+STEPS[len(events)])
            if args.waiver:
                owner.verify(challenge(run,getattr(args,'choice',0)),args.waiver)
            if name == 'ideas':
                data = dict(choice=args.choice, owner_approved=args.owner_approved,
                            reference=args.reference)
            elif name == 'prepare':
                draft,spec = plan(run)
                check(set(args.critical) <= set(spec['scenes']) and
                      next(iter(spec['scenes'])) in args.critical, 'Include the opening shot')
                from prevention import critical
                critical(draft['story'], args.critical)
                if run.get('performance'):
                    performance.plan(draft['story'], args.critical)
                visual(spec)
                data = dict(plan=digest(draft), critical=args.critical,
                            staging=args.staging, reuse=args.reuse)
            elif name == 'preview':
                data = preview(run, args.runs, args.notes, bool(args.waiver))
            elif name == 'finish':
                data = finish(state, args.run, args.notes, args.watched, args.listened)
            elif args.waiver:
                data = {}
            else:
                data = archive(run, args.url or '', args.notes)
            record(state, name, data, args.waiver)
    save(state, before)
    status(state)


if __name__ == '__main__':
    try:
        cli()
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError, AssertionError) as e:
        sys.exit('LOCKED: '+str(e))
