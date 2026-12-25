"""Use only information that belongs to the live camera and the phone."""
from episodes.ep07v2 import *
from library.subscribe import bottom_prompt

def finish(im,f):
    if LOAD<=f<REVEAL:return bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    if 418<=f<524:
        x=Image.fromarray(im)
        d=ImageDraw.Draw(x)
        chip(d,50,88,174,78,'#eb2044','LIVE',42)
        avatar(x,'Jax',296,126,45)
        d.text((363,126),'Jax',font=font(49),fill='white',anchor='lm',stroke_width=3,stroke_fill='#132a3f')
        chip(d,55,1580,680,120,'#152638','Jax    Sit with me, Ben!',44)
        return np.array(x)
    return im
