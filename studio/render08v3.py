"""Episode-specific screen graphics."""
from episodes.ep08v3 import *
from library.subscribe import bottom_prompt,stamp,overlay

@lru_cache(None)
def words(label,size,col):
    layer=Image.new('RGBA',(1080,166))
    d=ImageDraw.Draw(layer)
    d.text((540,83),label,anchor='mm',font=font(size),fill=col,stroke_width=10,stroke_fill='#20152a')
    return overlay(layer)

@lru_cache(None)
def tally(n):
    a=Image.new('RGBA',(576,98))
    d=ImageDraw.Draw(a)
    d.rounded_rectangle((3,3,573,95),46,fill='#201d2fdf')
    d.ellipse((30,30,67,67),fill='#fa282d')
    d.text((312,47),f'Jax   {n:,} subs',fill='white',anchor='mm',font=font(43))
    return overlay(a)

def finish(im,f):
    bottom_prompt(im,f,CLICK,REVEAL,rapid=True)
    if f<91:stamp(im,words("Dad’s Secret Gift",78,'white'),0,86)
    if 16<=f<36:stamp(im,words('!',119,'#ffde28'),0,242)
    if 183<=f<240:stamp(im,words("DON’T RING IT!",83,'#ffe885'),0,198)
    if 183<=f<439 or 473<=f<701:
        n=0 if f<319 else 10 if f<406 else 100 if f<541 else 1000 if f<622 else 10000 if f<675 else 100000
        stamp(im,tally(n),252,1572)
    if 862<=f<895:stamp(im,words('1,000,000!',112,'#ffe37b'),0,185)
    return im
