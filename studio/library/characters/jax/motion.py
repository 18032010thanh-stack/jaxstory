"""Jax V1. Local frame numbers at 30 fps, angles in degrees. No GL imports."""
from math import isfinite, sin
from jax_donut.cast_profile import EXPRESSIONS
from jax_donut.shorts.beat import track


def interpolate(frame, keys, *, angle=False):
    """Sample one continuous track. Use separate keys for independent shots."""
    if not isfinite(frame) or not keys:
        raise ValueError("Expected a finite frame and at least one key")
    rows = []
    for f, value in keys:
        if not isfinite(f) or not isfinite(value) or (rows and f <= rows[-1][0]):
            raise ValueError("Keys must be finite with strictly increasing times")
        if angle and rows:
            prev = rows[-1][1]
            delta = (value - prev) % 360
            value = prev + (delta - 360 if delta > 180 else delta)
        rows.append((f, value))
    return track(frame, rows)[0]


def _ramp(f, start, end):
    return interpolate(f, ((start, 0), (end, 1)))


def _face(f, keys):
    mood = next(face for start, face in reversed(keys) if f >= start)
    if mood not in EXPRESSIONS:
        raise ValueError(mood)
    return mood


def _pen(n):
    up = _ramp(n, 14, 34)
    return dict(z=-1.28+1.84*_ramp(n, 0, 100), raiseby=.22+.93*up,
                look=13+16*up, walk=.25*(1-up),
                moods=_face(n, ((0,'smile'), (37,'cool'), (73,'wink'))))


def _noodles(n):
    return dict(down=9-14*_ramp(n, 71, 89), look=20*_ramp(n, 78, 98),
                moods=_face(n, ((0,'happy'), (51,'wow'), (85,'sad'))))


def _fish(n):
    return dict(down=11-19*_ramp(n, 79, 96), look=17*_ramp(n, 77, 100),
                moods=_face(n, ((0,'smile'), (88,'happy'))))


def _essay(n):
    return dict(look=-21+31*_ramp(n, 72, 90), down=18-21*_ramp(n, 74, 91),
                moods=_face(n, ((0,'cool'), (70,'wow'), (84,'panic'))))


def _turn(n):
    turn = _ramp(n, 68, 95)
    return dict(angle=-48+52*turn, look=-19+21*_ramp(n, 59, 86),
                down=9*(1-turn)+5*_ramp(n, 105, 119), gesture=1.44*_ramp(n, 74, 101),
                tilt=3*sin(.5*n)*(1-_ramp(n, 88, 98)),
                moods=_face(n, ((0,'wow'), (75,'panic'), (110,'sad'))))


# Only overrides for score_action.star. The caller owns placement and props.
CLIPS = {'pen': (109, _pen), 'noodles': (124, _noodles), 'fish': (108, _fish),
         'essay': (99, _essay), 'turn': (120, _turn)}


def sample(clip, frame):
    """Dynamic keyword arguments for star(), or None during the essay inserts."""
    length, fn = CLIPS[clip]
    if not 0 <= frame < length:
        raise ValueError(f"{clip} expects a local frame in [0, {length})")
    if clip == 'essay' and 16 <= frame < 70:
        return None
    return fn(frame)


def cup_offsets(beat):
    """Shoulder angle and swivel deltas in the source time of takes.boba."""
    return -12*_ramp(beat, 167, 185), 28*_ramp(beat, 166, 180)
