"""Finishing pass for No Reaction, including the original lower prompt."""
from episodes.ep04 import *
from episodes.ep04 import frame as raw_frame
from library.subscribe import bottom_prompt,overlay,stamp

@lru_cache(None)
def heading(s):
    im=Image.new('RGBA',(1080,154))
    p=ImageDraw.Draw(im)
    size=73
    while p.textlength(s,font(size))>968:size-=1
    p.text((540,78),s,anchor='mm',font=font(size),fill='white',stroke_width=10,stroke_fill='#1e1633')
    return overlay(im)
title=heading('0 SUBS? GET OUT!')

@lru_cache(None)
def comment(text,color):
    im=Image.new('RGBA',(363,77))
    p=ImageDraw.Draw(im)
    p.rounded_rectangle((0,0,362,76),32,'#fff9ed',outline='#251c47',width=4)
    p.ellipse((13,13,63,63),color)
    p.text((38,39),'+',font=font(36),fill='white',anchor='mm')
    p.text((79,38),text,font=font(27),anchor='lm',fill='#281738')
    return overlay(im)

@lru_cache(None)
def viewers(n):
    im=Image.new('RGBA',(680,109))
    p=ImageDraw.Draw(im)
    p.rounded_rectangle((1,1,678,108),43,fill='#251c47')
    p.rounded_rectangle((12,11,205,97),34,fill='#e02444')
    p.text((108,53),'LIVE',anchor='mm',font=font(52),fill='white')
    p.text((438,53),f'{n:,} watching',anchor='mm',font=font(46),fill='white')
    return overlay(im)

def frame(f):
    # Audience comments belong to the shot. Keep the prompt independently replayable.
    im=raw_frame(f)
    if LIVE<=f<188:
        stamp(im,heading("DON'T REACT!"),0,238,1)
        stamp(im,heading('3 FOOD TESTS'),0,1480,1)
    if 218<=f<601:
        word='1 / 3   SOUR LEMON' if f<329 else '2 / 3   BRAIN FREEZE' if f<455 else '3 / 3   FIZZY SODA'
        stamp(im,heading(word),0,882,1)
    if 650<=f<716:
        k=f-650
        stamp(im,viewers(2+(k//2)**3),200,267)
        for i,(word,c) in enumerate([('That beard!!','#e33852'),('More Jax!','#1c68cb'),('Part 2 please!','#00a181')]):
            age=k-10-15*i
            if age>=0:stamp(im,comment(word,c),56,1500+105*i-age,phase(age,0,6))
    if RETURN<=f<747:stamp(im,heading('NEXT DAY'),0,167,1)
    if CLICK<=f<REVEAL:
        for i,(word,c) in enumerate([('Go Jax!','#ee3654'),('I subscribed!','#2284de'),('Keep going!','#ae40f6'),('Love this!','#039d87')]):
            k=f-CLICK-6*i
            if k>=0:
                stamp(im,comment(word,c),16 if i%2==0 else 702,218+122*(i%2)+190*(i//2)-int(k*3),phase(k,0,5))
    return im

def finish(im,f):
    if f<21:stamp(im,title,0,95,1-phase(f,17,21))
    bottom_prompt(im,f,CLICK,REVEAL)
    if 928<=f<964 or f>=1032:
        rng=random.Random(34)
        for _ in range(182):
            x=rng.randrange(1080)
            y=int((rng.randrange(2048)+14*f)%2048)-64
            if 173<x<907 and 263<y<1625:continue
            corners=cv2.boxPoints(((x,y),(rng.randrange(6,17),rng.randrange(19,43)),f*9+_))
            cv2.fillConvexPoly(im,np.int32(corners),rng.choice([(255,67,82),(255,201,47),(86,243,229),(255,252,235)]),cv2.LINE_AA)
    for hit,v in [(28,19),(282,14),(538,21),(928,35),(1000,18)]:
        if hit<=f<hit+5:im=cv2.convertScaleAbs(im,beta=v*(1-(f-hit)/5))
    return im
