from episodes.ep10v2 import frame,phone_tap,performance,texs,CLICK,REVEAL
from library.actions import setup,portrait_icons,font
from library.subscribe import bottom_prompt
import cv2

def finish(im,f):
    if 181<=f<185:
        v=(185-f)*.128
        im=cv2.convertScaleAbs(im,alpha=1-v,beta=255*v)
    return bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
