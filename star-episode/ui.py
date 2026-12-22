"""Studio screen art based on the approved F920 phone capture."""
from functools import lru_cache
from math import sin, pi
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT=Path(__file__).parent
ASSETS=ROOT/'assets'
PAPER='#f2e5d5'
INK='#242024'
BLUE='#23679c'
RED='#d71927'
GREEN='#079447'
GRAY='#716369'
SCALE=1

@lru_cache(None)
def font(size,bold=True):
    if bold:
        name=ASSETS/'fonts'/'Montserrat-800.ttf'
    else:
        name=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    return ImageFont.truetype(str(name),max(9,round(size)))

def text(d,xy,s,size,fill=INK,bold=True,anchor='lm',max_width=None,stroke=0,stroke_fill=None):
    f=font(size,bold)
    if max_width:
        while d.textlength(s,font=f)>max_width and size>9:
            size-=1
            f=font(size,bold)
    d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=stroke_fill)

@lru_cache(None)
def logo():
    src=Image.open(ASSETS/'studio-reference.png').convert('RGB')
    return src.crop((51,88,235,153)).resize((163,57),Image.Resampling.LANCZOS)

def rounded(d,xy,r,fill,outline=None,width=1):
    d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=width)

def icon(im,xy,dia,crop):
    crop=ImageOps.fit(crop,(dia,dia))
    mask=Image.new('L',(dia,dia))
    ImageDraw.Draw(mask).ellipse((0,0,dia-1,dia-1),fill=255)
    im.paste(crop,xy,mask)

def draw_cover(im,xy,sz,cover):
    place=ImageOps.fit(cover,sz,centering=(.57,.52))
    im.paste(place,xy)

def studio_screen(label,portraits,cover):
    im=Image.new('RGB',(520,1068),PAPER)
    d=ImageDraw.Draw(im)
    names={'theo':('Theo','670','theo','5.8K','182.4'),
           'kai':('Kai','6,700','kai','41.2K','894.5'),
           'jax99':('Jax','99','jax','904','22.1'),
           'jax98':('Jax','98','jax','904','22.1'),
           'million':('Jax','1,000,000','jax','8.7M','24.8K')}
    name,subs,key,views,hours=names[label]
    text(d,(28,25),'7:37',15,bold=False)
    text(d,(487,25),'58%',14,anchor='rm')
    im.paste(logo(),(22,44))
    d.ellipse((321,56,352,87),outline=INK,width=2)
    text(d,(336,71),'+',25,anchor='mm')
    text(d,(400,71),'⋮',25,anchor='mm')
    icon(im,(457,54),35,portraits[key])
    icon(im,(28,120),120,portraits[key])
    text(d,(175,146),name,29)
    text(d,(175,204),subs,63,max_width=330)
    text(d,(178,246),'Total subscribers',17,GRAY,False)
    text(d,(25,313),'Channel analytics',24)
    text(d,(493,314),'Last 28 days',12,GRAY,False,anchor='rm')
    for x,caption,value in ((25,'Views',views),(268,'Watch time (hours)',hours)):
        rounded(d,(x,342,x+223,473),20,'#eee1d0','#e1d2c1',2)
        text(d,(x+15,375),caption,17,GRAY,False)
        text(d,(x+15,428),value,31)
    text(d,(26,527),'Latest published content',25)
    if label=='million':
        cards=[('It Took 47 Tries','First 2 days',cover),('I tried this at home','5 days ago',portraits['jax'])]
    elif key=='theo':
        cards=[('Late Night Gaming','First 4 days',portraits[key])]
    elif key=='kai':
        cards=[('My Best Setup','First 3 days',portraits[key])]
    else:
        cards=[('I tried this at home','First 2 days',portraits[key]),('My first practice clip','5 days ago',portraits[key])]
    for index,(title,age,imcard) in enumerate(cards):
        y=556+index*193
        rounded(d,(25,y,494,y+176),19,'#efe2d2','#e1d2c2',2)
        draw_cover(im,(48,y+13),(74,100),imcard)
        text(d,(151,y+45),title,22,bold=False,max_width=326)
        text(d,(151,y+81),age,15,GRAY,False)
        d.line((48,y+125,476,y+125),fill='#decebd',width=2)
        text(d,(51,y+149),'▤   '+('8.7M   ♡  910K   ▢  99+' if label=='million' and index==0 else '904   ♡  132   ▢  21'),15,GRAY,False)
    d.line((0,976,520,976),fill='#d8c8b7',width=2)
    for i,(label_i,glyph) in enumerate(zip(('Dashboard','Content','Analytics','Community','Earn'),('▣','▶','▥','••','$'))):
        x=52+104*i
        rounded(d,(x-14,991,x+14,1019),6,INK if i==0 else PAPER,INK,2)
        text(d,(x,1004),glyph,13,PAPER if i==0 else INK,anchor='mm')
        text(d,(x,1039),label_i,12,bold=False,anchor='mm')
    return im

