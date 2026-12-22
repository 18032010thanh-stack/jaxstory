from functools import lru_cache
from math import cos, sin, radians
from pathlib import Path
import argparse
import json
import random

from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 720, 1280
ROOT = Path(__file__).resolve().parents[2]
INK = "#19243b"
CREAM = "#fff1d7"
MATERIALS = Path(__file__).with_name("materials")
JAX = dict(skin="#f5cdb0", shade="#dc936f", hair="#f8d497", dark="#ae773f", shirt="#1f6feb", side="#164caa", pants="#2b2d33")
AN = dict(skin="#f6cfb6", shade="#d99179", hair="#342b45", dark="#211929", shirt="#7cd4d1", side="#369d9d", pants="#355269")
DEX = dict(skin="#cb845e", shade="#a75f44", hair="#3a2730", dark="#211824", shirt="#f47463", side="#b75060", pants="#333f56")
SKYE = dict(skin="#ffe0bb", shade="#e4a180", hair="#914c7f", dark="#652b61", shirt="#f1bc62", side="#ba783d", pants="#445d7e")

@lru_cache(maxsize=100)
def font(size, heavy=True):
    style = "DejaVuSans-Bold.ttf" if heavy else "DejaVuSans.ttf"
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + style, size)


def lettering(draw, xy, value, size, color=INK, anchor="mm", stroke=0, stroke_color=INK, heavy=True):
    draw.text(xy, value, font=font(size, heavy), fill=color, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_color)


def poly(draw, points, fill, outline=INK, width=4):
    draw.polygon(points, fill=fill)
    if outline:
        draw.line([*points, points[0]], fill=outline, width=width, joint="curve")


def box(draw, bounds, fill, radius=12, outline=None, width=3):
    draw.rounded_rectangle(bounds, radius=radius, fill=fill, outline=outline, width=width)


def line(draw, points, color=INK, width=5):
    draw.line(points, fill=color, width=width, joint="curve")


def shade(top, bottom):
    canvas = Image.new("RGB", (W,H))
    d = ImageDraw.Draw(canvas)
    to_rgb = lambda value: tuple(bytes.fromhex(value[1:]))
    a, b = to_rgb(top), to_rgb(bottom)
    for y in range(H):
        t = y / H
        d.line((0,y,W,y), fill=tuple(round(x+(z-x)*t) for x,z in zip(a,b)))
    return canvas


def boards(d, floor_y=738, vanish=(352,625), palette=("#c48a60","#d9a071","#e3ac78","#d09a6e")):
    rng = random.Random(61)
    d.rectangle((0,floor_y,W,H),fill=palette[0])
    for i in range(-11,11):
        left, right = (i-1)*191, i*191
        f = (floor_y-vanish[1])/(H-vanish[1])
        pts=[(vanish[0]+(left-vanish[0])*f,floor_y),(vanish[0]+(right-vanish[0])*f,floor_y),(right,H),(left,H)]
        poly(d, pts,palette[i%len(palette)],"#bc825d",2)
        for _ in range(4):
            x=rng.uniform(left,right)
            y=rng.uniform(floor_y,H)
            start=vanish[0]+(x-vanish[0])*(y-vanish[1])/(H-vanish[1])
            line(d,[(start,y),(start+6,y+17)],"#c68e63",1)
    for y in (floor_y+37,floor_y+106,floor_y+201,floor_y+332):
        if y<H: line(d,[(0,y),(W,y)],"#be885e",2)


