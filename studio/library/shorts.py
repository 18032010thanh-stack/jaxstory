"""Small-set utilities. Absolute frame clocks for filming and sharing."""
from library.party_room import COLORS,link
from library.avenue05 import *
from library.subscribe import bottom_prompt,overlay,stamp
from library.tabletop import prop,cone
from episodes.ep05 import viewer_phone,share_pose,share_phone,hero_hold

@lru_cache(None)
def heading(label):
    im=Image.new('RGBA',(1080,170))
    d=ImageDraw.Draw(im)
    n=89
    while d.textlength(label,font(n))>958:n-=2
    d.text((540,84),label,anchor='mm',font=font(n),fill='#fff8e6',stroke_width=10,stroke_fill='#221536')
    return overlay(im)

def caption(im,label,y=160):
    stamp(im,heading(label),0,y)

def record(im,f):
    x=92
    if f%24<17:cv2.circle(im,(x,162),20,(244,33,55),-1,cv2.LINE_AA)
    cv2.putText(im,'REC',(x+39,180),cv2.FONT_HERSHEY_DUPLEX,1.7,(255,255,255),5,cv2.LINE_AA)
    for x in (49,1031):
        for y in (90,1830):
            cv2.line(im,(x,y),(x+(75 if x==49 else -75),y),(255,255,255),6)
            cv2.line(im,(x,y),(x,y+(75 if y==90 else -75)),(255,255,255),6)

def flash(im,f,*hits):
    for a in hits:
        if 0<=f-a<5:
            im=cv2.convertScaleAbs(im,beta=48-10*(f-a))
    return im

def screen_frame(shot,name='clip'):
    if name in texs:texs.pop(name).release()
    texture(name,shot)
    return name

def player(f,start,im,title):
    # The animated image fills the lens before the edge of the phone enters.
    page=Image.new('RGB',(540,1030),'#fff9ed')
    page.paste(Image.fromarray(im).resize((528,940),Image.Resampling.LANCZOS),(6,37))
    d=ImageDraw.Draw(page)
    d.text((270,1003),title,font=font(33),anchor='mm',fill='#1e1d34')
    d.text((26,18),'Jax',font=font(29),anchor='lm',fill='#e33247')
    screen_frame(page)
    t=phase(f,start,start+61)
    k=phase(f,start+12,start+55)
    m=T(.08,3.023+.086*sin(.41*f)*k,0)
    a=70+6*k*sin(f*.23)
    hand=arm(m,-1,a,39)
    p=T(*point(hand,-.49,-1,.49))@T(.26,-.06,.063)@Z(-4*k)@Y(5*k)
    viewer_phone(p,1.07,'clip')
    actor('c',m,'wow' if k<.48 else 'laugh',sit=False,nod=9-14*k+5*k*sin(f*.39),arm_pose={0:hand},arms=(0,28+114*k+16*k*sin(f*.36)))
    target=point(p,0,0,.051)*(1-k)+np.array([0,3.83,.67])*k
    return target,.831+.004*(f-start)+4.47*t*t,0,3*k,0,.76+.2*k

def post(f,start,thumb,title):
    sent=f>=start+20
    page=Image.new('RGB',(540,1040),'#231738')
    page.paste(Image.fromarray(thumb).resize((488,868),Image.Resampling.LANCZOS).crop((0,93,488,775)),(26,137))
    d=ImageDraw.Draw(page)
    d.text((270,42),'Ace',anchor='mm',font=font(55),fill='white')
    d.text((270,101),'100M subscribers',anchor='mm',font=font(34),fill='#ffdc72')
    d.text((270,756),title,anchor='mm',font=font(36),fill='white',stroke_width=5,stroke_fill='#15142b')
    d.rounded_rectangle((24,857,516,1003),72,fill='#0e9668' if sent else '#eb2446')
    d.text((270,928),'SHARED!' if sent else 'SHARE',anchor='mm',font=font(65),fill='white')
    m,hand,tap=share_pose(f-start+782)
    actor('c',m,'happy' if not sent else 'laugh',arm_pose={0:hand,1:tap},sit=False,nod=10-12*phase(f,start+20,start+41))
    p=share_phone()
    viewer_phone(p,1.13,screen_frame(page,'post'))
    t=phase(f,start,start+20)
    return point(p,0,.26-.38*t,0),2.54-.88*t+.33*phase(f,start+24,start+44),-7,3,0,.75

def stats(f,load,reveal,state):
    t=phase(f,load,reveal-29)
    k=phase(f,reveal,reveal+48)
    m=T(0,3.02+.43*sin(pi*phase(f,reveal+23,reveal+46)),0)
    p=hero_hold(m,62+5*t+2*sin(.14*f)-14*k,'wow' if k<.18 else 'happy',5*k,6-12*k,state)
    return point(p,0,.08-.43*t+.85*k,0),2.53-.74*t+1.81*k,-5+5*t,0,0,.69

def confetti(f,hit):
    t=(f-hit)/30
    for i in range(68):
        u=t-(i%6)/30
        if u<0:continue
        side=(-1)**i
        x=side*(.8+(i%17)*.23)*u
        y=4.2+(4.3+i%9)*u-9.5*u*u
        if y<0:continue
        box(T(x,y,-.9+sin(i*2.6)*1.33)@Z(11*f+44*i)@Y(i+120*u),.128,.24,.038,COLORS[i%6])

def sprinkle(m,t,size=1):
    for i in range(36):
        a=2.4*i
        x=sin(a)*(1+i%5*.48)*t
        y=(1.08+i%7*.38)*t-3.6*t*t
        z=cos(a)*t
        box(m@S(size)@T(x,y,z)@Z(i*27+820*t),.069,.196,.076,COLORS[i%6])