def profile(when,portrait):
    im=Image.new('RGB',(520,1068),'#f5e9dc')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,520,257),fill='#a8cee3')
    d.polygon([(0,230),(220,132),(347,210),(455,133),(520,189),(520,257),(0,257)],fill='#8bb9d1')
    im.paste(logo(),(22,37))
    icon(im,(170,167),180,portrait)
    text(d,(260,399),'Jax',54,anchor='mm')
    text(d,(260,517),'99' if when=='before' else '98',130,anchor='mm')
    text(d,(260,609),'subscribers',28,GRAY,False,anchor='mm')
    rounded(d,(81,696,439,793),46,'#2d2931' if when=='before' else RED)
    text(d,(260,744),'Subscribed' if when=='before' else 'Subscribe',36,'white',anchor='mm')
    if when=='before':
        text(d,(394,736),'⌄',23,'white',anchor='mm')
    return im

def ring(p,portrait):
    im=Image.new('RGB',(520,1068),PAPER)
    d=ImageDraw.Draw(im)
    im.paste(logo(),(24,38))
    icon(im,(154,163),212,portrait)
    text(d,(260,418),'Jax',46,anchor='mm')
    d.ellipse((112,532,408,828),outline='#dacbbb',width=31)
    if p:
        d.arc((112,532,408,828),-90,-90+3.6*p,fill=RED,width=31)
    text(d,(260,684),str(p)+'%',72,anchor='mm')
    return im

def upload(f,portrait,cover):
    im=Image.new('RGB',(900,498),PAPER)
    d=ImageDraw.Draw(im)
    im.paste(logo(),(17,9))
    d.line((0,76,900,76),fill='#ddccba',width=2)
    d.line((189,76,189,498),fill='#ddccba',width=2)
    icon(im,(47,106),94,portrait)
    text(d,(96,222),'Your channel',16,GRAY,False,anchor='mm')
    text(d,(96,251),'Jax',29,anchor='mm')
    for j,(label,symbol) in enumerate((('Dashboard','▣'),('Content','▶'),('Analytics','▥'),('Community','••'))):
        y=295+j*44
        if j==1:
            rounded(d,(9,y-17,175,y+18),7,'#e6d2bf')
        text(d,(25,y),symbol,15)
        text(d,(52,y),label,18)
    text(d,(218,110),'Upload video',31)
    draw_cover(im,(220,143),(178,312),cover)
    clicked=f>=663
    done=f>=676
    btn=GREEN if done else RED
    rounded(d,(431,151,862,255),16,btn)
    text(d,(647,203),'UPLOADED!' if done else 'UPLOAD',42,'white',anchor='mm')
    text(d,(434,291),'It Took 47 Tries',27,max_width=420)
    text(d,(435,324),'jax_try_47.mp4',16,GRAY,False)
    rounded(d,(434,361,858,380),8,'#d6c8be')
    progress=max(0,min(1,(f-663)/13))
    if clicked and progress>0:
        rounded(d,(434,361,435+round(423*progress),380),8,GREEN if done else '#209acc')
    state='Upload complete  ✓' if done else f'Uploading {round(progress*100)}%' if clicked else 'Ready to upload'
    text(d,(435,414),state,19,GRAY,False)
    if 650<=f<=674:
        a=min(1,(f-650)/12)
        x=492+117*a; y=318-111*a
        pts=[(0,0),(2,25),(9,20),(14,29),(19,26),(14,17),(25,15)]
        d.polygon([(x+u,y+v) for u,v in pts],fill='white',outline='#2a2730',width=2)
    return im