def window(d, area, night=False):
    x,y,w,h=area
    box(d,(x+8,y+14,x+w+9,y+h+15),"#598583",11)
    box(d,(x,y,x+w,y+h),"#f6ead9",9,INK)
    box(d,(x+12,y+12,x+w-12,y+h-12),"#293d68" if night else "#83cbe1",4)
    if night:
        d.ellipse((x+w*.63,y+35,x+w*.79,y+69),fill="#f5d897")
        for a,b in [(24,42),(71,76),(53,96),(105,55),(40,118)]:
            if a<w-14 and b<h-13: d.ellipse((x+a,y+b,x+a+3,y+b+3),fill="#f9e5ac")
    else:
        for a,b in [(43,44),(69,39),(88,51)]: d.ellipse((x+a,y+b,x+a+59,y+b+26),fill="#c2e4e7")
        poly(d,[(x+12,y+h-26),(x+w*.57,y+h*.62),(x+w-12,y+h*.78),(x+w-12,y+h-12),(x+12,y+h-12)],"#69a5a9",None)
    d.rectangle((x+w*.49,y+5,x+w*.52,y+h-5),fill="#fff0d9")
    d.rectangle((x+5,y+h*.46,x+w-5,y+h*.49),fill="#fff0d9")


@lru_cache(maxsize=24)
def background(place, angle="front"):
    if place=="school":
        im=shade("#fff2d2","#a0bdad")
        d=ImageDraw.Draw(im)
        d.rectangle((0,477,W,772),fill="#609b98")
        d.rectangle((0,474,W,492),fill="#c4d2b6")
        boards(d,768,(230 if angle=="side" else 373,625))
        if angle in ("back","side"):
            window(d,(-34,219,228,245))
            for x,y in [(351,318),(452,306),(553,321),(374,425),(470,413),(566,433)]:
                box(d,(x,y,x+55,y+79),"#e6d6a5",4)
                for k in range(3): line(d,[(x+10,y+22+k*13),(x+45,y+22+k*13)],"#ab9980",2)
            for x,y,sc in [(40,787,.7),(571,759,.7),(88,924,1.0),(600,889,.9)]:
                desk(d,x,y,sc)
        else:
            box(d,(-65,233,558,660),"#a06948",14,INK,5)
            box(d,(-56,244,545,644),"#264e49",11)
            line(d,[(35,421),(177,413),(256,423),(413,411)],"#61907f",3)
            line(d,[(44,477),(128,466),(286,468)],"#527f72",3)
            line(d,[(50,554),(122,558),(198,551)],"#527f72",3)
            d.rectangle((33,625,120,634),fill="#e0dcd0")
            window(d,(608,258,145,296))
            poly(d,[(550,498),(720,760),(720,854),(387,496)],"#82b7a8",None)
        return im
    if place=="outside":
        im=shade("#81cfeb","#e4ecd1")
        d=ImageDraw.Draw(im)
        for x,y,w in [(10,195,200),(370,236,260),(580,390,190)]:
            for a,b in [(0,25),(47,0),(103,30)]: d.ellipse((x+a,y+b,x+a+w*.5,y+b+60),fill="#ddecdd")
        poly(d,[(0,471),(325,313),(642,471),(642,819),(0,832)],"#d18362")
        poly(d,[(0,465),(322,303),(674,466),(661,487),(321,350),(0,506)],"#6d6576")
        for x in (30,211,398): window(d,(x,512,124,164))
        d.rectangle((0,810,W,H),fill="#86ac73")
        path_shape = [(350,801),(528,798),(720,1280),(52,1280)]
        poly(d, path_shape,"#c4b8a4",None)
        for name, colors, vertices in (
            ("grass", ("#687d5e", "#abc78b"), [(0,810),(720,810),(720,H),(0,H)]),
            ("concrete", ("#a99b8b", "#e5d7c0"), path_shape),
        ):
            sample = Image.open(MATERIALS / (name + "_col.jpg")).convert("L")
            sample = sample.resize((W,H), Image.Resampling.BILINEAR)
            colored = ImageOps.colorize(sample, *colors)
            mask = Image.new("L", (W,H))
            ImageDraw.Draw(mask).polygon(vertices, fill=55 if name=="grass" else 170)
            im.paste(colored,(0,0),mask)
        for i in range(8): line(d,[(0,960+i*41),(99+i*17,946+i*55)],"#6e966c",3)
        for x,y in [(641,454),(659,519),(710,526)]:
            d.ellipse((x-91,y-63,x+91,y+100),fill="#548a6a")
        return im
    if place=="home":
        im=shade("#414769","#665172")
        d=ImageDraw.Draw(im)
        window(d,(94,233,290,414),True)
        box(d,(440,265,653,558),"#80627d",10,"#9a8290")
        for x,y in [(460,284),(549,284),(473,408),(562,421)]:
            poly(d,[(x,y),(x+65,y+9),(x+55,y+91),(x-8,y+78)],"#e5c9a0",None)
            for k in range(3): line(d,[(x+5,y+23+12*k),(x+44,y+31+12*k)],"#aa8e85",1)
        d.rectangle((0,784,W,H),fill="#59516e")
        return im
    im=shade("#efd6ad","#997458")
    d=ImageDraw.Draw(im)
    d.rectangle((0,470,W,850),fill="#aa6049")
    for row,y in enumerate(range(469,858,39)):
        line(d,[(0,y),(W,y)],"#e1b487",4)
        for x in range(-37+(row%2)*57,W,114): line(d,[(x,y),(x,y+39)],"#d59572",3)
    window(d,(-20,247,151,300))
    for y in [326,470]:
        d.rectangle((142,y,686,y+13),fill="#603f3e")
        for i,x in enumerate(range(173,665,48)):
            h=(42,64,49,74)[(i+y)%4]
            box(d,(x,y-h,x+28,y-3),("#709888","#dc9b6b","#d9b768","#768496")[i%4],3)
    d.rectangle((0,820,W,835),fill="#835a4b")
    return im


