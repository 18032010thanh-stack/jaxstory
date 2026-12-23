from episodes.ep06 import *
title=heading('UNICONE')
def finish(im,f):
    if 0<=f<21:stamp(im,title,0,180)
    if 81<=f<115:caption(im,'NICE HAT!',1480)
    if 165<=f<214:record(im,f)
    if 446<=f<486:caption(im,'TRIPLE, PLEASE!',1460)
    bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    return flash(im,f,47,165,302,388,500,518,536)
