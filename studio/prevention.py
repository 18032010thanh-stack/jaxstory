"""Production preflight and phone contact evidence. No renderer dependencies."""
import math
import re
from issues import entries


def review(brief):
    """Resolve declared risks against the studio register and the actual shot list."""
    shots = brief['shots']
    names = {s['name'] for s in shots}
    required = {'BUG_040': {shots[0]['name']}, 'BUG_048': names - {shots[0]['name']}}
    live = set()
    taps = set()
    for s in shots:
        name = s['name']
        role = s.get('live_view')
        if 'live_lunch' in s.get('assets', []) or 'live_view' in s:
            if role not in ('host', 'viewer'):
                raise ValueError(name+' needs live_view host or viewer')
            live.add(name)
        offsets = s.get('phone_taps', [])
        if not isinstance(offsets, list) or any(type(f) is not int or f not in s.get('contacts', [])
                                                for f in offsets):
            raise ValueError(name+' phone_taps must be local contact frames')
        if offsets:
            taps.add(name)
    if live:
        required['BUG_044'] = live
    if taps:
        required['BUG_046'] = taps

    notes = brief.get('prevention')
    if not isinstance(notes, dict) or not required.keys() <= notes.keys():
        raise ValueError('Missing prevention notes for '+', '.join(sorted(required)))
    register = {r['id']: r for _, r in entries()}
    result = {}
    for code, note in notes.items():
        if code not in register or not isinstance(note, dict):
            raise ValueError('Unknown incident or invalid note for '+code)
        shot, test = note.get('shot'), note.get('test')
        if not isinstance(shot, str) or shot not in required.get(code, names):
            raise ValueError(code+' needs a relevant shot')
        if not isinstance(test, str) or not test.strip():
            raise ValueError(code+' needs a concrete retest')
        result[code] = shot, test.strip()
    return result


def interaction(brief):
    """Map physical and acting samples to existing preview contacts, without extra builds."""
    shots = brief['shots']
    from catalog import lookup
    for old in ('mimi', 'ziggy'):
        _, record = lookup(old)
        if any({old, record['id'], *record.get('aliases', [])}.intersection(s.get('assets', [])) for s in shots):
            raise ValueError('Historical appearance. Use '+record['replacement']+' for new cuts')
    first = shots[0]['name']
    points = brief.get('interaction')
    if not isinstance(points, dict):
        raise ValueError('Missing interaction samples for impact, escalation and response')
    frames, names = {}, {}
    start = 0
    for shot in shots:
        for offset in shot.get('contacts', []):
            frames[shot['name'], offset] = start + offset
        start += shot['duration_frames']
    times = {}
    pov = brief.get('format') == 'school_pov'
    keys = ('cue', 'reply', 'adjustment')
    for key in (('setup', *keys, 'payoff') if pov else ('imbalance', 'landing', 'settle', 'sabotage', *keys)):
        point = points.get(key)
        if not (isinstance(point, list) and len(point) == 2 and isinstance(point[0], str)
                and type(point[1]) is int and tuple(point) in frames):
            raise ValueError(key+' needs a shot name and declared local contact frame')
        names[key], times[key] = point[0], frames[tuple(point)]
    if pov:
        order = [times[k] for k in ('setup', *keys, 'payoff')]
        if order[0] != 0 or any(a >= b for a,b in zip(order, order[1:])):
            raise ValueError('POV needs setup, cue, reply, adjustment and payoff in order')
        for code,key in [('BUG_050','reply'), ('BUG_048','payoff')]:
            if brief['prevention'].get(code,{}).get('shot') != names[key]:
                raise ValueError(code+' must cover '+key)
        return set(names.values())
    if not (names['landing'] == first and 0 < times['imbalance'] < times['landing'] < times['settle']):
        raise ValueError('Keep contact, imbalance and landing in one shot, then show weight settling')
    if times['sabotage'] <= 0 or not times['cue'] < times['reply'] < times['adjustment']:
        raise ValueError('Show deliberate sabotage after contact and an ordered two-way exchange')
    for code, key in [('BUG_049', 'sabotage'), ('BUG_050', 'reply')]:
        if brief.get('prevention', {}).get(code, {}).get('shot') != names[key]:
            raise ValueError(code+' must cover the '+key+' shot')
    return set(names.values())


def performance_notes(notes, pov=False):
    """Require separate human findings at normal speed. Text cannot judge acting."""
    findings = set()
    for code in (('BUG_048','BUG_050') if pov else ('BUG_049', 'BUG_050')):
        match = re.search(r'\b'+code+r'\b(.*?)(?=\bBUG_\d+\b|$)', notes or '', re.S)
        finding = ' '.join(re.findall(r'\w+', match[1].casefold())) if match else ''
        if not finding or finding in findings:
            raise ValueError('Record separate normal-speed findings for '+code)
        findings.add(finding)


def critical(brief, selected):
    needed = {shot for shot, _ in review(brief).values()} | interaction(brief)
    roles = {}
    for s in brief['shots']:
        if s.get('phone_taps'):
            needed.add(s['name'])
        if s.get('live_view'):
            roles.setdefault(s['live_view'], set()).add(s['name'])
    missing = needed - set(selected)
    if missing:
        raise ValueError('Add to --critical for incident review: '+', '.join(sorted(missing)))
    for role, names in roles.items():
        if names.isdisjoint(selected):
            raise ValueError('Include a critical LIVE '+role+' shot')


def tap_frames(brief):
    frames = {}
    start = 0
    for s in brief['shots']:
        for offset in s.get('phone_taps', []):
            frames[start+offset] = s['name']
        start += s['duration_frames']
    return frames


def measure_tap(sample):
    """Projected phone UV, plus signed fingertip gap measured in screen widths."""
    if not isinstance(sample, dict):
        raise ValueError('Missing tap measurement')
    box, tip = sample.get('bounds'), sample.get('tip')
    for values, n in ((box, 4), (tip, 3)):
        if not isinstance(values, (list, tuple)) or len(values) != n or not all(
                type(v) in (int, float) and math.isfinite(v) for v in values):
            raise ValueError('Use finite phone bounds and fingertip coordinates')
    left, top, right, bottom = box
    x, y, gap = tip
    if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1 and
            left <= x <= right and top <= y <= bottom and abs(gap) <= .01):
        raise ValueError('Fingertip missed the visible phone control or contact plane')
    return dict(bounds=list(box), tip=list(tip))


def verify_taps(draft, name, measurements):
    for frame, shot in tap_frames(draft['story']).items():
        if shot == name:
            measure_tap(measurements.get(str(frame)))
