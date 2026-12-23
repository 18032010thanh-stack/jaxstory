from episodes.ep07 import *
title=heading('MUTE ME')
def finish(im,f):
    if f<24:stamp(im,title,0,170)
    if 27<=f<47:caption(im,'MUTED',1150)
    if 47<=f<89:caption(im,'NO MUSIC FOR YOU!',1480)
    if 137<=f<156:caption(im,'CLACK!',340)
    if 168<=f<187:caption(im,'THUNK!',1220)
    if 244<=f<320:record(im,f)
    if 611<=f<654:caption(im,'ONE MORE?',250)
    bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    return flash(im,f,27,137,168,255,315,467,553,660,667)