def rec(feed,active=True):
    im=ImageOps.fit(feed,(416,251),centering=(.54,.51))
    d=ImageDraw.Draw(im)
    for sx in (1,-1):
        for sy in (1,-1):
            x=13 if sx==1 else 402
            y=13 if sy==1 else 237
            d.line((x+sx*17,y,x,y,x,y+sy*15),width=2,fill='#f0f4ef')
    if active:
        rounded(d,(18,19,106,53),8,'#252432')
        d.ellipse((28,27,44,43),fill='#ff293a')
        text(d,(54,35),'REC',20,'white')
    return im

def watching(feed):
    im=Image.new('RGB',(520,1068),'#202029')
    d=ImageDraw.Draw(im)
    text(d,(38,36),'Jax',27,'white')
    im.paste(ImageOps.fit(feed,(520,842),centering=(.56,.5)),(0,75))
    text(d,(29,953),'It Took 47 Tries',31,'white')
    text(d,(30,1003),'@Jax  ·  Shorts',22,'#ded9df',False)
    return im

def simple_vlog(avatar):
    return rec(ImageOps.fit(avatar,(416,251),centering=(.5,.35)))

def decorate(im,f):
    w,h=im.size
    k=w/1080
    d=ImageDraw.Draw(im)
    def say(x,y,s,size,fill='white',stroke=5):
        text(d,(x*k,y*k),s,size*k,fill,anchor='mm',stroke=max(1,round(stroke*k)),stroke_fill='#211421')
    if 834<=f<876:
        im=Image.blend(im,Image.new('RGB',im.size,'#152231'),.24)
        d=ImageDraw.Draw(im)
        t=(f-834)/42
        for index,(s,x,y,c) in enumerate((('That went in!',240,568,'#488dd0'),('Subbed!',806,767,'#a661c5'))):
            u=(t-index*.17)*1.36
            if not 0<u<1:
                continue
            x+=(1 if index else -1)*315*(1-sin(min(1,u)**.78*pi/2))
            y-=70*u
            left=(x-190)*k
            rounded(d,(left,(y-36)*k,left+374*k,(y+40)*k),16*k,'#fffaf3')
            d.ellipse((left+14*k,(y-21)*k,left+60*k,(y+25)*k),fill=c)
            text(d,(left+74*k,y*k),s,31*k)
        rounded(d,(299*k,1374*k,780*k,1486*k),55*k,RED,'white',max(1,round(5*k)))
        text(d,(540*k,1431*k),'▶ SUBSCRIBE',43*k,'white',anchor='mm')
        x=(726+5*sin(t*25))*k; y=1470*k
        r=(19+62*((f-835)%12)/12)*k
        d.ellipse((x-r,y-r,x+r,y+r),outline='#fff8e8',width=max(1,int(4*k)))
        pointer=[(0,0),(13,-6),(23,37),(45,36),(62,58),(57,99),(18,107),(-9,88),(-34,49),(-18,38),(-3,52)]
        d.polygon([(x+u*k,y+v*k) for u,v in pointer],fill='#fffdf8',outline='#242630',width=max(1,int(4*k)))
        rounded(d,(314*k,1508*k,768*k,1521*k),5*k,'#e4dbd2')
        rounded(d,(314*k,1508*k,(316+449*t)*k,1521*k),5*k,RED)
    elif 876<=f<894:
        a=f-876
        if a<4:
            im=Image.blend(im,Image.new('RGB',im.size,'white'),.39*(1-a/4))
            d=ImageDraw.Draw(im)
        if a<13:
            say(540,660-a*8,'1,000,000',133+a*6,'#ff513c',8)
        for i in range(32):
            x=(41+i*131)%1050
            y=(373+i*87)%1450 + a*(7+i%5)
            if (x>813 or x<250) and y<1880:
                c=['#ffd14b','#ff7540','#1dc6c3','#f2699c'][i%4]
                d.polygon([(x*k,y*k),((x+9)*k,(y-13)*k),((x+22)*k,(y+3)*k),((x+13)*k,(y+15)*k)],fill=c)
    if 705<=f<737:
        say(540,233,'A few days later',49,stroke=5)
    if 674<=f<705:
        say(570,184,'Z z z',52,stroke=4)
    return im

