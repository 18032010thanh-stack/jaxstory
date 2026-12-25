"""Use only information that belongs to the live camera and the phone."""
from episodes.ep07v2 import *
from library.subscribe import bottom_prompt

def finish(im,f):
    if LOAD<=f<REVEAL:return bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    return im
