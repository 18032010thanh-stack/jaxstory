"""Gaze, eyelids and dialogue for the cookie rehearsal, evaluated in seconds."""
from pathlib import Path
import wave

import bpy
import numpy as np


def ease(t, start, end):
    u = min(1, max(0, (t-start)/(end-start)))
    return u*u*(3-2*u)


def beat(t, start, peak, end):
    return ease(t,start,peak)-ease(t,peak,end)


def gaze(t, keys):
    """Hold between looks. Each key gives the time the eyes start to move."""
    x, y = keys[0][1:]
    for at, dx, dy in keys[1:]:
        if t < at:
            break
        q = ease(t, at, at+.13)
        x += (dx-x)*q
        y += (dy-y)*q
    return x, y


def blink(t, *centers):
    return max((beat(t,c-.095,c,c+.145) for c in centers), default=0)


with wave.open(str(Path(__file__).with_name('EN04.wav'))) as speech:
    rate = speech.getframerate()
    signal = np.frombuffer(speech.readframes(speech.getnframes()), '<i2').astype(float)/32768


def jaw(t):
    # The other lines are voiceover or off-screen. Anticipate consonants slightly.
    if not any(a <= t < b for a,b in ((6.2,8.16),(8.37,9.7),(16.1,18.27),
                                     (20.09,21.95),(23.89,24.82))):
        return .15
    sample = signal[int((t-.028)*rate):int((t+.063)*rate)]
    return .12 + min(.92, np.sqrt(np.mean(sample**2))*6.8)


# Pixel bounds of the two pupils and eye centers in each Misc texture at 384 px.
# UV coordinates are read top down here, while Blender stores the rows bottom up.
eyes = {
    1: [(103,155,117,169,116,166), (245,166,263,183,256,177)],
    14: [(118,135,141,150,124,144), (245,138,268,153,260,147)],
    16: [(122,134,134,143,123,146), (248,137,260,147,259,149)],
    20: [(115,163,121,169,122,161), (245,177,252,185,253,179)],
    102: [(114,129,139,153,128,142), (252,133,271,154,263,144)],
}


class DadEyes:
    """Keep the supplied Misc linework. Move the pupils within the whites."""
    def __init__(self, set_face, faces):
        self.set_face = set_face
        self.faces = faces
        material = bpy.data.objects['R6 | Head'].active_material
        self.node = material.node_tree.nodes.active
        self.originals = {}


    def __call__(self, index, look, close=0, widen=1):
        self.set_face(self.faces.index(index))
        if index not in eyes:
            return
        if index not in self.originals:
            pixels = np.empty(384*384*4,dtype=np.float32)
            self.node.image.pixels.foreach_get(pixels)
            self.originals[index] = pixels.reshape((384,384,4))[::-1].copy()
        src = self.originals[index]
        result = src.copy()
        for x0,y0,x1,y1,cx,cy in eyes[index]:
            # Only move the ink, never move the eye outline across the face.
            pupil = src[y0-2:y1+2,x0-2:x1+2].copy()
            white = src[cy,cx-20].copy()
            result[y0-2:y1+2,x0-2:x1+2] = white
            h,w = pupil.shape[:2]
            size = 1.65 if index in (16,20) else 1
            if size != 1:
                pupil = pupil[np.arange(round(h*size))*h//round(h*size)][:,np.arange(round(w*size))*w//round(w*size)]
                h,w = pupil.shape[:2]
            x = round(cx + 23*look[0] - w/2)
            y = round(cy - 15*look[1] - h/2)
            result[y:y+h,x:x+w] = pupil
            # Close the lids towards the lower third, leaving the brows in place.
            side = slice(18,192) if cx < 192 else slice(192,365)
            top,bottom = {1:(113,229),14:(109,197),16:(99,203),
                          20:(108,232),102:(81,214)}[index]
            if cx > 192:
                top += {1:30, 20:25}.get(index, 0)
            center = cy+7*close
            rows = np.arange(top,bottom)
            sample = cy+(rows-center)/max(.06,widen*(1-close))
            inside = (sample>=top)&(sample<bottom-1)
            lo = np.clip(sample.astype(int),top,bottom-2)
            weight = (sample-lo)[:,None,None]
            band = result[top:bottom,side]
            colors = result[lo,side]*(1-weight)+result[lo+1,side]*weight
            band[:] = src[0,0]
            band[inside] = colors[inside]
            if close > .82:
                band[:] = src[0,0]
                iris_width = 43 if index != 102 else 51
                for dx in range(-iris_width,iris_width):
                    row = round(center+4-5*(dx/iris_width)**2)
                    result[row-3:row+3,cx+dx] = (0.005,0.003,0.002,1)
        # A separate image datablock keeps persistent Cycles renders in sync.
        layer = bpy.data.images.new('EN04 eye controls',384,384,float_buffer=True)
        layer.pixels.foreach_set(result[::-1].copy().ravel())
        layer.update()
        self.node.image = layer
