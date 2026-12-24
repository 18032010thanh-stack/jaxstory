"""Test planned Jax camera rays against coarse set boxes. No renderer or assets."""
from math import cos, sin, radians, isfinite, dist


def point(xyz):
    if len(xyz) != 3 or not all(isfinite(n) for n in xyz):
        raise ValueError("Use finite 3D coordinates")
    return tuple(xyz)


def eye(at, width, yaw=0, elev=0, roll=0, lens=.5):
    """Match jax_donut/engine.py camera(). Roll does not move the eye."""
    if not (width > 0 and lens > 0):
        raise ValueError("Positive camera width and lens required")
    x, y, z = point(at)
    h, v = radians(yaw), radians(elev)
    radius = width / lens
    return point((x + radius * cos(v) * sin(h), y + radius * sin(v),
                  z + radius * cos(v) * cos(h)))


def intersects(start, end, bounds):
    """Clip the finite sightline to a solid axis-aligned box."""
    lo, hi = map(point, bounds)
    near, far = 0., 1.
    for a, b, left, right in zip(point(start), point(end), lo, hi):
        if left > right:
            raise ValueError("Box minimum exceeds maximum")
        if a == b:
            if not left <= a <= right:
                return False
        else:
            t, u = (left-a)/(b-a), (right-a)/(b-a)
            near = max(near, min(t, u))
            far = min(far, max(t, u))
        if near > far:
            return False
    return True


def check(samples, boxes):
    """Yield (frame, target, obstacle) for every possible occlusion in supplied samples."""
    if not boxes:
        raise ValueError("Declare the potentially obstructing scenery")
    seen = False
    for frame, camera, targets in samples:
        if not targets:
            raise ValueError("Name the important targets in each sample")
        seen = True
        origin = eye(**camera)
        for name, target in targets.items():
            if dist(origin, point(target)) < 1e-8:
                raise ValueError("Target coincides with camera")
            for label, bounds in boxes.items():
                if intersects(origin, target, bounds):
                    yield frame, name, label
    if not seen:
        raise ValueError("Supply camera samples")
