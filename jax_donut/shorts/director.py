"""One camera per shot. Directions and faces never leak across a cut."""
from functools import lru_cache
from math import radians, sin, cos, pi
import numpy as np
from PIL import Image
import engine as e
from . import FACES, street, r6
from .plan import locate, validate, SETS
from cast_profile import verify


def camera(keys, f):
    rows = np.array(keys, dtype=float)
    for col in (5, 7):
        rows[:, col] = np.unwrap(rows[:, col], period=360)
    return r6.path(f, rows)


def performance(name, actor, f, length):
    """Each action owns [cue,next cue). Accumulate completed displacements."""
    x, z, yaw = actor['at']
    cues = actor['cues']
    head = arm = 0
    for i, (start, action, face, value) in enumerate(cues):
        stop = cues[i+1][0] if i+1 < len(cues) else length
        t = min(1, (f-start)/max(1, stop-start-1))
        w = r6.weight(t, 0, 1)
        p = r6.Pose(0, 2)
        lead = 0
        if action == 'turn':
            yaw += value*w
            lead = np.clip(value, -32, 32)*sin(pi*t)
        elif action in ('walk', 'run'):
            fast = action == 'run'
            distance = value*t
            x += sin(radians(yaw))*distance
            z += cos(radians(yaw))*distance
            ramp = min(r6.weight(t, 0, .15), 1-r6.weight(t, .85, 1))
            p.legs,p.height,p.lift,swing,_ = r6.stride(distance,0,1.34 if fast else .95,ramp,name!='jax')
            swing *= ramp*(40 if fast else 22)
            p.arms = (swing, -swing)
            p.pitch = ramp*(11 if fast else 4)
            p.twist = .12*swing
        elif action == 'look':
            head = r6.mix(head, value, w)
        elif action in ('reach', 'hold'):
            arm = r6.mix(arm, value, w)
        elif action == 'react':
            p.pitch = -value*sin(pi*t)
        elif action == 'idle':
            r6.settle(f, p, start)
        if f < stop:
            p.head = (head + lead, -p.pitch*.55, 0)
            p.arms = (p.arms[0], arm if arm else p.arms[1])
            p.yaw, p.shift, p.z = yaw, x + p.shift, z
            m = r6.ground_limit(p.matrices(name != 'jax'))
            return m, FACES.index(face), action == 'hold'
    raise ValueError('frame outside actor cues')


@lru_cache(None)
def background(place):
    start = len(e.queue)
    if place == 'street':
        street.signs()
        street.town()
    else:
        import locations
        locations.location((SETS.index(place)-1)*4)
    objects = e.queue[start:]
    del e.queue[start:]
    return objects


def draw(place, view, players):
    e.queue.extend(background(place))
    for name, (matrices, face, holding) in players.items():
        r6.draw(name, matrices, face)
        if holding:
            card = matrices['arm1'] @ e.T(0,-1.10,.22) @ e.X(12)
            e.box(card,1.28,.08,.94,'fff4ca')
            for side in (-1,1):
                e.box(card @ e.T(0,side*.048,0),.82,.02,.09,'e04a33')
    e.camera(view[:3], *view[3:])
    return Image.fromarray(e.render())


def rescue(frame):
    from . import r6_take, beat
    poses, plant = r6_take.choreography(frame)
    players = {name: (poses[i], beat.expression(frame, i), False)
               for i, name in enumerate(('jax', 'dad'))}
    return players, plant


class Director:
    def __init__(self, plan, width=540):
        verify(validate(plan))
        self.plan = plan
        e.setup(width)

    def frame(self, f):
        shot, local = locate(self.plan, f)
        if 'rescue_at' in shot:
            players, _ = rescue(shot['rescue_at'] + local)
        else:
            players = {name: performance(name, actor, local, shot['end']-shot['start'])
                       for name, actor in shot['cast'].items()}
        return draw(shot['set'], camera(shot['camera'], local), players)
