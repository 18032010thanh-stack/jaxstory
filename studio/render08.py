from episodes.ep08 import frame, phone_tap
from episodes.ep08_clock import CLICK, REVEAL, LOAD
from library.actions import setup, texs, font
from library.subscribe import bottom_prompt

def portrait_icons():
    # Every channel portrait is supplied by this episode's footage.
    pass

def finish(im,f):
    return bottom_prompt(im,f,CLICK,REVEAL,rapid=True) if LOAD<=f<REVEAL else im
