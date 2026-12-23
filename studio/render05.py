"""Compositing for the city film, its views, subscriber beat and credits gag."""
from episodes.ep05 import *
from library.subscribe import bottom_prompt,overlay,stamp

@lru_cache(None)
def heading(text):
    im=Image.new('RGBA',(1080,181))
    p=ImageDraw.Draw(im)
    size=88
    while p.textlength(text,font(size))>970:size-=1
    p.text((540,87),text,font=font(size),anchor='mm',fill='#fffbe8',stroke_width=11,stroke_fill='#161630')
    return overlay(im)
title=heading('ZERO BUDGET')

@lru_cache(None)
def card(name,color):
    im=Image.new('RGBA',(471,94))
    p=ImageDraw.Draw(im)
    p.rounded_rectangle((3,3,468,90),40,'#fff8ec',outline='#282034',width=5)
    p.ellipse((18,13,84,79),color)
    p.text((51,44),'+',font=font(53),anchor='mm',fill='white')
    p.text((100,47),name,font=font(36),anchor='lm',fill='#251930')
    return overlay(im)

@lru_cache(None)
def treatment():
    v=np.arange(256)/255.
    return np.array([np.clip((v-.46)*1.12+.46+d*v**.6,0,1)*255 for d in (.034,.017,.002)],np.uint8).T.copy().reshape(256,1,3)
def finish(im,f):
    if f<76 or 535<=f<731:
        im=cv2.LUT(im,treatment())
    if 535<=f<731:
        # The short has a distinct theatrical matte and title.
        cv2.rectangle(im,(0,0),(1079,91),(12,13,30),-1)
        cv2.rectangle(im,(0,1828),(1079,1919),(12,13,30),-1)
        if f<582:stamp(im,title,0,144,int(f>=535)*(1-phase(f,569,581)))
    if 181<=f<216:stamp(im,heading('0 SUBS?!'),0,316,phase(f,181,186)*(1-phase(f,209,216)))
    if 253<=f<278:
        cv2.circle(im,(105,257),24,(255,42,31) if (f//6)%2 else (167,45,37),-1,cv2.LINE_AA)
        cv2.putText(im,'REC',(149,278),cv2.FONT_HERSHEY_DUPLEX,2.06,(253,255,252),5,cv2.LINE_AA)
    if 782<=f<828:
        for j,(name,c) in enumerate([('THE NOSE!!','#de2440'),('Part 2 please!','#1866c5'),('New sub!','#1b9e90')]):
            age=f-782-j*10
            if age>=0:stamp(im,card(name,c),32 if j!=1 else 577,1438+123*j-int(1.4*age),phase(age,0,5))
    bottom_prompt(im,f,CLICK,REVEAL)
    if 908<=f<953:
        rng=random.Random(305)
        for i in range(171):
            x=rng.randrange(1060)
            y=int((rng.randrange(2160)+17*f)%2160)-100
            if 126<x<956 and 152<y<1711:continue
            pts=cv2.boxPoints(((x,y),(rng.randint(5,17),rng.randint(16,39)),9*f+i))
            cv2.fillConvexPoly(im,np.int32(pts),rng.choice([(255,84,49),(255,212,65),(84,250,209),(255,252,229)]),cv2.LINE_AA)
    if 953<=f<1004:stamp(im,heading('CAN WE BE IN PART 2?'),0,212,phase(f,957,966)*(1-phase(f,999,1004)))
    if 953<=f<1086:
        # Continue the dashboard as a small badge while the two rivals run back.
        n=screens(f)[0]
        layer=Image.new('RGBA',(684,114))
        d=ImageDraw.Draw(layer)
        d.rounded_rectangle((3,3,679,110),51,'#fffaf3',outline='#192237',width=6)
        d.rounded_rectangle((25,20,137,94),21,'#ee242c')
        d.polygon([(67,34),(67,81),(105,57)],'white')
        d.text((152,54),f'{n:,} subs',anchor='lm',font=font(58),fill='#192237')
        stamp(im,overlay(layer),198,1612,1-phase(f,1079,1086))
    for hit,v in [(69,22),(132,11),(360,21),(535,25),(570,26),(667,43),(693,51),(908,40),(1044,17),(1104,21)]:
        if hit<=f<hit+5:im=cv2.convertScaleAbs(im,beta=v*(1-(f-hit)/5))
    return im
