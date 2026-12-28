"""Frame-accurate shot list. Word ids disambiguate repeated Vietnamese words."""
import math
import re
from bisect import bisect_right
from cast_profile import CAST
from . import FACES, FPS

SETS = ('street', 'board_wall', 'canteen', 'corridor', 'windows')
ACTIONS = ('idle', 'look', 'turn', 'walk', 'run', 'reach', 'react', 'hold')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(rows, length, size, label):
    prev = -1
    for row in rows:
        require(len(row) == size and type(row[0]) is int and prev < row[0] < length, label)
        prev = row[0]
    require(rows and rows[0][0] == 0, label)


def validate(plan):
    require(plan['fps'] == FPS and type(plan['frames']) is int and plan['frames'] > 0, 'duration')
    words = plan['words']
    require(all(type(v) is int and 0 <= v < plan['frames'] for v in words.values()), 'word frames')
    cursor = 0
    scenes = {}
    cast = set()
    for shot in plan['shots']:
        start, end = shot['start'], shot['end']
        require(type(start) is int and type(end) is int and start == cursor < end, 'gap or overlap')
        require(words[shot['cut_on_word']] == start, 'cut_on_word')
        cursor = end
        lines = scenes.setdefault(shot['scene'], [])
        for line in shot['lines']:
            require(line.strip() and len(re.split(r'[.!?…]+\s+', line.strip())) == 1, 'one sentence per line')
            lines.append(line)
        require(len(lines) <= 2, 'more than two sentences in scene')
        require(shot['set'] in SETS, 'set')
        camera = shot['camera']
        keys(camera, end-start, 9, 'camera key')
        for row in camera:
            require(all(map(math.isfinite, row)) and row[4] > 0 and row[8] > 0
                    and abs(row[6]) < 90, 'camera projection')
        if 'rescue_at' in shot:
            offset = shot['rescue_at']
            require(type(offset) is int and 0 <= offset <= 300-(end-start), 'rescue outside take')
            require('cast' not in shot, 'rescue owns both actors')
            cast.update(('jax', 'dad'))
            continue
        require(shot['cast'], 'empty shot')
        for name, actor in shot['cast'].items():
            require(name in CAST, 'unknown actor')
            cast.add(name)
            require(len(actor['at']) == 3 and all(map(math.isfinite, actor['at'])), 'x,z,yaw')
            cues = actor['cues']
            keys(cues, end-start, 4, 'actor cue')
            for _, action, face, value in cues:
                require(action in ACTIONS and face in FACES and math.isfinite(value), 'action or face')
                if action in ('walk','run'):
                    require(value > 0, 'positive distance')
                if action == 'turn':
                    require(abs(value) <= 180, 'turn angle')
    require(cursor == plan['frames'], 'duration mismatch')
    return sorted(cast)


def sample_frames(plan):
    frames = {round(i * FPS / 4) for i in range(12) if round(i * FPS / 4) < plan['frames']}
    for shot in plan['shots']:
        a, b = shot['start'], shot['end']
        frames.update((a, (a+b)//2, b-1))
        frames.update(a + key[0] for key in shot['camera'])
        if 'rescue_at' in shot:
            for event in (81, 98, 101, 116, 129, 162, 195, 205, 222):
                sample = a + event - shot['rescue_at']
                if a <= sample < b:
                    frames.add(sample)
        for actor in shot.get('cast', {}).values():
            frames.update(a + cue[0] for cue in actor['cues'])
    return sorted(frames)


def locate(plan, f):
    require(type(f) is int and 0 <= f < plan['frames'], 'outside plan')
    index = bisect_right([s['start'] for s in plan['shots']], f)-1
    shot = plan['shots'][index]
    return shot, f-shot['start']
