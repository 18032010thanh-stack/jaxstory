from episodes.ep06v2 import *
def finish(im,f):
    bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    if f>=960:
        stamp(im,heading(f'{screens(f)[0]:,} subs'),0,1574)
    return im