# Specific display modes for the party sequence, redrawn for the Jax cast.
def gold_balloon():
    from PIL import ImageFilter,ImageChops
    w,h=760,352
    mask=Image.new('L',(w,h))
    d=ImageDraw.Draw(mask)
    text(d,(w/2,173),'100',304,255,anchor='mm',max_width=735)
    blurred=mask.filter(ImageFilter.GaussianBlur(8))
    inside=Image.new('RGBA',(w,h))
    inside_draw=ImageDraw.Draw(inside)
    for y in range(h):
        u=y/h
        bright=sin(pi*min(1.0,u+.10))
        inside_draw.line((0,y,w,y),fill=(245,int(149+48*bright),int(50+43*bright),255))
    shade=ImageChops.subtract(mask,ImageChops.offset(blurred,-14,-11))
    highlights=ImageChops.subtract(mask,ImageChops.offset(blurred,13,10))
    shadow=Image.new('RGBA',(w,h),'#794614')
    high=Image.new('RGBA',(w,h),'#ffebaf')
    inside=Image.composite(shadow,inside,shade.point(lambda x: x*.58))
    inside=Image.composite(high,inside,highlights.point(lambda x: x*.44))
    inside.putalpha(mask)
    return inside

def scoreboard(value,face):
    im=Image.new('RGB',(1000,545),'#f9ecda')
    d=ImageDraw.Draw(im)
    icon(im,(463,30),74,face)
    text(d,(500,126),'Jax',32,anchor='mm')
    def draw_number(num):
        text(d,(500,281),num,169,anchor='mm',max_width=904)
    if value.startswith('down'):
        u=int(value[4:])/5
        text(d,(425,281),'9',165,anchor='mm')
        temp=Image.new('RGB',(178,155),'#f9ecda')
        dt=ImageDraw.Draw(temp)
        text(dt,(89,77-148*u),'9',165,anchor='mm')
        text(dt,(89,77+148*(1-u)),'8',165,anchor='mm')
        im.paste(temp,(485,203))
    elif value.startswith('gain'):
        f=int(value[4:])
        z=([98,99,100,124,820,1442,5684,11155,43127,123812,287431,512313,813254,946004,1000000])
        idx=0 if f<3 else 1 if f<5 else 2 if f<13 else min(len(z)-2,3+int((f-13)*11/28))
        if f>=41:
            idx=len(z)-1
        if f>=13 and f<40 and f%3:
            # Only the numeric slab scrolls; adjacent board text stays locked.
            panel=Image.new('RGB',(938,184),'#f9ecda')
            pp=ImageDraw.Draw(panel)
            off=(f%3)*19
            text(pp,(469,90-off),f'{z[idx]:,}',156,anchor='mm',max_width=905)
            text(pp,(469,270-off),f'{z[min(idx+1,len(z)-1)]:,}',154,anchor='mm',max_width=905)
            im.paste(panel,(31,184))
        else:
            draw_number(f'{z[idx]:,}')
    else:
        draw_number(f'{int(value):,}')
    text(d,(500,451),'Subscribers',32,anchor='mm')
    return im

def party_profile(key,portraits):
    details={
      'before':('jax','Jax','99','Subscribed','#a8c9d6'),
      'after':('jax','Jax','98','Subscribe','#a8c9d6'),
      'jax-sub':('jax','Jax','98','Subscribe','#a8c9d6'),
      'theo':('theo','Theo','670',None,'#a8c797'),
      'kai':('kai','Kai','6,700',None,'#f0c288'),
      'star':('milo','Nova','100M',None,'#4d5467'),
      'fan-profile':('milo','Nova','100M','★','#222837'),
    }
    who,name,number,but,color=details[key]
    im=Image.new('RGB',(520,1030),'#f7eddd')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,-10,520,250),26,fill=color)
    icon(im,(168,135),184,portraits[who])
    text(d,(260,381),name,49,anchor='mm')
    text(d,(260,539),number,109,anchor='mm',max_width=480)
    text(d,(260,626),'subscribers',33,'#645855',False,anchor='mm')
    if but:
        color='#211d21' if but=='Subscribed' else '#dc1922' if but=='Subscribe' else '#edb947'
        rounded(d,(79,719,441,814),49,color)
        text(d,(260,766),but,35,'white',anchor='mm')
    return im

