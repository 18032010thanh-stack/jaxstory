from episodes.ep08v2 import *
from render08 import counter

def finish(im,f):
    bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    if f<76:caption(im,"Dad's Secret Gift",130)
    if 181<=f<343 or 387<=f<495 or 565<=f<605:
        record(im,f)
        n=0 if f<251 else 10 if f<320 else 100 if f<420 else 1000 if f<485 else 10000 if f<569 else 100000
        stamp(im,counter(f'Jax   {n:,} subs'),0,1551)
        if 193<=f<227:caption(im,'SHHH...',226)
    if MILLION<=f<833:caption(im,'1,000,000!',240)
    return im
