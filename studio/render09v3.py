from episodes.ep09v3 import frame,phone_tap,performance,texs,CLICK,REVEAL
from library.actions import setup,portrait_icons,font
from library.subscribe import bottom_prompt
import cv2

def finish(im,f):
    for flash in (494,535):
        if abs(f-flash)<=1:
            v=.42-.24*abs(f-flash)
            im=cv2.convertScaleAbs(im,alpha=1-v,beta=255*v)
    return bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
