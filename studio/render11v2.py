from episodes.ep11v2 import frame,phone_tap,performance,texs,CLICK,REVEAL
from library.actions import setup,portrait_icons,font
from library.subscribe import bottom_prompt
def finish(im,f):
    return bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