def party_screen(label,portraits):
    if label=='gold':
        return gold_balloon()
    if label.startswith('board:'):
        return scoreboard(label[6:],portraits['jax'])
    if label=='fan-art':
        im=Image.new('RGB',(404,360),'#fff1e3')
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((12,12,392,317),18,fill='#78cbd4')
        icon(im,(81,21),242,portraits['milo'])
        text(d,(202,305),'♥  NOVA  ♥',34,'#aa2649',anchor='mm')
        return im
    return party_profile(label,portraits)

def decorate_party(im,f):
    import random
    w,h=im.size
    k=w/1080
    if 637<=f<678:
        im=Image.blend(im,Image.new('RGB',im.size,'#1d2535'),.34)
    if 678<=f<734:
        rng=random.Random(993)
        d=ImageDraw.Draw(im)
        a=(f-678)/56
        # Streamers cover the peak and drift with consistent positions.
        for i in range(112):
            x=rng.uniform(-35,1115)+sin(a*5+i)*a*34
            y=(rng.uniform(-720,1630)+a*(432+rng.uniform(0,730)))%2500-75
            size=rng.uniform(10,26)
            angle=(f*.13+i*.32)
            if y>1888:
                continue
            from math import cos
            v=[]
            for xx,yy in ((-1,-.4),(1,-.4),(1,.4),(-1,.4)):
                v.append(((x+(xx*cos(angle)-yy*sin(angle))*size)*k,(y+(xx*sin(angle)+yy*cos(angle))*size)*k))
            d.polygon(v,fill=['#f9b317','#f35a4c','#4ab6ee','#9060d2','#65ba5d'][i%5])
        overlay=Image.new('RGBA',im.size)
        fd=ImageDraw.Draw(overlay)
        for i in range(34):
            x=(i*57)%1150-34
            s=sin(i*4.75+f*.36)
            y=1885-138*max(0,s)-54*sin(f*.42+i)
            r=32+14*sin(i)
            fd.ellipse(((x-r)*k,y*k,(x+r)*k,(1980+24*sin(i))*k),fill=('#f29230ab' if i%2 else '#ffc839bb'))
        from PIL import ImageFilter
        im=Image.alpha_composite(im.convert('RGBA'),overlay.filter(ImageFilter.GaussianBlur(14*k))).convert('RGB')
    d=ImageDraw.Draw(im)
    text(d,(540*k,155*k),'When you almost hit 100 subscribers',49*k,'white',anchor='mm',stroke=max(1,round(5*k)),stroke_fill='#171617')
    if 637<=f<678:
        a=(f-637)/41
        rounded(d,(244*k,1401*k,835*k,1528*k),62*k,'#e9151e','white',max(1,round(5*k)))
        text(d,(536*k,1465*k),'▶ SUBSCRIBE',48*k,'white',anchor='mm')
        rounded(d,(276*k,1554*k,812*k,1572*k),6*k,'#fff6ee')
        rounded(d,(276*k,1554*k,(279+529*a)*k,1572*k),6*k,'#ffd343')
        x=(713+5*sin(a*25))*k; y=1488*k
        r=(18+77*((f-637)%11)/11)*k
        d.ellipse((x-r,y-r,x+r,y+r),outline='#fff4d7',width=max(2,int(4*k)))
        pointer=[(0,0),(14,-5),(26,43),(59,39),(77,68),(73,118),(20,123),(-10,103),(-36,61),(-23,47),(-3,60)]
        d.polygon([(x+u*k,y+v*k) for u,v in pointer],fill='white',outline='#1b171c',width=max(1,int(5*k)))
        yy=1614+11*sin(a*23)
        pts=((382,yy),(415,yy),(415,yy+47),(448,yy+47),(398,yy+99),(347,yy+47),(382,yy+47))
        d.polygon([(x0*k,y0*k) for x0,y0 in pts],fill='#f03827',outline='white',width=max(1,round(4*k)))
    return im
