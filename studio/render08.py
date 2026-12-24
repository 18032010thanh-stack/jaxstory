from episodes.ep08 import *

@lru_cache(None)
def counter(label):
    im=Image.new('RGBA',(1080,169))
    d=ImageDraw.Draw(im)
    w=d.textlength(label,font(58))
    x=(1080-w)*.5
    d.rounded_rectangle((x-93,19,x+w+58,137),59,'#152334dc')
    d.rounded_rectangle((x-60,55,x+4,101),12,'#e92746')
    d.polygon([(x-35,65),(x-35,91),(x-14,78)],fill='white')
    d.text((x+36,78),label,font=font(58),anchor='lm',fill='white')
    return overlay(im)

def finish(im,f):
    bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    if f<89:caption(im,"Dad's Secret Gift",128)
    if 232<=f<689:
        record(im,f)
        n=0 if f<329 else 10 if f<406 else 100 if f<445 else 1000 if f<517 else 10000 if f<579 else 100000
        stamp(im,counter(f'Jax   {n:,} subs'),0,1551)
        if 259<=f<337:caption(im,"SHHH...",240)
    if f>=880:stamp(im,counter(f'{screens(f)[0]:,} subs'),0,1551)
    return im
