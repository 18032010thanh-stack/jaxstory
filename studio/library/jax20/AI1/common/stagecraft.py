"""Shared world-space controls. Coordinates in R6 units, Y up, front +Z."""
from math import sin,cos,pi,radians,degrees,atan2,hypot
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw
from engine import T,S,X,Y,Z,I,draw,box,ball,cyl,flat,camera,texture,texs
from art import font
from library import friends,poses
from library.tabletop import prop
from library.press import dslr
from library.party_room import link
from library.jax20 import actor

INK='192b43'
MILK='fff3dc'
GOLD='ffba36'
TEAL='11857f'
RED='e4474b'

def u(f,a,b):
    return max(0,min(1,(f-a)/(b-a)))

def t(f,a,b):
    q=u(f,a,b)
    return q*q*(3-2*q)

def mix(a,b,q):return (1-q)*np.array(a)+q*np.array(b)

def track(f,*keys):
    v=keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        v=mix(x,y,t(f,a,b))
        if f<=b:break
    return np.asarray(v)

def pt(m,*p):return (m@[*p,1])[:3]

def view(file,f,key):
    plan=json.loads(Path(file).with_name('plan.json').read_text())
    if not 0<=f<plan['frames']:raise ValueError(f)
    if key=='auto':key=next(b['camera'] for b in plan['cuts'] if b['start']<=f<b['end_exclusive'])
    cfg=plan['cameras'][key]
    camera(**{k:v for k,v in cfg.items() if k!='reason'})

def arm(m,i,a=0,out=0):
    s=2*i-1
    return m@T(1.5*s,.58,0)@Z(s*out)@X(-a)@T(0,-.58,0)

def reach(m,i,goal):
    # Aim the distal face at the contact. Keep the shoulder pivot, cap squash/stretch.
    p=pt(m,1.5*(2*i-1),.58,0)
    v=p-np.asarray(goal)
    r=max(.0001,np.linalg.norm(v))
    y=v/r
    x=np.cross(y,[0,0,1] if abs(y[2])<.96 else [0,1,0])
    x/=np.linalg.norm(x)
    q=T(*p)
    q[:3,:3]=np.column_stack((x,y,np.cross(x,y)))
    size=np.linalg.norm(m[:3,0])
    return q@S(size,np.clip(r/1.58,.77*size,1.19*size),size)@T(0,-.58,0)

def person(w,m,e='smile',look=None,hands=None,step=0,**kw):
    if look is not None:
        x,y,z=(np.linalg.inv(m)@[*look,1])[:3]
        kw.setdefault('turn',np.clip(degrees(atan2(x,z)),-62,62))
        kw.setdefault('nod',np.clip(degrees(atan2(1.5-y,hypot(x,z))),-30,34))
    if step:
        kw.setdefault('leg',32*step)
        kw.setdefault('arms',(18+37*step,18-37*step))
    kw.setdefault('sit',False)
    if hands:kw['arm_pose']={i:reach(m,i,g) for i,g in hands.items()}
    return actor(w,m,e,**kw)

def strike(f,origin,pusher,travel=1.65,behind=False):
    # Local +X is the attacker's side. Hold contact through the load.
    q=t(f,0,20)
    m=origin@T(-travel*q,-.18*sin(pi*q),0)@Z(14*sin(pi*q))
    p=origin@T(4.94-.48*t(f,0,9)+2*t(f,35,95),0,-.1)@Y(-18)
    target=pt(m,2,.53,0)
    if behind:
        p=origin@T(2.98-.41*t(f,0,9),0,-2.2-2*t(f,35,83))@Y(15)
        target=pt(m,1.55,.53,-.5)
    sample=poses.sample('shoulder_strike',(4+min(f,13))/30)
    g=mix(target,pt(arm(p,0,17),0,-1,0),t(f,6,22))
    person(pusher,p,'smile' if f<16 else 'laugh',pt(m,0,1.5,0),{0:g},arms=sample.get('arms',(0,20)))
    return m

def label(m,text,w,h,bg=INK,fg=MILK):
    key='ai1_sign_'+text+bg+fg+str(round(w/h,2))
    if key not in texs:
        width=int(160*w/h)
        im=Image.new('RGB',(width,160),'#'+bg)
        p=ImageDraw.Draw(im)
        size=105
        while size>8 and p.textlength(text,font(size))>width*.91:size-=2
        p.text((width/2,78),text,anchor='mm',font=font(size),fill='#'+fg)
        texture(key,im)
    box(m,w+.04,h+.04,.06,bg)
    flat(m@T(0,0,.034),w,h,key)

