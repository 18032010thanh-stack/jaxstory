"""Scope camera adjustments to one shot in previews, playback and final renders."""
from contextlib import contextmanager
from importlib import import_module
from unittest.mock import patch
import math

@contextmanager
def framed(episode, options):
    scene=import_module('episodes.'+episode)
    camera=scene.camera
    args=dict(options)
    dx,dy,dz=args.pop('target_shift',[0,0,0])
    zoom=args.pop('zoom',1)
    if not all(math.isfinite(v) for v in (dx,dy,dz,zoom)) or zoom<=0:
        raise ValueError('Use a positive zoom and finite camera offsets')
    def adjusted(at,width,*rest,**kwargs):
        return camera((at[0]+dx,at[1]+dy,at[2]+dz),width/zoom,*rest,**kwargs)
    with patch.object(scene,'camera',adjusted):
        yield args