def desk(d,x,y,s=1):
    at=lambda a,b:(x+int(a*s),y+int(b*s))
    poly(d,[at(-100,0),at(102,0),at(136,47),at(-122,47)],"#d9a96e")
    for a in (-103,104): line(d,[at(a,42),at(a,181)],"#557278",8)
    line(d,[at(-122,50),at(136,50)],"#9c6951",9)


def limb(d, a, b, weight, color, shadow):
    line(d,[a,b],INK,weight+8)
    line(d,[a,b],shadow,weight)
    ax,ay=a; bx,by=b
    line(d,[(ax-4,ay-3),(bx-4,by-3)],color,max(3,weight//2))
    r=max(8,weight//3)
    box(d,(bx-r,by-r,bx+r,by+r),"#f1c5a8",max(3,r//4),INK,3)


def person(im,x,y,s,colors=JAX,face="front",mood="neutral",pose="idle"):
    d=ImageDraw.Draw(im)
    at=lambda a,b:(round(x+a*s),round(y+b*s))
    pt=lambda *pairs:[at(a,b) for a,b in pairs]
    q=lambda a,b,c,e:(*at(a,b),*at(c,e))
    def p(pairs, fill, outline=INK):
        poly(d,[at(*pair) for pair in pairs],fill,outline,max(2,round(4*s)))
    def l(pairs, fill=INK, width=4):
        line(d,[at(*pair) for pair in pairs],fill,max(2,round(width*s)))
    skin,hair=colors["skin"],colors["hair"]
    look = -1 if face=="left" else 1 if face in ("right","three") else 0
    profile=face in ("left","right")
    seated=pose in ("writing","sleep","edit","tap","headtop")
    if not seated:
        d.ellipse(q(-71,-11,71,13),fill="#a57765")
        trip=23 if pose in ("stride","phone") else 5
        for direction in (-1,1):
            xx=direction*36
            end=xx+trip*direction
            p([(xx-21,-144),(xx+24,-143),(end+19,-24),(end-20,-24)],colors["pants"])
            p([(end-21,-34),(end+19,-34),(end+31,-17),(end+30,-1),(end-23,-1)],"#f5e5ce")
            l([(end-20,-13),(end+28,-13)],"#a9a4a9",2)
    shoulders=(-57,-223)
    tips=[(-72,-121),(70,-123)]
    if pose=="stride": tips=[(-112,-167),(87,-114)]
    if pose=="phone": tips=[(-91,-133),(102,-276)]
    if pose=="offer": tips=[(-126,-180),(69,-136)]
    if pose=="point": tips=[(-80,-149),(124,-198)]
    if pose in ("writing","edit","tap"): tips=[(-92,-132),(45,-136)]
    if pose=="sleep": tips=[(-48,-144),(88,-133)]
    if pose=="celebrate": tips=[(-121,-275),(101,-253)]
    for i,direction in enumerate((-1,1)):
        a=at(shoulders[0]*-direction,shoulders[1]); b=at(*tips[i])
        limb(d,a,b,max(12,round(43*s)),colors["shirt"],colors["side"])
    left=-50 if profile else -62
    right=52 if profile else 64
    p([(left,-238),(right-9,-238),(right,-144),(right-16,-124),(left+5,-124),(left-12,-202)],colors["shirt"])
    p([(right-10,-235),(right+4,-220),(right,-145),(right-16,-124),(right-20,-207)],colors["side"],None)
    if face=="back":
        l([(-37,-230),(-14,-199),(20,-198),(42,-227)],colors["side"],6)
        l([(-50,-151),(42,-151)],"#76a3e8" if colors==JAX else "#afdfc8",2)
    elif colors==JAX:
        p([(-18,-233),(17,-233),(15,-151),(-12,-151)],"#fff4dd",None)
        l([(3,-218),(6,-146)],"#9c9aaa",2)
        l([(-43,-176),(-23,-180)],"#83afff",4)
        l([(22,-180),(41,-176)],"#83afff",4)
    dxy=-8 if pose=="sleep" else 0
    offy=54 if pose=="sleep" else (25 if pose=="headtop" else 0)
    hx=look*(15 if profile else 7)+dxy
    sy=-290+offy
    l([(-18,-231),(-16,-247),(25,-247),(23,-228)],colors["shade"],10)
    if face=="back":
        box(d,q(-57,sy-56,57,sy+45),hair,round(21*s),INK,round(4*s))
        p([(-54,sy-18),(-41,sy+39),(-16,sy+51),(-24,sy+16),(4,sy+48),(22,sy+24),(42,sy+37),(57,sy-7)],colors["dark"],None)
        l([(-41,sy-33),(-13,sy-45),(19,sy-37),(45,sy-22)],"#ecb572" if colors==JAX else "#544666",4)
        return
    box(d,q(hx-48,sy-39,hx+48,sy+42),skin,round(19*s),INK,round(4*s))
    if profile:
        p([(hx+look*34,sy-5),(hx+look*54,sy+7),(hx+look*41,sy+16),(hx+look*28,sy+12)],skin)
    for a in ((hx+look*15,) if profile else (hx-22,hx+23)):
        if mood in ("joy","sleep","laugh"):
            l([(a-8,sy+2),(a,sy-4 if mood!="sleep" else sy+6),(a+7,sy+2)],INK,3)
        else:
            d.ellipse(q(a-4,sy-3,a+5,sy+10),fill=INK)
            brow=7 if mood=="sad" else 0
            l([(a-9,sy-10),(a+5,sy-13+brow)],INK,3)
    m=hx+look*12
    if mood in ("wow","laugh"):
        d.ellipse(q(m-9,sy+16,m+10,sy+32),fill="#49293c")
    elif mood=="sad":
        l([(m-9,sy+26),(m-1,sy+21),(m+7,sy+24)],"#7c454e",3)
    elif mood!="sleep":
        l([(m-8,sy+21),(m-1,sy+26),(m+9,sy+20)],"#713e43",3)
    p([(hx-53,sy-2),(hx-57,sy-27),(hx-48,sy-49),(hx-24,sy-57),(hx+5,sy-54),(hx+21,sy-62),(hx+48,sy-47),(hx+56,sy-23),(hx+38,sy-23),(hx+23,sy-12),(hx+13,sy-29),(hx-5,sy-8),(hx-13,sy-25),(hx-34,sy-9)],hair)
    l([(hx-43,sy-34),(hx-24,sy-44),(hx-1,sy-43),(hx+21,sy-49),(hx+43,sy-37)],"#fff0bd" if colors==JAX else colors["dark"],3)
    if colors==AN: l([(hx+28,sy-36),(hx+43,sy-26)],"#e9dda4",5)


def table(im,y,front=True):
    d=ImageDraw.Draw(im)
    poly(d,[(-19,y),(738,y),(771,y+190),(-47,y+190)],"#c88d60",INK,5)
    for x in (-81,116,317,558,711):
        line(d,[(x,y+3),(x+49,y+184)],"#a16a50",2)
    for k in range(6):
        line(d,[(20+k*127,y+85-k*7),(67+k*124,y+92-k*7)],"#ddad78",2)
    if front:
        d.rectangle((0,y+184,W,y+222),fill="#8a5444")
        line(d,[(0,y+222),(W,y+222)],INK,5)


def paper(draw,x,y,count,angle=0):
    points=[(x,y),(x+121,y+angle),(x+151,y+91+angle),(x+21,y+99)]
    poly(draw,points,"#fff0ce")
    for i in range(3):
        yy=y+21+23*i
        box(draw,(x+24+i*5,yy,x+38+i*5,yy+13),"#e3dab7",3,INK,2)
        line(draw,[(x+52+7*i,yy+6),(x+106+3*i,yy+4)],"#9f947c",2)
        if i<count: line(draw,[(x+26+i*5,yy+5),(x+31+i*5,yy+10),(x+42+i*5,yy-3)],"#378b72",3)
    line(draw,[(x+105,y+81),(x+157,y+47)],"#314f78",6)


def burst(draw,x,y,r=40,color="#fff0b6",n=8):
    for i in range(n):
        a=radians(i*360/n)
        line(draw,[(x+cos(a)*r*.74,y+sin(a)*r*.74),(x+cos(a)*r,y+sin(a)*r)],color,4)


def display(im, bounds, mode, value="", title="Jax"):
    d=ImageDraw.Draw(im)
    x,y,w,h=map(int,bounds)
    box(d,(x+12,y+14,x+w+14,y+h+14),"#283040",max(9,w//18))
    box(d,(x,y,x+w,y+h),"#101927",max(12,w//14),INK,4)
    inset=max(7,w//43)
    area=(x+inset,y+inset,w-2*inset,h-2*inset)
    screens.append(dict(area=area,mode=mode,value=value,title=title))
    return area


def cam_prop(im,x,y,w=95,filming=False):
    d=ImageDraw.Draw(im)
    line(d,[(x+w*.5,y+70),(x+w*.5,y+196),(x+w*.06,y+226)],"#2f4252",7)
    line(d,[(x+w*.5,y+196),(x+w*.98,y+227)],"#2f4252",7)
    box(d,(x,y,x+w,y+74),"#253450",11,INK,4)
    box(d,(x+8,y+8,x+w-8,y+65),"#506f86",7)
    d.ellipse((x+w*.37,y+14,x+w*.68,y+48),fill="#a6d7d3",outline=INK,width=4)
    if filming: d.ellipse((x+13,y+14,x+23,y+24),fill="#ff7c70")


def intro():
    im=background("school","side").copy()
    d=ImageDraw.Draw(im)
    person(im,162,1092,1.60,JAX,"right","wow","phone")
    display(im,(294,521,177,343),"studio","0")
    person(im,564,975,1.20,DEX,"left","laugh","point")
    burst(d,404,514,49,"#fff7dc")
    return im


def blame():
    im=background("school","front").copy()
    d=ImageDraw.Draw(im)
    person(im,175,1009,1.57,DEX,"three","laugh","phone")
    person(im,535,1024,1.52,SKYE,"left","laugh","idle")
    display(im,(69,554,160,309),"studio","670","Dex")
    display(im,(471,542,165,319),"studio","6700","Skye")
    person(im,358,1407,1.94,JAX,"back","sad","idle")
    return im


def split():
    im=Image.new("RGB",(W,H),"#e3be96")
    for index in range(2):
        strip=Image.new("RGB",(W,H),"#e3be96")
        d=ImageDraw.Draw(strip)
        d.rectangle((0,0,W,578),fill="#dcb989" if index==0 else "#9bc4b3")
        for k in range(8):
            xx=k*113
            line(d,[(xx,0),(xx+235,580)],"#c6a579" if index==0 else "#80aca4",2)
        if index==0:
            poly(d,[(67,437),(76,375),(133,353),(218,376),(275,434),(234,481),(76,477)],AN["shirt"])
            table(strip,430)
            limb(d,(134,418),(283,441),57,AN["shirt"],AN["side"])
            head = Image.new("RGBA",(260,230))
            hd=ImageDraw.Draw(head)
            box(hd,(42,48,215,200),AN["hair"],55,INK,7)
            box(hd,(76,75,205,187),AN["skin"],35,INK,6)
            poly(hd,[(52,104),(46,66),(65,48),(120,55),(151,39),(198,61),(211,111),(177,94),(158,108),(149,77),(113,111),(98,89),(75,121)],AN["hair"],INK,5)
            line(hd,[(135,126),(154,135),(167,128)],INK,5)
            line(hd,[(180,145),(193,143)],"#8e534f",4)
            line(hd,[(89,75),(107,68)],"#f5d7a1",6)
            head=head.rotate(-23,Image.Resampling.BICUBIC,expand=True)
            strip.paste(head,(98,262),head)
            paper(d,448,451,1)
            for i,value in enumerate(("z","z","z")):
                lettering(d,(350+i*34,336-i*31),value,26+i*4,"#576684")
        else:
            person(strip,197,742,1.49,JAX,"right","neutral","writing")
            table(strip,493)
            paper(d,240,507,3)
            limb(d,(206,484),(272,527),38,JAX["shirt"],JAX["side"])
            cam_prop(strip,507,345,81,True)
            burst(d,557,360,48,CREAM,5)
        crop=(0,127,W,651) if index==0 else (0,185,W,739)
        im.paste(strip.crop(crop),(0,155 if index==0 else 679))
    d=ImageDraw.Draw(im)
    d.rectangle((0,669,W,687),fill="#283645")
    return im


def desk_top():
    im=Image.new("RGB",(W,H),"#a46d50")
    d=ImageDraw.Draw(im)
    for x in range(-120,880,168):
        poly(d,[(x,0),(x+168,0),(x+236,H),(x+68,H)],"#c18a5d","#aa734f",3)
    paper(d,394,788,3)
    paper(d,102,531,2,18)
    d.ellipse((535,658,627,750),fill="#8d5849")
    d.ellipse((542,661,618,734),fill="#f1d5a4",outline=INK,width=4)
    d.ellipse((553,672,607,724),fill="#74494e")
    display(im,(255,301,300,580),"public")
    person(im,198,1500,1.63,JAX,"back","neutral","writing")
    limb(d,(85,1039),(289,710),71,JAX["shirt"],JAX["side"])
    burst(d,283,705,44,CREAM,6)
    return im


def first_sub():
    im=background("work").copy()
    d=ImageDraw.Draw(im)
    person(im,197,1020,1.75,JAX,"right","wow","idle")
    person(im,606,954,1.24,AN,"left","joy","idle")
    table(im,904)
    display(im,(337,432,326,631),"studio","1")
    burst(d,325,444,68,CREAM,9)
    return im


def capture():
    im=background("outside").copy()
    d=ImageDraw.Draw(im)
    person(im,255,1090,1.73,JAX,"right","neutral","point")
    cam_prop(im,512,643,113,True)
    burst(d,571,642,55,CREAM,7)
    box(d,(41,300,211,353),"#2d545e",19)
    lettering(d,(126,326),"QUAY LẠI",24,"#fff2cb")
    return im


def edit():
    im=background("home").copy()
    d=ImageDraw.Draw(im)
    table(im,848)
    poly(d,[(313,488),(631,498),(649,802),(292,802)],"#25364d")
    box(d,(325,519,615,774),"#94b7bc",9,INK)
    box(d,(342,537,597,656),"#51777c",6)
    for i,v in enumerate(["#e8ae75","#df818b","#7795af","#81bba9"]):
        box(d,(344+62*i,675,399+62*i,707),v,4)
        box(d,(344+62*i,720,399+62*i,735),"#435c70",4)
    line(d,[(486,665),(486,743)],CREAM,3)
    person(im,206,1358,1.82,JAX,"back","neutral","edit")
    display(im,(54,386,229,442),"studio","67000")
    paper(d,324,894,3)
    box(d,(462,1055,666,1104),"#46405e",18)
    lettering(d,(564,1079),"TUẦN SAU",24,"#fff0cc")
    return im


def wait():
    im=background("school","side").copy()
    d=ImageDraw.Draw(im)
    person(im,141,1120,1.85,JAX,"right","neutral","phone")
    person(im,597,1081,1.29,DEX,"left","wow","idle")
    display(im,(315,327,305,590),"loading","99", "Jax")
    return im


def finale():
    im=background("school","front").copy()
    d=ImageDraw.Draw(im)
    for i in range(18):
        a=radians(i*20+6)
        r=random.Random(i+40).randrange(270,470)
        x=357+cos(a)*r
        y=716+sin(a)*r
        burst(d,x,y,14+(i%4)*3,"#f3cd84",4)
    person(im,102,1122,1.39,DEX,"right","wow","idle")
    person(im,566,967,1.43,AN,"left","joy","idle")
    person(im,277,1160,1.78,JAX,"three","joy","phone")
    display(im,(401,576,270,523),"studio","1000000")
    return im


def generic_plate(mode,value,name):
    im=Image.new("RGB",(500,965),"#f5e6d2")
    d=ImageDraw.Draw(im)
    if mode=="loading":
        box(d,(195,273,302,339),"#ce3b37",19)
        poly(d,[(236,287),(236,324),(266,305)],"#fff2db",None)
        lettering(d,(250,377),"Studio",42)
        d.ellipse((172,530,328,686),outline="#ddc6b4",width=13)
        d.arc((172,530,328,686),-90,266,fill="#d2463d",width=13)
        lettering(d,(250,608),"99%",41)
        return im
    if mode=="public":
        lettering(d,(38,87),"←   Jax",35,anchor="lm")
        box(d,(40,145,460,254),"#a9c4b8",13)
        lettering(d,(250,201),"Jax",69,"#fcf1d7")
        lettering(d,(41,318),"Jax",44,anchor="lm")
        lettering(d,(41,374),"0 subscribers",25,anchor="lm",heavy=False)
        box(d,(40,420,460,487),"#1d232c",30)
        lettering(d,(250,452),"Subscribe",27,"#fff3d9")
        return im
    template=ROOT/"assets/sub-v2/jax.png"
    im=Image.open(template).convert("RGB").resize((500,965),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    patch=im.getpixel((260,160))
    d.rectangle((174,112,469,217),fill=patch)
    lettering(d,(180,134),name,28,anchor="lm")
    lettering(d,(180,186),f"{int(value):,}",44,anchor="lm")
    return im


def render(out, placeholders=False):
    out.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for i,draw_scene in enumerate((intro,blame,split,desk_top,first_sub,capture,edit,wait,finale),1):
        screens.clear()
        im=draw_scene()
        d=ImageDraw.Draw(im)
        title_font = ImageFont.truetype(str(MATERIALS / "Fredoka-var.ttf"), 61)
        title_font.set_variation_by_axes([650])
        d.text((W//2,109),"Khi kênh có 0 sub",font=title_font,anchor="mm",
               fill="#fff8df",stroke_width=5,stroke_fill=INK)
        filename=f"{i:02d}-{draw_scene.__name__}"
        if placeholders:
            im.resize((1080,1920),Image.Resampling.LANCZOS).save(out/(filename+".png"))
        for phone in screens:
            x,y,w,h=phone["area"]
            texture=generic_plate(phone["mode"],phone["value"],phone["title"])
            im.paste(texture.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        manifest.append(dict(file=filename, phones=[entry.copy() for entry in screens]))
        im.resize((1080,1920),Image.Resampling.LANCZOS).save(out/(filename+".jpg"),quality=94,subsampling=0)
    (out/"placements.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")


screens=[]
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("output",type=Path)
    parser.add_argument("--placeholders",action="store_true")
    args=parser.parse_args()
    render(args.output,args.placeholders)