def bench(x,z,w,d,height=2.5,color='ffdead'):
    box(T(x,height-.12,z),w,.24,d,color,'wood',2)
    box(T(x,height-.285,z),w-.13,.1,d-.13,INK)
    for a in (-1,1):
        for b in (-1,1):box(T(x+a*(w/2-.19),(height-.3)/2,z+b*(d/2-.19)),.18,height-.3,.18,INK)

def camera_stand(x,z,y,yaw,flash=False):
    m=T(x,y,z)@Y(yaw)
    dslr(m@S(.62),flash)
    for i in range(3):link(pt(m,0,-.29,0),pt(m@Y(i*120),0,-y,1.01),.055,INK)
    return pt(m,-.39,.36,.07)

def hall(f,back=-9,wide=30):
    box(T(0,12.7,back),wide+18,6,.22,MILK)
    box(T(0,10,back+5),wide+18,.16,10,INK)
    for i in range(11):box(T(0,-.1,back+1.5+i*3),wide,.2,2.99,['dfd2be','ebdecc','e7d8c7'][i%3])
    for i in range(-4,5):
        box(T(i*3.4,5,back),3.38,10,.13,'b5e3f5','',1,False)
        box(T(i*3.4-1.66,5,back+.08),.12,10,.15,INK)
        box(T(i*3.4,1.26,back+.12),3.4,.07,.09,INK)
    box(T(0,8,back+.68),wide,1.14,1.65,'a76e47')
    for x in (-10,-5,0,5,10):
        cyl(T(x,7.4,back+.83),.41,.08,.41,'fff3bc')
        box(T(x+.13*sin(f*.015),.005,back+3.1)@Y(-24),2.42,.008,5,'f9e9ca','',1,False)

def phone(m,key,im,w=1.62):
    key='ai1_display_'+key
    if key in texs:texs.pop(key).release()
    texture(key,im)
    box(m,w+.105,w*1.8+.12,.102,INK)
    flat(m@T(0,0,.053),w,w*1.8,key)

def control(m,rect,w=1.62):
    l,b,r,d=rect
    return pt(m,((l+r)/2/500-.5)*w,(.5-(b+d)/2/900)*w*1.8,.053)

def viewer(f,tap,who,headline,subtitle,picture,offset=0,x=0,button='FOLLOW',other=None,show_action=True):
    """Public feed only. The control, pose and hit test share one rectangle."""
    im=Image.new('RGB',(500,900),'#fff3db')
    p=ImageDraw.Draw(im)
    def word(y,s,size,c='#152542'):
        while p.textlength(s,font(size))>470:size-=1
        p.text((250,y),s,font=font(size),anchor='mm',fill=c)
    word(56,'JAX  /  '+headline,40)
    im.paste(picture.resize((460,387)),(20,117))
    word(566,subtitle,35)
    rect=(51,661+offset,449,793+offset)
    confirmed=f>tap+2
    if show_action:p.rounded_rectangle(rect,63,'#108676' if confirmed else '#df334e')
    if show_action:word(727+offset,('JOINED' if button=='JOIN' else 'SHARED' if button=='SHARE' else 'FOLLOWING') if confirmed else button,48,'white')
    m=T(x,3.41,0)
    phone(m,headline+subtitle+button+str(confirmed)+str(offset),im)
    hand=control(m,rect)
    hand[0]-=.9*(1-t(f,tap-14,tap)+t(f,tap+2,tap+13))
    hand[2]+=.66*(1-t(f,tap-14,tap)+t(f,tap+2,tap+13))
    body=T(x+.73,2.94,1.29)@Y(180)
    # In the reader's POV the wrist enters from below the screen.
    camera((x,3.41,0),2.02,1,1,0,.48)
    if show_action:
        tip=(np.linalg.inv(m)@reach(body,1,hand)@[0,-1,0,1])[:3]
        base=m@T(*tip)
        ball(base@T(0,0,.094),.20,.24,.19,'ffd1ac')
        link(pt(base,0,0,.094),pt(base,-.42,-1.13,.82),.105,'ffd1ac')
    if f==tap and show_action:
        global LAST_TAP
        tip=np.linalg.inv(m)@reach(body,1,hand)@[0,-1,0,1]
        LAST_TAP=dict(bounds=[float(k/v) for k,v in zip(rect,(500,900,500,900))],
                      tip=[float(.5+tip[0]/1.62),float(.5-tip[1]/2.916),float((tip[2]-.053)/1.62)])
    return hand
