"""Play named R6 motion clips. No dependency on the episode timelines at playback."""
import json
from functools import lru_cache
from pathlib import Path
from math import floor

BASE = Path(__file__).parent / 'motion'
CAST = {'j':'Jax', 'a':'Mimi', 'b':'Ziggy', 'n':'Theo', 'k':'Ben'}


@lru_cache(None)
def clip(name):
    if not name.isidentifier():
        raise ValueError(name)
    return json.loads((BASE / (name + '.json')).read_text())


def sample(name, seconds=0, *, speed=1, loop=False):
    """Nearest held 30 fps pose. Return independent data, including arm and prop tracks."""
    from copy import deepcopy
    data = clip(name)
    if speed <= 0:
        raise ValueError('Speed must be positive')
    frames = data['frames']
    i = floor(max(0, seconds) * data['fps'] * speed + 1e-7)
    return deepcopy(frames[i % len(frames) if loop else min(i, len(frames)-1)])


def play(name, seconds, root=None, *, who=None, props=True, speed=1, loop=False,
         phone_data=None, expression=None):
    """Queue a complete pose in the renderer. Root moves body and contacts together."""
    from stage import actor, phone, I, np
    from library import friends
    from library.party_room import hat
    data = clip(name)
    pose = sample(name, seconds, speed=speed, loop=loop)
    who = who or data['actor']
    if who not in CAST:
        raise ValueError(who)
    def place(matrix):
        return (I if root is None else root) @ np.asarray(matrix, dtype='f')
    body = pose.pop('m')
    items = pose.pop('props')
    if 'arm_pose' in pose:
        pose['arm_pose'] = {int(side):place(mat) for side,mat in pose['arm_pose'].items()}
    if 'kneel' in pose:
        pose['kneel'] = place(pose['kneel'])
    if expression:
        pose['e'] = expression
    head = actor(who, place(body), **pose)
    if props:
        for item in items:
            mat = place(item.pop('m'))
            if item.pop('kind') == 'hat':
                hat(mat)
            else:
                if item['name'] == CAST[data['actor']] and item['mode'] == 'stats':
                    item['name'] = CAST[who]
                item.update(phone_data or {})
                phone(mat, **item)
    return head
